"""Provider-neutral LLM interface with function calling.

- OllamaLLM: the experimental model (served by Ollama); settings come from ExperimentSettings.
- ScriptedLLM: deterministic stand-in for tests (no network). NEVER used for reported results.

Internal message format:
  {"role": "user", "text": str}
  {"role": "assistant", "text": str | None, "tool_calls": [ToolCall], "raw": provider object}
  {"role": "tool", "results": [{"id", "name", "content": str}]}
"""
from __future__ import annotations

import os
import time
from dataclasses import dataclass, field
from typing import Any, Callable, Protocol

from common import trace
from common.config import ExperimentSettings


class DailyQuotaExhausted(RuntimeError):
    """Provider daily request cap reached. NOT a task failure: the benchmark must stop and the run is invalid."""


@dataclass
class ToolSpec:
    name: str
    description: str
    parameters: dict[str, Any]          # JSON Schema (from MCP inputSchema)


@dataclass
class ToolCall:
    id: str
    name: str
    args: dict[str, Any]


@dataclass
class Usage:
    input_tokens: int = 0
    output_tokens: int = 0
    thinking_tokens: int = 0


@dataclass
class LLMResponse:
    text: str | None
    tool_calls: list[ToolCall] = field(default_factory=list)
    usage: Usage = field(default_factory=Usage)
    raw: Any = None


class LLMClient(Protocol):
    model_id: str

    async def generate(self, system: str, messages: list[dict], tools: list[ToolSpec] | None = None,
                       purpose: str = "agent") -> LLMResponse: ...


def _record(model_id: str, purpose: str, resp: LLMResponse, dt: float) -> None:
    trace.record("llm_call", model=model_id, purpose=purpose, duration_s=round(dt, 4),
                 input_tokens=resp.usage.input_tokens, output_tokens=resp.usage.output_tokens,
                 thinking_tokens=resp.usage.thinking_tokens, n_tool_calls=len(resp.tool_calls))


# ------------------------------------------------------------------------------------------ Ollama (local)
class OllamaLLM:
    """Local open model served by Ollama (http://127.0.0.1:11434), native /api/chat with tools.
    Same settings as every other component: temperature 0, seed 42, fixed num_ctx and max output."""

    def __init__(self, settings: ExperimentSettings, base_url: str | None = None, timeout_s: float = 900.0):
        import httpx
        if settings.model_id in ("", "UNSET"):
            raise RuntimeError("EXPERIMENT_MODEL_ID is not set (exact Ollama tag, e.g. qwen2.5:3b).")
        self.settings, self.model_id = settings, settings.model_id
        self.base_url = (base_url or os.environ.get("OLLAMA_URL", "http://127.0.0.1:11434")).rstrip("/")
        self._httpx, self._timeout = httpx, timeout_s

    def _messages(self, system: str, messages: list[dict]) -> list[dict]:
        out = [{"role": "system", "content": system}]
        for m in messages:
            if m["role"] == "user":
                out.append({"role": "user", "content": m["text"]})
            elif m["role"] == "assistant":
                out.append(m["raw"])                       # original assistant message (incl. tool_calls)
            elif m["role"] == "tool":
                out += [{"role": "tool", "tool_name": r["name"], "content": r["content"]} for r in m["results"]]
        return out

    async def generate(self, system, messages, tools=None, purpose="agent") -> LLMResponse:
        body = {"model": self.model_id, "messages": self._messages(system, messages), "stream": False,
                "keep_alive": "30m", "think": False,          # thinking disabled (experimental_design §2.4)
                "options": {"temperature": self.settings.temperature, "seed": self.settings.seed,
                            "num_ctx": self.settings.num_ctx, "num_predict": self.settings.max_output_tokens}}
        if tools:
            body["tools"] = [{"type": "function", "function": {"name": s.name, "description": s.description,
                                                               "parameters": s.parameters}} for s in tools]
        t0 = time.perf_counter()
        async with self._httpx.AsyncClient(timeout=self._timeout) as hc:
            r = await hc.post(f"{self.base_url}/api/chat", json=body)
        dt = time.perf_counter() - t0
        if r.status_code != 200:
            raise RuntimeError(f"Ollama HTTP {r.status_code}: {r.text[:300]}")
        data = r.json()
        msg = data.get("message", {}) or {}
        calls = [ToolCall(id=f"call_{i}", name=tc["function"]["name"], args=dict(tc["function"].get("arguments") or {}))
                 for i, tc in enumerate(msg.get("tool_calls") or [])]
        usage = Usage(input_tokens=int(data.get("prompt_eval_count", 0)), output_tokens=int(data.get("eval_count", 0)))
        if usage.input_tokens >= self.settings.num_ctx:
            trace.record("context_overflow", purpose=purpose, prompt_tokens=usage.input_tokens)
        resp = LLMResponse(text=(msg.get("content") or None), tool_calls=calls, usage=usage,
                           raw={k: v for k, v in msg.items() if k in ("role", "content", "tool_calls")})
        _record(self.model_id, purpose, resp, dt)
        return resp


def make_llm(settings: ExperimentSettings) -> "LLMClient":
    """The single LLM factory used by every configuration (same provider and model everywhere)."""
    if settings.provider == "ollama":
        return OllamaLLM(settings)
    raise RuntimeError(f"Unknown EXPERIMENT_PROVIDER '{settings.provider}'")


# ------------------------------------------------------------------------------------------ Scripted (tests)
class ScriptedLLM:
    """Deterministic LLM for tests. `policy(system, messages, tools) -> LLMResponse` decides each turn.
    Token usage is approximated as characters/4 so that metric aggregation can be tested."""
    model_id = "scripted-test-llm"

    def __init__(self, policy: Callable[[str, list[dict], list[ToolSpec] | None], LLMResponse]):
        self.policy = policy

    async def generate(self, system, messages, tools=None, purpose="agent") -> LLMResponse:
        t0 = time.perf_counter()
        resp = self.policy(system, messages, tools)
        prompt_chars = len(system) + sum(len(str(m.get("text") or m.get("results") or "")) for m in messages) \
            + sum(len(s.description) + len(str(s.parameters)) for s in (tools or []))
        resp.usage = Usage(input_tokens=prompt_chars // 4, output_tokens=len(resp.text or "") // 4 + 10 * len(resp.tool_calls))
        resp.raw = resp.raw or {"text": resp.text, "tool_calls": resp.tool_calls}
        _record(self.model_id, purpose, resp, time.perf_counter() - t0)
        return resp
