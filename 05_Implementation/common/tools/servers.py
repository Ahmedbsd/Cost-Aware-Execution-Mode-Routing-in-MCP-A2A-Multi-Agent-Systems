"""The 4 shared MCP tool servers (16 tools). Identical for every configuration [DD2, DD3].

Tool descriptions are neutral (no persuasive wording, A017 §5.1.3) and registered in a fixed
order (A019: deterministic tools/list order SHOULD).
"""
from __future__ import annotations

import functools

from mcp.server.mcpserver import MCPServer
from mcp.server.mcpserver.exceptions import ToolError

from common import domain as d


def _tool(server: MCPServer):
    """Register a tool; domain ValueErrors become ToolError so the actionable message reaches the
    model as a tool execution error (isError=true), as recommended by the MCP spec (A019 tools)."""
    def deco(fn):
        @functools.wraps(fn)
        def wrapped(*args, **kwargs):
            try:
                return fn(*args, **kwargs)
            except ValueError as e:
                raise ToolError(str(e)) from e
        return server.tool()(wrapped)
    return deco


def build_sales() -> MCPServer:
    s = MCPServer(name="sales", instructions="Sales figures of NorthStar Retail (USD).")

    @_tool(s)
    def list_products(category: str | None = None) -> list[dict]:
        """List products (id, name, category, unit price in USD). Optional filter by category."""
        return d.list_products(category)

    @_tool(s)
    def get_sales(product_id: str, month: str, region: str | None = None) -> dict:
        """Units sold and revenue (USD) of one product in one month (format YYYY-MM). Optional region: North, South or West; otherwise all regions."""
        return d.get_sales(product_id, month, region)

    @_tool(s)
    def top_products(month: str, n: int = 3) -> list[dict]:
        """The n products with the highest revenue (USD) in a month (format YYYY-MM)."""
        return d.top_products(month, n)

    @_tool(s)
    def sales_by_region(month: str) -> list[dict]:
        """Total units and revenue (USD) per region in a month (format YYYY-MM)."""
        return d.sales_by_region(month)

    return s


def build_inventory() -> MCPServer:
    s = MCPServer(name="inventory", instructions="Warehouse stock and suppliers of NorthStar Retail.")

    @_tool(s)
    def get_stock(product_id: str, warehouse: str | None = None) -> dict:
        """Current stock units of a product per warehouse (WH-A, WH-B) and in total."""
        return d.get_stock(product_id, warehouse)

    @_tool(s)
    def get_reorder_level(product_id: str) -> dict:
        """The reorder level (minimum total stock) of a product."""
        return d.get_reorder_level(product_id)

    @_tool(s)
    def list_low_stock(threshold: int) -> list[dict]:
        """Products whose total stock is below the given threshold."""
        return d.list_low_stock(threshold)

    @_tool(s)
    def get_supplier(product_id: str) -> dict:
        """Supplier of a product (name, country, lead time in days)."""
        return d.get_supplier(product_id)

    return s


def build_finance() -> MCPServer:
    s = MCPServer(name="finance", instructions="Costs, currency conversion and budgets of NorthStar Retail.")

    @_tool(s)
    def get_unit_cost(product_id: str) -> dict:
        """Unit cost of a product in USD."""
        return d.get_unit_cost(product_id)

    @_tool(s)
    def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
        """Convert an amount between USD, EUR and GBP using the official rate table."""
        return d.convert_currency(amount, from_currency, to_currency)

    @_tool(s)
    def compute_margin(revenue: float, total_cost: float) -> dict:
        """Gross profit and gross margin percentage from a revenue and a total cost (same currency)."""
        return d.compute_margin(revenue, total_cost)

    @_tool(s)
    def get_department_budget(department: str) -> dict:
        """Annual, spent and remaining budget in EUR of a department (Operations or Marketing)."""
        return d.get_department_budget(department)

    return s


def build_knowledge() -> MCPServer:
    s = MCPServer(name="knowledge", instructions="Company policies and glossary of NorthStar Retail.")

    @_tool(s)
    def list_policies() -> list[dict]:
        """List all company policies (id and title)."""
        return d.list_policies()

    @_tool(s)
    def get_policy(policy_id: str) -> dict:
        """Full text of one company policy (e.g. POL-01)."""
        return d.get_policy(policy_id)

    @_tool(s)
    def search_policies(query: str) -> list[dict]:
        """Keyword search over company policies; returns up to 3 matching policies with their text."""
        return d.search_policies(query)

    @_tool(s)
    def get_glossary_term(term: str) -> dict:
        """Definition of a business term used in company policies."""
        return d.get_glossary_term(term)

    return s


BUILDERS = {"sales": build_sales, "inventory": build_inventory, "finance": build_finance, "knowledge": build_knowledge}
