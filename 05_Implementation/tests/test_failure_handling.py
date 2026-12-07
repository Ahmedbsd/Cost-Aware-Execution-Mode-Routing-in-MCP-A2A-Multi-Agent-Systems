"""Failure handling found during the M2 smoke run (D036): specialist crashes must not hang the
orchestrator; a provider daily-quota error must stop the benchmark and mark the run invalid."""
import json


from common.a2a_agents import running_a2a_specialists
from common.config import ExperimentSettings
from common.llm import DailyQuotaExhausted, LLMResponse, ScriptedLLM
from common.runner import load_tasks, run_benchmark
from config_2_static_orchestration.c2 import make_solver

SETTINGS = ExperimentSettings(model_id="scripted-test-llm")


def _boom(system, messages, tools):
    raise RuntimeError("specialist LLM crashed")


def _quota(system, messages, tools):
    raise DailyQuotaExhausted("provider daily request quota exhausted")


async def test_specialist_crash_is_reported_not_hung(mcp_servers, tmp_path):
    task = next(t for t in load_tasks("test") if t["template"] == "S-cost")
    with running_a2a_specialists(lambda: ScriptedLLM(_boom), SETTINGS):
        path = await run_benchmark("C2-TEST", make_solver(ScriptedLLM(lambda *a: LLMResponse("{}")), SETTINGS), [task],
                                   SETTINGS, "scripted-test-llm", repetitions=1, run_label="pytest", out_dir=tmp_path)
    r = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
    assert r["latency_s"] < 30 and r["valid"] is True and r["success"] is False      # a genuine (scored) failure
    err = next(e for e in r["events"] if e["kind"] == "specialist_error")
    assert err["agent"] == "FinanceAgent" and "crashed" in err["message"]


async def test_daily_quota_stops_benchmark_and_marks_invalid(mcp_servers, tmp_path):
    tasks = [t for t in load_tasks("test") if t["template"] == "S-cost"][:2]
    with running_a2a_specialists(lambda: ScriptedLLM(_quota), SETTINGS):
        path = await run_benchmark("C2-TEST", make_solver(ScriptedLLM(lambda *a: LLMResponse("{}")), SETTINGS), tasks,
                                   SETTINGS, "scripted-test-llm", repetitions=2, run_label="pytest", out_dir=tmp_path)
    lines = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()]
    assert len(lines) == 1                                     # stopped after the first invalid run
    assert lines[0]["valid"] is False and lines[0]["error"].startswith("quota_exhausted")
