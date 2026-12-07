"""Configuration 2 — Static A2A + MCP: an orchestrator with PREDEFINED delegation rules.

Static routing (R0, design_decisions.md Part B):
  1. A fixed keyword rule table maps the question to the specialists it mentions (RULES below).
     The table was written a priori from the specialists' skill descriptions; it was NOT tuned on
     test results (any later change must be logged in decision_log.md and applied before measured runs).
  2. Exactly one specialist matched  -> M2: forward the task (incl. answer-format instruction) to it;
     its reply is the final answer.
     Two or more matched (or none)   -> M3: fixed SEQUENTIAL pipeline in FIXED_ORDER; each specialist
     receives the question plus earlier specialists' findings; then one synthesis LLM call (no tools)
     produces the final JSON.
  The orchestrator never executes MCP tools itself (no M1), and never adapts the plan.

Run (from 05_Implementation/):
    .venv/Scripts/python.exe -m config_2_static_orchestration.c2 --split test --reps 3
"""
from __future__ import annotations

import argparse
import asyncio
import re

from common import trace
from common.a2a_agents import A2ADelegator, SPECIALISTS, running_a2a_specialists
from common.config import RAW_RESULTS_DIR, ExperimentSettings, load_dotenv
from common.llm import LLMClient
from common.prompts import AGENT_SYSTEM, task_prompt
from common.runner import load_tasks, run_benchmark

CONFIG_ID = "C2"

# Static rule table: specialist -> keywords (regex on the lower-cased question).
RULES: dict[str, str] = {
    "SalesAgent": r"revenue|sales|sold|top product|highest revenue|region|margin",   # margin needs revenue & units (D034)
    "InventoryAgent": r"stock|restock|reorder|warehouse|supplier\b|supplier of|units .* in stock",
    "FinanceAgent": r"cost|margin|eur\b|convert|budget|afford|price",
    "PolicyAgent": r"polic|rule|definition|reorder|restock|bonus|review|approved|afford|margin",
}
FIXED_ORDER = ["PolicyAgent", "InventoryAgent", "SalesAgent", "FinanceAgent"]   # rules first, costs last


def static_plan(question: str) -> list[str]:
    q = question.lower()
    matched = [a for a in FIXED_ORDER if re.search(RULES[a], q)]
    return matched or list(FIXED_ORDER)                # no match -> default: whole pipeline


def _stage_prompt(question: str, findings: list[tuple[str, str]]) -> str:
    prev = "\n\n".join(f"[{a}]\n{txt}" for a, txt in findings)
    return (f"Request: {question}\n\n" + (f"Findings already obtained by other specialists:\n{prev}\n\n" if prev else "")
            + "Provide the facts and numbers within your domain needed for this request.")


SYNTH_SYSTEM = AGENT_SYSTEM + ("\n\nYou are the orchestrator. You have no tools: combine the specialists' findings "
                               "to answer the request.")


def make_solver(llm: LLMClient, settings: ExperimentSettings):
    async def solve(task: dict) -> str:
        plan = static_plan(task["question"])
        mode = "M2" if len(plan) == 1 else "M3"
        trace.record("route", router="static_rules", mode=mode, agents=plan)
        delegator = A2ADelegator()
        if mode == "M2":
            return await delegator.send(plan[0], task_prompt(task["question"], task["answer_keys"]))
        findings: list[tuple[str, str]] = []
        for agent in plan:                                       # fixed sequential pipeline
            findings.append((agent, await delegator.send(agent, _stage_prompt(task["question"], findings))))
        synth_input = (task_prompt(task["question"], task["answer_keys"]) + "\n\nSpecialist findings:\n\n"
                       + "\n\n".join(f"[{a}]\n{txt}" for a, txt in findings))
        resp = await llm.generate(SYNTH_SYSTEM, [{"role": "user", "text": synth_input}], tools=None, purpose="c2_synthesis")
        return resp.text or ""
    return solve


async def main(args) -> None:
    from common.llm import make_llm
    from common.tools.launch import running_mcp_servers
    load_dotenv()
    settings = ExperimentSettings()
    llm = make_llm(settings)
    tasks = load_tasks(args.split, tiers=args.tiers, limit=args.limit)
    with running_mcp_servers(), running_a2a_specialists(lambda: make_llm(settings), settings):
        path = await run_benchmark(CONFIG_ID, make_solver(llm, settings), tasks, settings, llm.model_id,
                                   repetitions=args.reps, run_label=args.label,
                                   out_dir=RAW_RESULTS_DIR / "_smoke" if args.smoke else RAW_RESULTS_DIR)
    print("raw results:", path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test", choices=["test", "calibration"])
    ap.add_argument("--reps", type=int, default=3)
    ap.add_argument("--tiers", nargs="*", default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--label", default="")
    ap.add_argument("--smoke", action="store_true")
    asyncio.run(main(ap.parse_args()))
