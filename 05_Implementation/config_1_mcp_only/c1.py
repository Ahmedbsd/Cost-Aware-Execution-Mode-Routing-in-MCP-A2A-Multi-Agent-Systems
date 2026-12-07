"""Configuration 1 — MCP-only: one agent, all 16 tools of the 4 shared MCP servers, no A2A.

Execution mode M1 for every task (experimental_design.md §1). Uses the shared ReActAgent,
ToolBox, prompts, evaluator and runner (identical conditions with C2/C3).

Run (from 05_Implementation/):
    .venv/Scripts/python.exe -m config_1_mcp_only.c1 --split test --reps 5
    .venv/Scripts/python.exe -m config_1_mcp_only.c1 --split test --reps 1 --limit 3 --label smoke
"""
from __future__ import annotations

import argparse
import asyncio

from common.agent import ReActAgent
from common.config import MCP_SERVERS, RAW_RESULTS_DIR, ExperimentSettings, load_dotenv
from common.llm import LLMClient
from common.prompts import AGENT_SYSTEM, task_prompt
from common.runner import load_tasks, run_benchmark
from common.toolbox import ToolBox

CONFIG_ID = "C1"


def make_solver(llm: LLMClient, settings: ExperimentSettings):
    async def solve(task: dict) -> str:
        async with ToolBox(list(MCP_SERVERS)) as tb:            # all 4 servers -> 16 tools
            agent = ReActAgent(llm, tb, AGENT_SYSTEM, max_steps=settings.max_agent_steps, purpose="c1_agent")
            result = await agent.run(task_prompt(task["question"], task["answer_keys"]))
            return result.final_text
    return solve


async def main(args) -> None:
    from common.llm import make_llm
    from common.tools.launch import running_mcp_servers
    load_dotenv()
    settings = ExperimentSettings()
    llm = make_llm(settings)
    tasks = load_tasks(args.split, tiers=args.tiers, limit=args.limit)
    with running_mcp_servers():
        path = await run_benchmark(CONFIG_ID, make_solver(llm, settings), tasks, settings, llm.model_id,
                                   repetitions=args.reps, run_label=args.label,
                                   out_dir=RAW_RESULTS_DIR / "_smoke" if args.smoke else RAW_RESULTS_DIR)
    print("raw results:", path)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--split", default="test", choices=["test", "calibration"])
    ap.add_argument("--reps", type=int, default=ExperimentSettings().repetitions)
    ap.add_argument("--tiers", nargs="*", default=None)
    ap.add_argument("--limit", type=int, default=None)
    ap.add_argument("--label", default="")
    ap.add_argument("--smoke", action="store_true", help="write to raw_results/_smoke (never analysed)")
    asyncio.run(main(ap.parse_args()))
