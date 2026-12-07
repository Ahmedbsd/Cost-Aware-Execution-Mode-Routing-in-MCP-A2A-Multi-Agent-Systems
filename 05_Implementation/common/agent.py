"""The single ReAct-style tool loop used by C1 AND by every A2A specialist (identical paradigm, D016-c).

Loop: LLM -> (tool calls -> MCP tools/call -> results) ... until the LLM answers without tool calls
or max_steps is reached.
"""
from __future__ import annotations

import asyncio
import json
from dataclasses import dataclass

from common import trace
from common.llm import LLMClient
from common.toolbox import ToolBox


@dataclass
class AgentResult:
    final_text: str
    steps: int
    stopped_reason: str            # "answer" | "max_steps" | "empty"


class ReActAgent:
    def __init__(self, llm: LLMClient, toolbox: ToolBox, system_prompt: str, max_steps: int = 12,
                 purpose: str = "agent", max_calls_per_turn: int = 8):
        self.llm, self.toolbox, self.system, self.max_steps, self.purpose = llm, toolbox, system_prompt, max_steps, purpose
        self.max_calls_per_turn = max_calls_per_turn

    async def run(self, user_text: str) -> AgentResult:
        messages: list[dict] = [{"role": "user", "text": user_text}]
        for step in range(1, self.max_steps + 1):
            tr = trace.current()
            if tr is not None and tr.over_budget():          # cooperative stop: in-flight LLM calls can't be cancelled
                trace.record("budget_exhausted", step=step)
                return AgentResult(messages[-2].get("text") or "" if len(messages) > 1 else "", step, "budget")
            resp = await self.llm.generate(self.system, messages, self.toolbox.specs, purpose=self.purpose)
            messages.append({"role": "assistant", "text": resp.text, "tool_calls": resp.tool_calls, "raw": resp.raw})
            if not resp.tool_calls:
                if resp.text:
                    return AgentResult(resp.text, step, "answer")
                return AgentResult("", step, "empty")
            # Guard against degenerate outputs (observed: ~100 identical calls in one turn, D039):
            # drop exact duplicates within the turn and cap the number of calls. Same rule everywhere.
            calls, seen = [], set()
            for c in resp.tool_calls:
                key = (c.name, json.dumps(c.args, sort_keys=True, default=str))
                if key not in seen:
                    seen.add(key); calls.append(c)
            if len(calls) > self.max_calls_per_turn or len(calls) < len(resp.tool_calls):
                trace.record("tool_calls_pruned", emitted=len(resp.tool_calls), kept=min(len(calls), self.max_calls_per_turn))
            calls = calls[: self.max_calls_per_turn]
            if len(calls) < len(resp.tool_calls):
                messages[-1]["raw"] = _trim_raw(resp.raw, [resp.tool_calls.index(c) for c in calls])
            messages[-1]["tool_calls"] = calls
            # tool calls of one turn are independent requests -> executed concurrently
            outputs = await asyncio.gather(*(self.toolbox.call(c.name, c.args) for c in calls))
            messages.append({"role": "tool", "results": [
                {"id": c.id, "name": c.name, "content": out} for c, (out, _err) in zip(calls, outputs)]})
        trace.record("agent_max_steps", steps=self.max_steps)
        return AgentResult(messages[-2].get("text") or "", self.max_steps, "max_steps")


def _trim_raw(raw, keep_idx: list[int]):
    """Keep only the executed tool calls in the replayed assistant message, so that tool calls and tool
    results always match (Ollama / scripted dict messages)."""
    if isinstance(raw, dict) and isinstance(raw.get("tool_calls"), list):
        return {**raw, "tool_calls": [raw["tool_calls"][i] for i in keep_idx if i < len(raw["tool_calls"])]}
    return raw
