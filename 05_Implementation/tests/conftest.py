import pytest

from common.tools.launch import running_mcp_servers


@pytest.fixture(scope="session")
def mcp_servers():
    """Start the 4 shared MCP servers once for the whole test session (real HTTP, protocol 2026-07-28)."""
    with running_mcp_servers():
        yield
