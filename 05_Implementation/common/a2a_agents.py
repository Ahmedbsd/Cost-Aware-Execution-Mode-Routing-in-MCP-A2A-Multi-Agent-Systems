"""A2A specialists (servers) and the orchestrator-side delegation client. Used by C2 and C3.

- 4 specialists, one per MCP server [experimental_design §2.3]. Each is an A2A v1.0 JSON-RPC server
  (a2a-sdk 1.3.1) with an Agent Card (one skill), and runs the SAME ReActAgent as C1, restricted
  to its own MCP server [DD2, D016-c].
- Metrics across the A2A boundary: a specialist records its own LLM/MCP events in a local RunTrace
  and returns them in a data Part of its reply; the orchestrator merges them (origin=<agent>).
  So the run totals include every token and every MCP call made by specialists.
"""
from __future__ import annotations

import contextlib
import socket
import threading
import time
from typing import Callable

import httpx
import uvicorn
from a2a.client import A2ACardResolver, ClientConfig, create_client
from a2a.helpers.proto_helpers import (get_data_parts, get_message_text, new_data_part, new_message,
                                       new_text_message, new_text_part)
from a2a.server.agent_execution import AgentExecutor, RequestContext
from a2a.server.events import EventQueue
from a2a.server.request_handlers import DefaultRequestHandler
from a2a.server.routes import create_agent_card_routes, create_jsonrpc_routes
from a2a.server.tasks import InMemoryTaskStore
from a2a.types import (AgentCapabilities, AgentCard, AgentInterface, AgentSkill, Role, SendMessageRequest)
from starlette.applications import Starlette

from common import trace
from common.agent import ReActAgent
from common.config import ExperimentSettings
from common.llm import DailyQuotaExhausted, LLMClient
from common.prompts import AGENT_SYSTEM
from common.toolbox import ToolBox

# name -> (MCP server, port, skill description). Neutral wording, fixed order (DD3).
SPECIALISTS: dict[str, dict] = {
    "SalesAgent": {"server": "sales", "port": 8201,
                   "skill": "Sales figures: product list, units sold and revenue (USD) per product, month and region; top products."},
    "InventoryAgent": {"server": "inventory", "port": 8202,
                       "skill": "Warehouse stock per product, reorder levels, low-stock lists and suppliers."},
    "FinanceAgent": {"server": "finance", "port": 8203,
                     "skill": "Unit costs (USD), currency conversion (USD, EUR, GBP), gross margin computation and department budgets (EUR)."},
    "PolicyAgent": {"server": "knowledge", "port": 8204,
                    "skill": "Company policies and business definitions: reorder, gross margin, supplier payments, price review, regional bonus, restock budget."},
}


def specialist_url(name: str) -> str:
    return f"http://127.0.0.1:{SPECIALISTS[name]['port']}/"


def specialist_system(name: str) -> str:
    return (AGENT_SYSTEM + f"\n\nYou are the {name} of NorthStar Retail and can only use your own tools. "
            "Handle the parts of the request that fall within your domain. Report the exact facts and numbers "
            "you obtained. If the request asks for a final JSON object and you can produce it fully, end with it; "
            "otherwise state clearly which parts are outside your domain.")


def build_card(name: str) -> AgentCard:
    spec = SPECIALISTS[name]
    return AgentCard(
        name=name, description=f"NorthStar Retail {name}", version="1.0",
        supported_interfaces=[AgentInterface(url=specialist_url(name), protocol_binding="JSONRPC", protocol_version="1.0")],
        capabilities=AgentCapabilities(streaming=False), default_input_modes=["text/plain"],
        default_output_modes=["text/plain", "application/json"],
        skills=[AgentSkill(id=spec["server"], name=name, description=spec["skill"], tags=[spec["server"]])])


class SpecialistExecutor(AgentExecutor):
    """Runs the shared ReActAgent over the specialist's own MCP server; replies with one Message
    (text answer + data part with the specialist's trace)."""

    def __init__(self, name: str, llm_factory: Callable[[], LLMClient], settings: ExperimentSettings):
        self.name, self.llm_factory, self.settings = name, llm_factory, settings
        self._llm: LLMClient | None = None            # created lazily inside the server's own event loop

    async def execute(self, context: RequestContext, event_queue: EventQueue) -> None:
        if self._llm is None:
            self._llm = self.llm_factory()
        text = context.get_user_input()
        error, answer, stopped = None, "", "error"
        with trace.RunTrace() as tr:
            try:
                async with ToolBox([SPECIALISTS[self.name]["server"]]) as tb:
                    agent = ReActAgent(self._llm, tb, specialist_system(self.name),
                                       max_steps=self.settings.max_agent_steps, purpose=f"specialist:{self.name}")
                    result = await agent.run(text)
                    answer, stopped = result.final_text, result.stopped_reason
            except Exception as e:      # always reply: the orchestrator must never hang on a specialist failure
                error = {"type": type(e).__name__, "message": str(e)[:500]}
        await event_queue.enqueue_event(new_message(
            [new_text_part(answer or f"SPECIALIST ERROR: {error}"),
             new_data_part({"events": tr.events, "stopped_reason": stopped, "error": error})],
            context_id=context.context_id))

    async def cancel(self, context: RequestContext, event_queue: EventQueue) -> None:  # not used (no long tasks)
        return None


def _port_open(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) == 0


@contextlib.contextmanager
def running_a2a_specialists(llm_factory: Callable[[], LLMClient], settings: ExperimentSettings,
                            names: list[str] | None = None, timeout_s: float = 15.0):
    names = names or list(SPECIALISTS)
    servers = []
    for n in names:
        port = SPECIALISTS[n]["port"]
        if _port_open(port):
            raise RuntimeError(f"Port {port} for {n} is already in use.")
        card = build_card(n)
        handler = DefaultRequestHandler(agent_executor=SpecialistExecutor(n, llm_factory, settings),
                                        task_store=InMemoryTaskStore(), agent_card=card)
        app = Starlette(routes=create_agent_card_routes(card) + create_jsonrpc_routes(handler, rpc_url="/"))
        srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
        threading.Thread(target=srv.run, daemon=True, name=f"a2a-{n}").start()
        servers.append(srv)
    deadline = time.time() + timeout_s
    while not all(_port_open(SPECIALISTS[n]["port"]) for n in names):
        if time.time() > deadline:
            raise RuntimeError("A2A specialists did not start in time")
        time.sleep(0.1)
    try:
        yield
    finally:
        for s in servers:
            s.should_exit = True
        time.sleep(0.5)


class A2ADelegator:
    """Orchestrator-side A2A client. Counts: Agent Card fetch = a2a_other; SendMessage = a2a_call (D015)."""

    def __init__(self, timeout_s: float = ExperimentSettings().raw_timeout_s):
        # Transport timeout = raw wall-clock guard (includes rate-limit waits of the specialist);
        # the 180 s limit on NET time is enforced by the runner for every configuration (D032).
        self.timeout_s = timeout_s
        self._cards: dict[str, AgentCard] = {}

    async def card(self, name: str) -> AgentCard:
        if name not in self._cards:                    # discovery once per run per agent
            t0 = time.perf_counter()
            async with httpx.AsyncClient(timeout=10) as hc:
                self._cards[name] = await A2ACardResolver(hc, specialist_url(name)).get_agent_card()
            trace.record("a2a_other", agent=name, method="GetAgentCard", duration_s=round(time.perf_counter() - t0, 4))
        return self._cards[name]

    async def send(self, name: str, text: str) -> str:
        card = await self.card(name)
        client = await create_client(card, ClientConfig(streaming=False,
                                                        httpx_client=httpx.AsyncClient(timeout=self.timeout_s)))
        t0 = time.perf_counter()
        answer, remote_events, remote_error = "", [], None
        try:
            async for r in client.send_message(SendMessageRequest(message=new_text_message(text, role=Role.ROLE_USER))):
                if r.HasField("message"):
                    answer = get_message_text(r.message)
                    for d in get_data_parts(r.message.parts):
                        if isinstance(d, dict) and "events" in d:
                            remote_events, remote_error = d["events"], d.get("error")
        finally:
            await client.close()
        trace.record("a2a_call", agent=name, method="SendMessage", duration_s=round(time.perf_counter() - t0, 4))
        tr = trace.current()
        if tr is not None:
            tr.merge_remote([_ints(e) for e in remote_events], origin=name)
        if remote_error:
            trace.record("specialist_error", agent=name, **remote_error)
            if remote_error.get("type") == "DailyQuotaExhausted":
                raise DailyQuotaExhausted(f"{name}: {remote_error.get('message')}")
        return answer


def _ints(e: dict) -> dict:
    """protobuf Struct turns ints into floats; restore integer counters."""
    out = dict(e)
    for k in ("input_tokens", "output_tokens", "thinking_tokens", "n_tool_calls", "n_tools", "steps"):
        if isinstance(out.get(k), float):
            out[k] = int(out[k])
    return out
