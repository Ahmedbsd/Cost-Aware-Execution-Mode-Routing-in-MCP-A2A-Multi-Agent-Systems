"""Calibrate the CAEM-Router estimator on the CALIBRATION split only (never on test tasks) [DD7].

For every calibration task, run each feasible execution mode once (forced), record tokens, latency and
success, fit the estimator, and save it to 06_Experiments/evaluation/c3_calibration.json.
Raw calibration runs go to 06_Experiments/raw_results/_calibration/ (kept, never analysed as results).

Run (from 05_Implementation/):  .venv/Scripts/python.exe -m config_3_adaptive_orchestration.calibrate
"""
from __future__ import annotations

import asyncio
import json

from common.config import RAW_RESULTS_DIR, ExperimentSettings, load_dotenv
from common.runner import load_tasks, run_benchmark
from config_3_adaptive_orchestration.c3 import CALIBRATION_FILE, make_solver
from config_3_adaptive_orchestration.estimator import Estimator


def rows_from_runs(path) -> list[dict]:
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        r = json.loads(line)
        route = next((e for e in r["events"] if e["kind"] == "route"), None)
        if route is None or not r.get("valid", True) or (r["error"] or "").startswith("quota"):
            continue
        rows.append({"mode": route["mode"], "features": route["features"], "tokens": r["tokens_total"],
                     "latency": r["latency_s"], "success": r["success"]})
    return rows


async def calibrate(llm, settings, tasks, out_dir=RAW_RESULTS_DIR / "_calibration", save_to=CALIBRATION_FILE) -> Estimator:
    rows = []
    for mode in ("M1", "M2", "M3"):
        # M2 only applies to single-capability tasks, M3 to multi-capability ones (feasibility, DD10)
        subset = [t for t in tasks if (len(t["capabilities"]) == 1) == (mode == "M2") or mode == "M1"]
        if not subset:
            continue
        path = await run_benchmark(f"C3-calib-{mode}", make_solver(llm, settings, Estimator(), force_mode=mode),
                                   subset, settings, llm.model_id, repetitions=1, run_label="calibration", out_dir=out_dir)
        rows += rows_from_runs(path)
    est = Estimator.fit(rows)
    save_to.parent.mkdir(parents=True, exist_ok=True)
    est.save(save_to)
    print(f"calibrated on {len(rows)} runs -> {save_to}")
    return est


async def main() -> None:
    from common.a2a_agents import running_a2a_specialists
    from common.llm import make_llm
    from common.tools.launch import running_mcp_servers
    load_dotenv()
    settings = ExperimentSettings()
    llm = make_llm(settings)
    with running_mcp_servers(), running_a2a_specialists(lambda: make_llm(settings), settings):
        await calibrate(llm, settings, load_tasks("calibration"))


if __name__ == "__main__":
    asyncio.run(main())
