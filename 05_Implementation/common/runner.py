"""Benchmark runner shared by all configurations.

For each (task, repetition): bind a RunTrace, call the configuration's `solve` coroutine, evaluate
the answer, and append ONE JSON line to 06_Experiments/raw_results/<config>/<run_id>.jsonl.
Raw result files are append-only and never edited afterwards.
"""
from __future__ import annotations

import asyncio
import datetime as dt
import importlib.metadata as md
import json
import platform
import time
import traceback
import uuid
from pathlib import Path
from typing import Awaitable, Callable

from common import evaluator
from common.llm import DailyQuotaExhausted
from common.config import RAW_RESULTS_DIR, TASKS_DIR, ExperimentSettings
from common.trace import RunTrace

SolveFn = Callable[[dict], Awaitable[str]]     # task -> final answer text


def load_tasks(split: str = "test", tiers: list[str] | None = None, limit: int | None = None) -> list[dict]:
    rows = [json.loads(l) for l in (TASKS_DIR / f"{split}.jsonl").read_text(encoding="utf-8").splitlines() if l.strip()]
    if tiers:
        rows = [r for r in rows if r["tier"] in tiers]
    return rows[:limit] if limit else rows


def environment_info() -> dict:
    pk = {}
    for name in ("mcp", "a2a-sdk", "httpx", "pydantic"):
        try:
            pk[name] = md.version(name)
        except md.PackageNotFoundError:
            pk[name] = None
    return {"python": platform.python_version(), "packages": pk}


async def run_benchmark(config_id: str, solve: SolveFn, tasks: list[dict], settings: ExperimentSettings,
                        model_id: str, repetitions: int, run_label: str = "", out_dir: Path = RAW_RESULTS_DIR) -> Path:
    run_id = f"{dt.datetime.now().strftime('%Y%m%dT%H%M%S')}_{run_label or 'run'}_{uuid.uuid4().hex[:6]}"
    path = out_dir / config_id / f"{run_id}.jsonl"
    path.parent.mkdir(parents=True, exist_ok=True)
    env = environment_info()
    with path.open("a", encoding="utf-8") as fh:
        for rep in range(1, repetitions + 1):
            for task in tasks:
                with RunTrace(budget_s=settings.task_timeout_s) as tr:
                    t0 = time.perf_counter()
                    error, final_text = None, ""
                    try:
                        final_text = await asyncio.wait_for(solve(task), timeout=settings.raw_timeout_s)
                    except asyncio.TimeoutError:
                        error = "timeout"
                    except DailyQuotaExhausted as e:
                        error = f"quota_exhausted: {e}"
                    except Exception as e:  # recorded, never hidden
                        error = f"{type(e).__name__}: {e}"
                        tr.add("exception", detail=traceback.format_exc()[-2000:])
                    elapsed = time.perf_counter() - t0
                summ = tr.summary()
                net = elapsed - summ["rate_limit_wait_s"]
                if not error and net > settings.task_timeout_s:
                    error = "timeout"                         # same net-time limit for every configuration
                ev = evaluator.evaluate(task["expected"], final_text) if not error else \
                    {"success": False, "parsed": None, "per_key": {}, "reason": "error"}
                line = {
                    "run_id": run_id, "config": config_id, "task_id": task["task_id"], "tier": task["tier"],
                    "template": task["template"], "hidden_complexity": task["hidden_complexity"],
                    "repetition": rep, "timestamp": dt.datetime.now().isoformat(timespec="seconds"),
                    "model_id": model_id, "settings_fingerprint": settings.fingerprint(), "seed": settings.seed,
                    "environment": env, "success": ev["success"], "eval": ev, "error": error,
                    "valid": not (error or "").startswith("quota_exhausted"),   # invalid runs are excluded from analysis
                    "latency_s": round(net, 4), "wall_clock_s": round(elapsed, 4), **summ, "final_text": final_text, "events": tr.events,
                }
                fh.write(json.dumps(line, ensure_ascii=False) + "\n")
                fh.flush()
                print(f"[{config_id}] rep {rep} {task['task_id']:<8} success={ev['success']!s:<5} "
                      f"t={net:6.2f}s (wait {summ['rate_limit_wait_s']:.0f}s) tok={line['tokens_total']:>6} mcp={line['mcp_calls']:>2} "
                      f"a2a={line['a2a_calls']:>2} err={error or '-'}")
                if not line["valid"]:
                    print("STOP: provider daily quota exhausted. Resume later with the same settings; "
                          "this run line is marked valid=false and excluded from analysis.")
                    return path
    return path
