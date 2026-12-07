"""Milestone 1 tests: MCP ToolBox over real HTTP, metric counting, ReAct loop and the full C1 pipeline.

Uses ScriptedLLM (deterministic, no network). These tests verify the INFRASTRUCTURE, not model quality.
"""
import json

import pytest

from common.agent import ReActAgent
from common.config import ExperimentSettings
from common.llm import LLMResponse, ScriptedLLM, ToolCall
from common.prompts import AGENT_SYSTEM
from common.runner import load_tasks, run_benchmark
from common.toolbox import ToolBox
from common.trace import RunTrace
from config_1_mcp_only.c1 import make_solver



def _answer_policy(tool_name, tool_args, answer_key, from_field):
    """Scripted LLM: 1st turn calls one tool; 2nd turn reads the tool result and answers in JSON."""
    def policy(system, messages, tools):
        if messages[-1]["role"] == "user":
            return LLMResponse(text=None, tool_calls=[ToolCall(id="c1", name=tool_name, args=tool_args)])
        result = json.loads(messages[-1]["results"][0]["content"])
        return LLMResponse(text=f"Done.\n{json.dumps({answer_key: result[from_field]})}")
    return policy


async def test_toolbox_discovery_and_calls_are_counted(mcp_servers):
    with RunTrace() as tr:
        async with ToolBox(["sales", "inventory", "finance", "knowledge"]) as tb:
            assert len(tb.specs) == 16
            assert [s.name for s in tb.specs][:2] == ["list_products", "get_sales"]   # deterministic order
            out, err = await tb.call("get_stock", {"product_id": "P01"})
            assert not err and json.loads(out)["product_id"] == "P01"
            out, err = await tb.call("get_stock", {"product_id": "P99"})
            assert err and "Unknown product_id" in out                              # actionable error text
            out, err = await tb.call("no_such_tool", {})
            assert err
    s = tr.summary()
    assert s["mcp_discovery_calls"] == 4 and s["mcp_calls"] == 2 and s["mcp_tool_errors"] == 1 and s["a2a_calls"] == 0


async def test_react_agent_stops_at_max_steps(mcp_servers):
    looping = ScriptedLLM(lambda s, m, t: LLMResponse(text=None, tool_calls=[ToolCall("x", "list_policies", {})]))
    with RunTrace() as tr:
        async with ToolBox(["knowledge"]) as tb:
            res = await ReActAgent(looping, tb, AGENT_SYSTEM, max_steps=3).run("loop forever")
    assert res.stopped_reason == "max_steps" and tr.summary()["mcp_calls"] == 3 and tr.summary()["llm_calls"] == 3


async def test_c1_end_to_end_with_scripted_llm(mcp_servers, tmp_path):
    """Full C1 pipeline -> one raw JSONL line per run with all metrics; success checked vs ground truth."""
    task = next(t for t in load_tasks("test") if t["template"] == "S-revenue")
    pid, month = task["question"].split("product ")[1].split(" ")[0], task["question"].rstrip("?").split()[-1]
    llm = ScriptedLLM(_answer_policy("get_sales", {"product_id": pid, "month": month}, "revenue_usd", "revenue_usd"))
    settings = ExperimentSettings(model_id="scripted-test-llm")
    path = await run_benchmark("C1-TEST", make_solver(llm, settings), [task], settings, llm.model_id,
                               repetitions=2, run_label="pytest", out_dir=tmp_path)
    lines = [json.loads(l) for l in path.read_text(encoding="utf-8").splitlines()]
    assert len(lines) == 2
    for r in lines:
        assert r["success"] is True and r["error"] is None
        assert r["mcp_calls"] == 1 and r["mcp_discovery_calls"] == 4 and r["a2a_calls"] == 0
        assert r["llm_calls"] == 2 and r["tokens_total"] > 0 and r["latency_s"] > 0
        assert r["settings_fingerprint"] == settings.fingerprint() and r["environment"]["packages"]["mcp"] == "2.3.0"
        assert {e["kind"] for e in r["events"]} >= {"llm_call", "mcp_call", "mcp_discovery"}


async def test_c1_wrong_answer_is_scored_as_failure(mcp_servers, tmp_path):
    task = next(t for t in load_tasks("test") if t["template"] == "S-cost")
    wrong = ScriptedLLM(lambda s, m, t: LLMResponse(text='{"unit_cost_usd": -1}'))
    settings = ExperimentSettings(model_id="scripted-test-llm")
    path = await run_benchmark("C1-TEST", make_solver(wrong, settings), [task], settings, wrong.model_id,
                               repetitions=1, run_label="pytest", out_dir=tmp_path)
    r = json.loads(path.read_text(encoding="utf-8").splitlines()[0])
    assert r["success"] is False and r["eval"]["reason"] == "mismatch" and r["mcp_calls"] == 0


async def test_agent_prunes_duplicate_and_excess_tool_calls(mcp_servers):
    """Degenerate model output (observed with a 3B model): 100 identical calls in one turn -> 1 executed."""
    def policy(s, m, t):
        if m[-1]["role"] == "user":
            dup = [ToolCall(f"d{i}", "get_policy", {"policy_id": "POL-01"}) for i in range(100)]
            many = [ToolCall(f"x{i}", "get_glossary_term", {"term": f"t{i}"}) for i in range(20)]
            return LLMResponse(None, dup + many)
        return LLMResponse('{"ok": true}')
    with RunTrace() as tr:
        async with ToolBox(["knowledge"]) as tb:
            res = await ReActAgent(ScriptedLLM(policy), tb, AGENT_SYSTEM).run("go")
    assert res.stopped_reason == "answer" and tr.summary()["mcp_calls"] == 8      # 1 unique + 7 others (cap 8)
    assert any(e["kind"] == "tool_calls_pruned" and e["emitted"] == 120 for e in tr.events)


async def test_agent_stops_cooperatively_when_budget_exhausted(mcp_servers):
    looping = ScriptedLLM(lambda s, m, t: LLMResponse(text=None, tool_calls=[ToolCall("x", "list_policies", {})]))
    with RunTrace(budget_s=0.0) as tr:
        async with ToolBox(["knowledge"]) as tb:
            res = await ReActAgent(looping, tb, AGENT_SYSTEM, max_steps=50).run("loop")
    assert res.stopped_reason == "budget" and tr.summary()["llm_calls"] == 0
