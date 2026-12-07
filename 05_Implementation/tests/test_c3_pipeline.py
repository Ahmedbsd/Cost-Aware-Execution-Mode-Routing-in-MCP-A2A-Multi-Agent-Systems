"""Milestone 3 tests: capability index, estimator, CAEM-Router paths (fast / full / escalation),
M3 DAG execution with parallel levels, calibration, and the C2-H keyword heuristic. ScriptedLLM only."""
import json

import pytest

from common.a2a_agents import running_a2a_specialists
from common.config import ExperimentSettings
from common.llm import LLMResponse, ScriptedLLM, ToolCall
from common.runner import load_tasks, run_benchmark
from config_2_static_orchestration.c2h import is_complex
from config_3_adaptive_orchestration.c3 import _levels, make_solver, parse_profile
from config_3_adaptive_orchestration.calibrate import calibrate
from config_3_adaptive_orchestration.capability_index import Entry, build_index
from config_3_adaptive_orchestration.estimator import Estimator

SETTINGS = ExperimentSettings(model_id="scripted-test-llm")


# ------------------------------------------------------------------ pure units
def test_capability_index_ranks_relevant_server():
    idx = build_index({"finance": [("get_unit_cost", "Unit cost of a product in USD.")],
                       "sales": [("get_sales", "Units sold and revenue (USD) of one product in one month.")]},
                      {"FinanceAgent": ("finance", "Unit costs (USD), currency conversion, margins, budgets.")})
    hits = idx.search("What is the unit cost in USD of product P03?")
    assert hits[0].entry.capability == "finance"
    assert isinstance(hits[0].entry, Entry)


def test_profile_parsing_and_levels():
    goals = parse_profile('{"subgoals": [{"id": "a", "capability": "inventory", "goal": "stock", "depends_on": []},'
                          '{"id": "b", "capability": "finance", "goal": "cost", "depends_on": ["a"]},'
                          '{"id": "c", "capability": "knowledge", "goal": "rule", "depends_on": []}]}', ["sales"])
    assert [[g["id"] for g in lvl] for lvl in _levels(goals)] == [["a", "c"], ["b"]]
    assert parse_profile("not json", ["sales", "finance"])[1]["capability"] == "finance"     # fallback


def test_estimator_fit_and_predict():
    f1 = {"n_caps": 1, "n_sub": 1, "n_tools": 4, "n_agents": 1, "depth": 1}
    f3 = {"n_caps": 3, "n_sub": 3, "n_tools": 12, "n_agents": 3, "depth": 2}
    rows = ([{"mode": "M1", "features": f1, "tokens": 2000, "latency": 10, "success": True}] * 3
            + [{"mode": "M1", "features": f3, "tokens": 12000, "latency": 60, "success": False}] * 3
            + [{"mode": "M3", "features": f3, "tokens": 7000, "latency": 40, "success": True}] * 3)
    est = Estimator.fit(rows)
    assert est.predict("M1", f3)[0] > est.predict("M3", f3)[0]            # learned crossover shape
    assert est.p_success("M3", f3) > est.p_success("M1", f3)
    est.update("M3", f3, tokens=14000, latency=80)
    assert est.ratio["M3"] > 1.0                                          # online cost correction


def test_c2h_keyword_heuristic():
    assert not is_complex("What is the unit cost in USD of product P03?")
    assert is_complex("Compare the gross margin percentages of products P01 and P02 in 2026-03.")
    assert is_complex("According to the company reorder policy, does product P04 need to be reordered?")
    assert not is_complex("Should we restock P07? If yes, how many units?")        # hidden complexity (H2)


# ------------------------------------------------------------------ end-to-end with scripted LLMs
def specialist_policy(system, messages, tools):
    names = [t.name for t in tools or []]
    if messages[-1]["role"] == "user":
        tool = next(n for n in ("get_stock", "get_unit_cost", "get_policy", "get_sales") if n in names)
        args = {"policy_id": "POL-01"} if tool == "get_policy" else {"product_id": "P01"}
        if tool == "get_sales":
            args["month"] = "2026-01"
        return LLMResponse(None, [ToolCall("t", tool, args)])
    return LLMResponse(f"Findings: {messages[-1]['results'][0]['content'][:120]}")


def orchestrator_policy(system, messages, tools):
    if "You plan how to answer" in system:                               # task profile
        return LLMResponse('{"subgoals": [{"id": "g1", "capability": "inventory", "goal": "stock", "depends_on": []},'
                           '{"id": "g2", "capability": "knowledge", "goal": "rule", "depends_on": []},'
                           '{"id": "g3", "capability": "finance", "goal": "cost", "depends_on": ["g1", "g2"]}]}')
    if tools:                                                             # M1 agent: one tool call then answer
        if messages[-1]["role"] == "user":
            return LLMResponse(None, [ToolCall("t", "get_unit_cost", {"product_id": messages[0]["text"].split("product ")[1][:3]})])
        cost = json.loads(messages[-1]["results"][0]["content"])["unit_cost_usd"]
        return LLMResponse(f'{{"unit_cost_usd": {cost}}}')
    return LLMResponse('{"total_cost_eur": 1.0, "approved": true}')     # synthesis


@pytest.fixture(scope="module")
def specialists(mcp_servers):
    with running_a2a_specialists(lambda: ScriptedLLM(specialist_policy), SETTINGS):
        yield


async def _run(task, solver, tmp_path):
    path = await run_benchmark("C3-TEST", solver, [task], SETTINGS, "scripted-test-llm", 1, "pytest", tmp_path)
    return json.loads(path.read_text(encoding="utf-8").splitlines()[0])


async def test_c3_fast_path_simple_task(specialists, tmp_path):
    task = next(t for t in load_tasks("test") if t["template"] == "S-cost")
    r = await _run(task, make_solver(ScriptedLLM(orchestrator_policy), SETTINGS, Estimator()), tmp_path)
    route = next(e for e in r["events"] if e["kind"] == "route")
    assert route["path"] == "fast" and route["mode"] == "M1" and route["features"]["retrieved_caps"] == ["finance"]
    assert not any(e.get("purpose") == "c3_profile" for e in r["events"])         # no routing LLM call
    assert r["success"] is True and r["a2a_calls"] == 0 and r["mcp_calls"] == 1
    assert r["a2a_other_calls"] == 4 and r["mcp_discovery_calls"] == 4 + 1        # index build + M1 toolbox


async def test_c3_full_path_m3_dag(specialists, tmp_path):
    task = next(t for t in load_tasks("test") if t["template"] == "C-budget")
    f3 = {"n_caps": 3, "n_sub": 3, "n_tools": 12, "n_agents": 3, "depth": 2}
    est = Estimator.fit([{"mode": "M1", "features": f3, "tokens": 20000, "latency": 90, "success": False}] * 2
                        + [{"mode": "M3", "features": f3, "tokens": 6000, "latency": 30, "success": True}] * 2)
    r = await _run(task, make_solver(ScriptedLLM(orchestrator_policy), SETTINGS, est), tmp_path)
    route = next(e for e in r["events"] if e["kind"] == "route")
    assert route["path"] == "full" and route["mode"] == "M3" and set(route["scores"]) == {"M1", "M3"}
    assert route["features"]["depth"] == 2 and r["a2a_calls"] == 3                 # 2 parallel + 1 dependent
    assert any(e.get("purpose") == "c3_synthesis" for e in r["events"]) and r["error"] is None


async def test_c3_escalates_when_answer_incomplete(specialists, tmp_path):
    task = next(t for t in load_tasks("test") if t["template"] == "S-cost")
    def bad_m1(system, messages, tools):                                  # M1 never returns the JSON keys
        return LLMResponse("I am not sure.") if tools else orchestrator_policy(system, messages, tools)
    r = await _run(task, make_solver(ScriptedLLM(bad_m1), SETTINGS, Estimator()), tmp_path)
    esc = next(e for e in r["events"] if e["kind"] == "escalation")
    assert esc["from_mode"] == "M1" and esc["to_mode"] == "M2" and r["a2a_calls"] == 1


async def test_calibration_produces_estimator(specialists, tmp_path):
    cal = [t for t in load_tasks("calibration") if t["template"] in ("S-supplier", "C-budget")]
    est = await calibrate(ScriptedLLM(orchestrator_policy), SETTINGS, cal, out_dir=tmp_path, save_to=tmp_path / "c.json")
    assert (tmp_path / "c.json").exists() and {k.split("|")[0] for k in est.coef} >= {"M1"}
    assert Estimator.load(tmp_path / "c.json").tok_ref > 0
