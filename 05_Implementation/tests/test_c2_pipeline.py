"""Milestone 2 tests: A2A specialists (real JSON-RPC over HTTP), metric merging across the A2A
boundary, the static rule table and the full C2 pipeline (M2 and M3 paths). ScriptedLLM only."""
import json
import re

import pytest

from common.a2a_agents import SPECIALISTS, A2ADelegator, running_a2a_specialists
from common.config import ExperimentSettings
from common.llm import LLMResponse, ScriptedLLM, ToolCall
from common.runner import load_tasks, run_benchmark
from common.trace import RunTrace
from config_2_static_orchestration.c2 import make_solver, static_plan

SETTINGS = ExperimentSettings(model_id="scripted-test-llm")
FIRST_CALL = {"list_products": {}, "get_unit_cost": None, "list_policies": {}, "get_stock": None}


def specialist_policy(system, messages, tools):
    """Specialist turn 1: call one tool of its own server; turn 2: report (JSON if a JSON answer is asked)."""
    user = messages[0]["text"]
    pid = (re.search(r"\bP\d{2}\b", user) or re.search(r"P\d{2}", "P01")).group(0)
    names = [t.name for t in tools or []]
    if messages[-1]["role"] == "user":
        if "get_unit_cost" in names:
            return LLMResponse(None, [ToolCall("a", "get_unit_cost", {"product_id": pid})])
        if "get_stock" in names:
            return LLMResponse(None, [ToolCall("a", "get_stock", {"product_id": pid})])
        if "list_policies" in names:
            return LLMResponse(None, [ToolCall("a", "get_policy", {"policy_id": "POL-01"})])
        return LLMResponse(None, [ToolCall("a", "list_products", {})])
    result = json.loads(messages[-1]["results"][0]["content"])
    if "unit_cost_usd" in result and "JSON object" in user:
        return LLMResponse(f'Unit cost found.\n{{"unit_cost_usd": {result["unit_cost_usd"]}}}')
    return LLMResponse(f"Findings: {json.dumps(result)[:200]}")


def synth_policy(system, messages, tools):
    assert tools is None                                   # the orchestrator has no tools in C2
    return LLMResponse('{"reorder_needed": false, "reorder_quantity": 0}')


@pytest.fixture(scope="module")
def specialists(mcp_servers):
    with running_a2a_specialists(lambda: ScriptedLLM(specialist_policy), SETTINGS):
        yield


def test_static_rules():
    assert static_plan("What is the unit cost in USD of product P03?") == ["FinanceAgent"]
    assert static_plan("Should we restock P07? If yes, how many units?") == ["PolicyAgent", "InventoryAgent"]
    assert set(static_plan("Can we afford to restock P01, P02 and P03?")) >= {"InventoryAgent", "FinanceAgent", "PolicyAgent"}
    assert static_plan("gross margin percentage of product P02 in 2026-01") == ["PolicyAgent", "SalesAgent", "FinanceAgent"]
    assert static_plan("Tell me something") == ["PolicyAgent", "InventoryAgent", "SalesAgent", "FinanceAgent"]


async def test_agent_cards_and_delegation_metrics(specialists):
    d = A2ADelegator()
    with RunTrace() as tr:
        card = await d.card("FinanceAgent")
        ans = await d.send("FinanceAgent", "What is the unit cost of P05?")       # card reused (cached)
    assert card.name == "FinanceAgent" and card.skills[0].id == "finance"
    assert card.supported_interfaces[0].protocol_binding == "JSONRPC"
    s = tr.summary()
    assert "unit_cost_usd" in ans
    assert s["a2a_calls"] == 1 and s["a2a_other_calls"] == 1             # card was fetched once
    assert s["mcp_calls"] == 1 and s["mcp_discovery_calls"] == 1          # merged from the specialist
    assert s["llm_calls"] == 2 and isinstance(tr.events[-1].get("input_tokens", 0), int)
    assert all(e.get("origin") == "FinanceAgent" for e in tr.events if e["kind"] in ("llm_call", "mcp_call"))


async def test_c2_m2_single_delegation_end_to_end(specialists, tmp_path):
    task = next(t for t in load_tasks("test") if t["template"] == "S-cost")
    orch = ScriptedLLM(lambda *a: pytest.fail("orchestrator LLM must not be called on the M2 path"))
    path = await run_benchmark("C2-TEST", make_solver(orch, SETTINGS), [task], SETTINGS, "scripted-test-llm",
                               repetitions=1, run_label="pytest", out_dir=tmp_path)
    r = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
    route = next(e for e in r["events"] if e["kind"] == "route")
    assert route["mode"] == "M2" and route["agents"] == ["FinanceAgent"]
    assert r["success"] is True and r["a2a_calls"] == 1 and r["mcp_calls"] == 1 and r["llm_calls"] == 2


async def test_c2_m3_pipeline_end_to_end(specialists, tmp_path):
    task = next(t for t in load_tasks("test") if t["template"] == "M-reorder" and not t["hidden_complexity"])
    path = await run_benchmark("C2-TEST", make_solver(ScriptedLLM(synth_policy), SETTINGS), [task], SETTINGS,
                               "scripted-test-llm", repetitions=1, run_label="pytest", out_dir=tmp_path)
    r = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
    route = next(e for e in r["events"] if e["kind"] == "route")
    assert route["mode"] == "M3" and route["agents"] == ["PolicyAgent", "InventoryAgent"]
    assert r["a2a_calls"] == 2 and r["a2a_other_calls"] == 2
    assert r["mcp_calls"] == 2                                            # one per specialist, merged
    assert r["llm_calls"] == 2 * 2 + 1                                    # 2 specialists x 2 turns + synthesis
    assert any(e["kind"] == "llm_call" and e["purpose"] == "c2_synthesis" for e in r["events"])
    assert r["error"] is None
