"""Start the 4 MCP servers over Streamable HTTP on localhost (one uvicorn server per MCP server).

Usage as a context manager (runner, tests):
    with running_mcp_servers():
        ...
Standalone:  python -m common.tools.launch
"""
from __future__ import annotations

import contextlib
import socket
import threading
import time

import uvicorn

from common.config import MCP_SERVERS
from common.tools.servers import BUILDERS


def _port_open(port: int) -> bool:
    with socket.socket() as s:
        s.settimeout(0.2)
        return s.connect_ex(("127.0.0.1", port)) == 0


@contextlib.contextmanager
def running_mcp_servers(names: list[str] | None = None, timeout_s: float = 15.0):
    names = names or list(MCP_SERVERS)
    servers: list[uvicorn.Server] = []
    for n in names:
        port = MCP_SERVERS[n]
        if _port_open(port):
            raise RuntimeError(f"Port {port} for MCP server '{n}' is already in use.")
        app = BUILDERS[n]().streamable_http_app()
        srv = uvicorn.Server(uvicorn.Config(app, host="127.0.0.1", port=port, log_level="warning"))
        threading.Thread(target=srv.run, daemon=True, name=f"mcp-{n}").start()
        servers.append(srv)
    deadline = time.time() + timeout_s
    while not all(_port_open(MCP_SERVERS[n]) for n in names):
        if time.time() > deadline:
            raise RuntimeError("MCP servers did not start in time")
        time.sleep(0.1)
    try:
        yield
    finally:
        for s in servers:
            s.should_exit = True
        time.sleep(0.5)


if __name__ == "__main__":
    with running_mcp_servers():
        print("MCP servers running:", {n: f"http://127.0.0.1:{p}/mcp" for n, p in MCP_SERVERS.items()})
        try:
            while True:
                time.sleep(1)
        except KeyboardInterrupt:
            pass
