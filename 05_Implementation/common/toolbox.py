"""MCP ToolBox: connects to a set of MCP servers over Streamable HTTP (protocol 2026-07-28),
discovers their tools (tools/list, counted as discovery) and executes tools/call (counted as MCP calls).
Shared by C1 and by every A2A specialist (same code path, D016-c).
"""
from __future__ import annotations

import json
import time
from contextlib import AsyncExitStack
from typing import Any

from mcp import Client

from common import trace
from common.config import MCP_PROTOCOL_VERSION, mcp_url
from common.llm import ToolSpec


class ToolBox:
    def __init__(self, server_names: list[str], call_timeout_s: float = 30.0):
        self.server_names = list(server_names)
        self.call_timeout_s = call_timeout_s
        self._clients: dict[str, Client] = {}
        self._owner: dict[str, str] = {}          # tool name -> server name
        self.specs: list[ToolSpec] = []
        self._stack: AsyncExitStack | None = None

    async def __aenter__(self) -> "ToolBox":
        self._stack = AsyncExitStack()
        for name in self.server_names:                        # fixed order -> deterministic tool list
            client = await self._stack.enter_async_context(Client(mcp_url(name), mode=MCP_PROTOCOL_VERSION))
            self._clients[name] = client
            t0 = time.perf_counter()
            listed = await client.list_tools()
            trace.record("mcp_discovery", server=name, method="tools/list",
                         duration_s=round(time.perf_counter() - t0, 4), n_tools=len(listed.tools))
            for tool in listed.tools:
                if tool.name in self._owner:
                    raise RuntimeError(f"Duplicate tool name '{tool.name}' across servers")
                self._owner[tool.name] = name
                self.specs.append(ToolSpec(name=tool.name, description=tool.description or "",
                                           parameters=_clean_schema(tool.input_schema)))
        return self

    async def __aexit__(self, *exc) -> None:
        if self._stack:
            await self._stack.aclose()

    async def call(self, name: str, args: dict[str, Any]) -> tuple[str, bool]:
        """Execute tools/call. Returns (content for the LLM, is_error)."""
        server = self._owner.get(name)
        if server is None:
            trace.record("tool_not_found", tool=name)
            return f"ERROR: unknown tool '{name}'. Available tools: {', '.join(self._owner)}", True
        t0 = time.perf_counter()
        res = await self._clients[server].call_tool(name, args, read_timeout_seconds=self.call_timeout_s)
        is_error = bool(getattr(res, "is_error", False))
        trace.record("mcp_call", server=server, tool=name, duration_s=round(time.perf_counter() - t0, 4),
                     is_error=is_error)
        sc = getattr(res, "structured_content", None)
        if sc is not None and not is_error:
            payload = sc.get("result", sc) if isinstance(sc, dict) and set(sc) == {"result"} else sc
            return json.dumps(payload, ensure_ascii=False), False
        text = " ".join(getattr(c, "text", "") for c in (res.content or []))
        return (f"ERROR: {text}" if is_error else text), is_error


def _clean_schema(schema: dict[str, Any] | None) -> dict[str, Any]:
    """Keep the JSON Schema as published by the server; only guarantee an object root."""
    schema = dict(schema or {})
    schema.setdefault("type", "object")
    schema.setdefault("properties", {})
    return schema
