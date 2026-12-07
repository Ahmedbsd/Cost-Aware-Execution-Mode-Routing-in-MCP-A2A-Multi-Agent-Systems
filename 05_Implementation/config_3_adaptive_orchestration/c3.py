"""Configuration 3 — Adaptive A2A + MCP with the CAEM-Router (04_Proposed_Approach/routing_algorithm.md).

Per task:
 1 retrieve tools & skills (joint index)        2 fast path -> M1 without an LLM routing call
 3 LLM task profile (sub-goals, dependencies)   4 feasibility filter
 5-6 score each feasible mode: P(success) - lambda * C(cost); tie -> cheaper
 7 execute: M1 direct MCP (retrieved servers only) | M2 one A2A agent | M3 DAG levels: parallel within, sequential across
 8 one escalation if the answer lacks the required JSON keys or execution fails
 9 log everything; online cost update
`force_mode` is used ONLY by calibrate.py to measure each mode on calibration tasks.

Run (from 05_Implementation/):  .venv/Scripts/python.exe -m config_3_adaptive_orchestration.c3 --split test --reps 3
"""
from __future__ import annotations

import argparse
import asyncio
import json
import re
from pathlib import Path

from common import trace
from common.a2a_agents import SPECIALISTS, A2ADelegator, running_a2a_specialists
from common.agent import ReActAgent
from common.config import EXP_DIR, MCP_SERVERS, RAW_RESULTS_DIR, ExperimentSettings, load_dotenv
from common.evaluator import extract_json
from common.llm import LLMClient
from common.prompts import AGENT_SYSTEM, task_prompt
from common.runner import load_tasks, run_benchmark
from common.toolbox import ToolBox
from config_3_adaptive_orchestration.capability_index import CapabilityIndex, build_index
from config_3_adaptive_orchestration.estimator import Estimator

CONFIG_ID = "C3"
CALIBRATION_FILE = EXP_DIR / "evaluation" / "c3_calibration.json"
SERVER_TO_AGENT = {v["server"]: k for k, v in SPECIALISTS.items()}

# Hyperparameters (experimental_design §4; fixed before test runs, set on calibration only)
ROUTER = {"k": 8, "theta_margin": 1.0, "rel_cut": 0.5, "lam": 0.3, "tie_delta": 0.02, "escalations": 1}

PROFILE_SYSTEM = (
    "You plan how to answer a business question for NorthStar Retail. Capabilities: "
    "sales (revenue, units, top products, regions), inventory (stock, reorder levels, suppliers), "
    "finance (unit costs, currency conversion, margins, budgets), knowledge (company policies and definitions). "
    "Split the question into the minimal list of sub-goals, each handled by exactly one capability, and give "
    "dependencies between sub-goals. Reply ONLY with JSON: "
    '{"subgoals": [{"id": "g1", "capability": "sales|inventory|finance|knowledge", "goal": "...", "depends_on": []}]}'
)
SYNTH_SYSTEM = AGENT_SYSTEM + "\n\nYou are the orchestrator. You have no tools: combine the specialists' findings."


async def build_capability_index(delegator: A2ADelegator) -> tuple[CapabilityIndex, dict[str, list[str]]]:
    tools_by_server: dict[str, list[tuple[str, str]]] = {}
    for srv in MCP_SERVERS:
        async with ToolBox([srv]) as tb:                             # discovery, counted as MCP discovery
            tools_by_server[srv] = [(s.name, s.description) for s in tb.specs]
    skills = {}
    for agent in SPECIALISTS:                                         # A2A discovery (Agent Cards)
        card = await delegator.card(agent)
        skills[agent] = (SPECIALISTS[agent]["server"], card.skills[0].description)
    return build_index(tools_by_server, skills), {s: [n for n, _ in t] for s, t in tools_by_server.items()}


def _levels(subgoals: list[dict]) -> list[list[dict]]:
    """Topological levels of the sub-goal DAG (unknown or cyclic deps are put in the last level)."""
    done, levels, pending = set(), [], list(subgoals)
    while pending:
        level = [g for g in pending if all(d in done for d in g.get("depends_on", []))]
        if not level:
            level = pending
        levels.append(level)
        done |= {g["id"] for g in level}
        pending = [g for g in pending if g not in level]
    return levels


def parse_profile(text: str, fallback_caps: list[str]) -> list[dict]:
    obj = extract_json(text or "") or {}
    goals = obj.get("subgoals") if isinstance(obj, dict) else None
    valid = []
    for i, g in enumerate(goals or []):
        if isinstance(g, dict) and g.get("capability") in MCP_SERVERS:
            valid.append({"id": str(g.get("id") or f"g{i+1}"), "capability": g["capability"],
                          "goal": str(g.get("goal", "")), "depends_on": [str(d) for d in g.get("depends_on") or []]})
    if not valid:                                                    # profile unusable -> retrieval-based plan
        trace.record("profile_fallback")
        valid = [{"id": f"g{i+1}", "capability": c, "goal": "", "depends_on": []} for i, c in enumerate(fallback_caps)]
    return valid


def complete(answer: str, keys: list[str]) -> bool:
    obj = extract_json(answer) or {}
    low = {str(k).lower() for k in obj}
    return all(k.lower() in low for k in keys)


class CAEMRouter:
    def __init__(self, llm: LLMClient, settings: ExperimentSettings, estimator: Estimator, params: dict | None = None):
        self.llm, self.settings, self.est, self.p = llm, settings, estimator, {**ROUTER, **(params or {})}

    async def solve(self, task: dict, force_mode: str | None = None) -> str:
        self._delegator = A2ADelegator()                       # one per task: cards fetched once
        index, tool_names = await build_capability_index(self._delegator)
        q, keys = task["question"], task["answer_keys"]

        # STEP 1: retrieval features
        hits = index.search(q, self.p["k"])
        top = hits[0].score if hits else 0.0
        caps = sorted({h.entry.capability for h in hits if h.score >= self.p["rel_cut"] * top})
        by_cap = {}
        for h in hits:
            by_cap[h.entry.capability] = max(by_cap.get(h.entry.capability, 0.0), h.score)
        ranked = sorted(by_cap.values(), reverse=True)
        margin = ranked[0] - (ranked[1] if len(ranked) > 1 else 0.0) if ranked else 0.0

        # STEP 2: fast path (single capability, clear margin) -> M1 without an LLM routing call
        if force_mode is None and len(caps) == 1 and margin >= self.p["theta_margin"]:
            subgoals = [{"id": "g1", "capability": caps[0], "goal": q, "depends_on": []}]
            mode, path, scores = "M1", "fast", {}
        else:
            # STEP 3: LLM task profile
            resp = await self.llm.generate(PROFILE_SYSTEM, [{"role": "user", "text": q}], tools=None, purpose="c3_profile")
            subgoals = parse_profile(resp.text or "", caps or list(MCP_SERVERS))
            path = "full"
            mode, scores = None, {}
        need_caps = sorted({g["capability"] for g in subgoals})
        levels = _levels(subgoals)
        f = {"n_caps": len(need_caps), "n_sub": len(subgoals), "n_tools": sum(len(tool_names[c]) for c in need_caps),
             "n_agents": len(need_caps), "depth": len(levels), "margin": round(margin, 3), "retrieved_caps": caps}

        # STEP 4-6: feasibility + cost-aware scoring
        feasible = ["M1"] + (["M2"] if len(need_caps) == 1 else ["M3"])
        if force_mode:
            mode, path = force_mode, "forced"
        elif mode is None:
            scores = {m: round(self.est.p_success(m, f) - self.p["lam"] * self.est.cost(m, f), 4) for m in feasible}
            best = max(scores.values())
            tied = [m for m in feasible if best - scores[m] <= self.p["tie_delta"]]
            mode = min(tied, key=lambda m: self.est.cost(m, f)) if len(tied) > 1 else max(scores, key=scores.get)
        trace.record("route", router="caem", path=path, mode=mode, feasible=feasible, scores=scores,
                     features=f, subgoals=subgoals, lam=self.p["lam"])

        # STEP 7-8: execute with bounded escalation
        answer = await self._execute(mode, task, subgoals, need_caps, levels)
        if force_mode is None and not complete(answer, keys) and self.p["escalations"] > 0:
            nxt = {"M1": "M3" if len(need_caps) > 1 else "M2", "M2": "M1", "M3": "M1"}[mode]
            trace.record("escalation", from_mode=mode, to_mode=nxt)
            answer = await self._execute(nxt, task, subgoals, need_caps, levels)
        return answer

    async def _execute(self, mode, task, subgoals, need_caps, levels) -> str:
        prompt = task_prompt(task["question"], task["answer_keys"])
        if mode == "M1":                                      # direct MCP over the needed servers only [DD4]
            async with ToolBox(need_caps) as tb:
                agent = ReActAgent(self.llm, tb, AGENT_SYSTEM, max_steps=self.settings.max_agent_steps, purpose="c3_m1")
                return (await agent.run(prompt)).final_text
        delegator = self._delegator
        if mode == "M2":
            return await delegator.send(SERVER_TO_AGENT[need_caps[0]], prompt)
        findings: list[tuple[str, str]] = []                   # M3: DAG levels
        for level in levels:
            prev = "\n\n".join(f"[{a}]\n{t}" for a, t in findings)
            msgs = [(SERVER_TO_AGENT[g["capability"]],
                     f"Request: {task['question']}\nYour sub-goal: {g['goal'] or 'the part of the request in your domain'}\n"
                     + (f"\nFindings already obtained:\n{prev}\n" if prev else "")
                     + "\nReport the exact facts and numbers you obtain.") for g in level]
            outs = await asyncio.gather(*(delegator.send(a, m) for a, m in msgs))   # parallel within a level
            findings += [(a, o) for (a, _), o in zip(msgs, outs)]
        synth = prompt + "\n\nSpecialist findings:\n\n" + "\n\n".join(f"[{a}]\n{t}" for a, t in findings)
        resp = await self.llm.generate(SYNTH_SYSTEM, [{"role": "user", "text": synth}], tools=None, purpose="c3_synthesis")
        return resp.text or ""


def make_solver(llm: LLMClient, settings: ExperimentSettings, estimator: Estimator, params: dict | None = None,
                force_mode: str | None = None):
    router = CAEMRouter(llm, settings, estimator, params)

    async def solve(task: dict) -> str:
        ans = await router.solve(task, force_mode=force_mode)
        tr = trace.current()
        if tr is not None and force_mode is None:              # STEP 9: online cost update
            route = next((e for e in tr.events if e["kind"] == "route"), None)
            if route:
                s = tr.summary()
                estimator.update(route["mode"], route["features"], s["tokens_total"], tr.events[-1]["t"])
        return ans
    return solve


async def main(args) -> None:
    from common.llm import make_llm
    from common.tools.launch import running_mcp_servers
    load_dotenv()
    settings = ExperimentSettings()
    if not CALIBRATION_FILE.exists():
        raise SystemExit(f"Missing {CALIBRATION_FILE}: run config_3_adaptive_orchestration.calibrate first.")
    est = Estimator.load(CALIBRATION_FILE)
    llm = make_llm(settings)
    tasks = load_tasks(args.split, tiers=args.tiers, limit=args.limit)
    params = {"lam": args.lam} if args.lam is not None else None
    with running_mcp_servers(), running_a2a_specialists(lambda: make_llm(settings), settings):
        path = await run_benchmark(CONFIG_ID, make_solver(llm, settings, est, params), tasks, settings, llm.model_id,
                                   repetitions=args.reps, run_label=args.label,
                                   out_dir=RAW_RESULTS_DIR / "_smoke" if args.smoke else RAW_RESULTS_DIR)
    print("raw results:", path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test", choices=["test", "calibration"])
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--tiers", nargs="*", default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--lam", type=float, default=None)
    ap.add_argument("--label", default="")
    ap.add_argument("--smoke", action="store_true")
    asyncio.run(main(ap.parse_args()))
