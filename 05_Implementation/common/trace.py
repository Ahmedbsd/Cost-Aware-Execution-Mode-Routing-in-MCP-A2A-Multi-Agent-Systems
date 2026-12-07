"""Per-run event trace and metric aggregation (definitions: experimental_design.md §3, D015).

A RunTrace is bound to the current asyncio context (contextvars), so every LLM call and every
MCP/A2A call made while solving one task is recorded in the same trace.
"""
from __future__ import annotations

import contextvars
import time
from dataclasses import dataclass, field
from typing import Any

_current: contextvars.ContextVar["RunTrace | None"] = contextvars.ContextVar("run_trace", default=None)


@dataclass
class RunTrace:
    events: list[dict[str, Any]] = field(default_factory=list)
    t0: float = field(default_factory=time.perf_counter)
    budget_s: float | None = None          # net-time budget, checked cooperatively by agents (D041)

    def over_budget(self) -> bool:
        if self.budget_s is None:
            return False
        waits = sum(e.get("seconds", 0.0) for e in self.events if e["kind"] == "rate_limit_wait")
        return (time.perf_counter() - self.t0 - waits) > self.budget_s

    # ---- context binding
    def __enter__(self) -> "RunTrace":
        self._token = _current.set(self)
        self.t0 = time.perf_counter()
        return self

    def __exit__(self, *exc) -> None:
        _current.reset(self._token)

    # ---- recording
    def add(self, kind: str, **data: Any) -> None:
        self.events.append({"kind": kind, "t": round(time.perf_counter() - self.t0, 4), **data})

    def merge_remote(self, events: list[dict[str, Any]], origin: str) -> None:
        """Merge events reported by a remote agent (e.g. an A2A specialist's own LLM/MCP calls)."""
        for e in events:
            self.events.append({**e, "origin": origin})

    # ---- aggregation
    def summary(self) -> dict[str, Any]:
        llm = [e for e in self.events if e["kind"] == "llm_call"]
        count = lambda k: sum(1 for e in self.events if e["kind"] == k)
        tok_in = sum(e.get("input_tokens", 0) for e in llm)
        tok_out = sum(e.get("output_tokens", 0) for e in llm)
        tok_think = sum(e.get("thinking_tokens", 0) for e in llm)
        return {
            "llm_calls": len(llm),
            "tokens_input": tok_in, "tokens_output": tok_out, "tokens_thinking": tok_think,
            "tokens_total": tok_in + tok_out + tok_think,
            "mcp_calls": count("mcp_call"),                 # tools/call only (D015)
            "mcp_tool_errors": sum(1 for e in self.events if e["kind"] == "mcp_call" and e.get("is_error")),
            "mcp_discovery_calls": count("mcp_discovery"),  # tools/list (+ server/discover if used)
            "a2a_calls": count("a2a_call"),                 # SendMessage / SendStreamingMessage (D015)
            "a2a_other_calls": count("a2a_other"),          # Agent Card fetch, GetTask, follow-ups
            "rate_limit_wait_s": round(sum(e.get("seconds", 0.0) for e in self.events if e["kind"] == "rate_limit_wait"), 3),
        }


def current() -> RunTrace | None:
    return _current.get()


def record(kind: str, **data: Any) -> None:
    t = _current.get()
    if t is not None:
        t.add(kind, **data)
