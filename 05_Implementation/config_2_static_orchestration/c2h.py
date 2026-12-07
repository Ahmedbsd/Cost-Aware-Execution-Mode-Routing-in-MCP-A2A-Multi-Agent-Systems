"""Configuration C2-H — keyword complexity heuristic (replication of A030's Hybrid router; D024).

A030 §3: "a routing layer classifies query complexity using keyword-based heuristics at zero LLM cost.
Simple queries are routed directly through MCP; complex queries are delegated via A2A."
A030 does not publish its exact keyword list, so this is an A030-STYLE heuristic written a priori:
  complex  if  >= 2 product ids, or a comparison/aggregation/policy cue word is present
  simple   -> M1: one agent with ALL 16 tools (identical to C1's execution path)
  complex  -> M3: the specialists selected by C2's static rule table, called IN PARALLEL (A030's coordinator
              dispatches in parallel), then one synthesis LLM call.
No LLM call is used for routing.
"""
from __future__ import annotations

import argparse
import asyncio
import re

from common import trace
from common.a2a_agents import A2ADelegator, running_a2a_specialists
from common.agent import ReActAgent
from common.config import MCP_SERVERS, RAW_RESULTS_DIR, ExperimentSettings, load_dotenv
from common.llm import LLMClient
from common.prompts import AGENT_SYSTEM, task_prompt
from common.runner import load_tasks, run_benchmark
from common.toolbox import ToolBox
from config_2_static_orchestration.c2 import SYNTH_SYSTEM, static_plan

CONFIG_ID = "C2-H"
COMPLEX_CUES = r"\bcompare\b|\bwhich of\b|\bboth\b|\btotal\b|\bpolic(y|ies)\b|\brule\b|\bunder company\b|\bfollowing\b|\band\b.*\band\b"


def is_complex(question: str) -> bool:
    q = question.lower()
    return len(set(re.findall(r"\bp\d{2}\b", q))) >= 2 or bool(re.search(COMPLEX_CUES, q))


def make_solver(llm: LLMClient, settings: ExperimentSettings):
    async def solve(task: dict) -> str:
        prompt = task_prompt(task["question"], task["answer_keys"])
        if not is_complex(task["question"]):
            trace.record("route", router="keyword_heuristic", mode="M1", agents=[])
            async with ToolBox(list(MCP_SERVERS)) as tb:
                return (await ReActAgent(llm, tb, AGENT_SYSTEM, max_steps=settings.max_agent_steps,
                                         purpose="c2h_m1").run(prompt)).final_text
        agents = static_plan(task["question"])
        trace.record("route", router="keyword_heuristic", mode="M3", agents=agents)
        d = A2ADelegator()
        outs = await asyncio.gather(*(d.send(a, f"Request: {task['question']}\nProvide the facts and numbers within "
                                                f"your domain needed for this request.") for a in agents))
        synth = prompt + "\n\nSpecialist findings:\n\n" + "\n\n".join(f"[{a}]\n{o}" for a, o in zip(agents, outs))
        resp = await llm.generate(SYNTH_SYSTEM, [{"role": "user", "text": synth}], tools=None, purpose="c2h_synthesis")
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
