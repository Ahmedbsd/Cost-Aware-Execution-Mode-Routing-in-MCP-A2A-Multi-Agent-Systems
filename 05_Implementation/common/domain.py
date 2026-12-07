"""Pure domain functions over the synthetic NorthStar dataset.

These functions are exposed as MCP tools (common/tools/servers.py). They contain NO policy
logic; policies exist only as text in the knowledge server. The ground truth
(06_Experiments/dataset/generate_tasks.py) applies the policy rules on top of these functions.
"""
from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path

from common.config import DATA_FILE


@lru_cache(maxsize=1)
def data() -> dict:
    return json.loads(Path(DATA_FILE).read_text(encoding="utf-8"))


def _product(product_id: str) -> dict:
    for p in data()["products"]:
        if p["id"] == product_id.strip().upper():
            return p
    raise ValueError(f"Unknown product_id '{product_id}'. Use list_products to see valid ids.")


def _check_month(month: str) -> str:
    if month not in data()["meta"]["months"]:
        raise ValueError(f"Unknown month '{month}'. Valid months: {', '.join(data()['meta']['months'])}.")
    return month


# ---------------------------------------------------------------- sales
def list_products(category: str | None = None) -> list[dict]:
    rows = data()["products"]
    if category:
        rows = [p for p in rows if p["category"].lower() == category.lower()]
    return [{"product_id": p["id"], "name": p["name"], "category": p["category"],
             "unit_price_usd": p["unit_price_usd"]} for p in rows]


def get_sales(product_id: str, month: str, region: str | None = None) -> dict:
    p = _product(product_id)
    _check_month(month)
    rows = [s for s in data()["sales"] if s["product_id"] == p["id"] and s["month"] == month]
    if region:
        rows = [s for s in rows if s["region"].lower() == region.lower()]
        if not rows:
            raise ValueError(f"Unknown region '{region}'.")
    return {"product_id": p["id"], "month": month, "region": region or "ALL",
            "units": sum(s["units"] for s in rows),
            "revenue_usd": round(sum(s["revenue_usd"] for s in rows), 2)}


def top_products(month: str, n: int = 3) -> list[dict]:
    _check_month(month)
    totals: dict[str, float] = {}
    for s in data()["sales"]:
        if s["month"] == month:
            totals[s["product_id"]] = totals.get(s["product_id"], 0.0) + s["revenue_usd"]
    ranked = sorted(totals.items(), key=lambda kv: (-kv[1], kv[0]))[: max(1, min(int(n), 20))]
    return [{"rank": i + 1, "product_id": pid, "revenue_usd": round(v, 2)} for i, (pid, v) in enumerate(ranked)]


def sales_by_region(month: str) -> list[dict]:
    _check_month(month)
    out = []
    for r in data()["meta"]["regions"]:
        rows = [s for s in data()["sales"] if s["month"] == month and s["region"] == r]
        out.append({"region": r, "units": sum(s["units"] for s in rows),
                    "revenue_usd": round(sum(s["revenue_usd"] for s in rows), 2)})
    return out


# ---------------------------------------------------------------- inventory
def get_stock(product_id: str, warehouse: str | None = None) -> dict:
    p = _product(product_id)
    rows = [s for s in data()["stock"] if s["product_id"] == p["id"]]
    if warehouse:
        rows = [s for s in rows if s["warehouse"].upper() == warehouse.upper()]
        if not rows:
            raise ValueError(f"Unknown warehouse '{warehouse}'. Valid: {', '.join(data()['meta']['warehouses'])}.")
    return {"product_id": p["id"], "warehouse": warehouse or "ALL",
            "by_warehouse": {s["warehouse"]: s["units"] for s in rows},
            "total_units": sum(s["units"] for s in rows)}


def get_reorder_level(product_id: str) -> dict:
    p = _product(product_id)
    return {"product_id": p["id"], "reorder_level": p["reorder_level"]}


def list_low_stock(threshold: int) -> list[dict]:
    out = []
    for p in data()["products"]:
        total = sum(s["units"] for s in data()["stock"] if s["product_id"] == p["id"])
        if total < int(threshold):
            out.append({"product_id": p["id"], "total_units": total})
    return out


def get_supplier(product_id: str) -> dict:
    p = _product(product_id)
    s = next(x for x in data()["suppliers"] if x["id"] == p["supplier_id"])
    return {"product_id": p["id"], "supplier_id": s["id"], "supplier_name": s["name"],
            "country": s["country"], "lead_time_days": s["lead_time_days"]}


# ---------------------------------------------------------------- finance
def get_unit_cost(product_id: str) -> dict:
    p = _product(product_id)
    return {"product_id": p["id"], "unit_cost_usd": p["unit_cost_usd"]}


def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    key = f"{from_currency.upper()}_{to_currency.upper()}"
    if from_currency.upper() == to_currency.upper():
        return {"amount": round(float(amount), 2), "currency": to_currency.upper(), "rate": 1.0}
    rate = data()["fx_rates"].get(key)
    if rate is None:
        raise ValueError(f"No rate for {key}. Available: {', '.join(data()['fx_rates'])}.")
    return {"amount": round(float(amount) * rate, 2), "currency": to_currency.upper(), "rate": rate}


def compute_margin(revenue: float, total_cost: float) -> dict:
    revenue, total_cost = float(revenue), float(total_cost)
    if revenue <= 0:
        raise ValueError("revenue must be positive")
    return {"gross_profit": round(revenue - total_cost, 2),
            "margin_pct": round((revenue - total_cost) / revenue * 100, 2)}


def get_department_budget(department: str) -> dict:
    b = data()["budgets"].get(department.strip().title())
    if b is None:
        raise ValueError(f"Unknown department '{department}'. Valid: {', '.join(data()['budgets'])}.")
    return {"department": department.strip().title(), "annual_eur": b["annual_eur"],
            "spent_eur": b["spent_eur"], "remaining_eur": round(b["annual_eur"] - b["spent_eur"], 2)}


# ---------------------------------------------------------------- knowledge
def list_policies() -> list[dict]:
    return [{"policy_id": p["id"], "title": p["title"]} for p in data()["policies"]]


def get_policy(policy_id: str) -> dict:
    for p in data()["policies"]:
        if p["id"] == policy_id.strip().upper():
            return {"policy_id": p["id"], "title": p["title"], "text": p["text"]}
    raise ValueError(f"Unknown policy_id '{policy_id}'. Use list_policies.")


def search_policies(query: str) -> list[dict]:
    """Simple deterministic keyword search (token overlap), top 3."""
    q = {w for w in query.lower().replace("-", " ").split() if len(w) > 2}
    scored = []
    for p in data()["policies"]:
        words = set((p["title"] + " " + p["text"]).lower().replace("-", " ").split())
        score = len(q & words)
        if score:
            scored.append((score, p["id"], p))
    scored.sort(key=lambda x: (-x[0], x[1]))
    return [{"policy_id": p["id"], "title": p["title"], "text": p["text"]} for _, _, p in scored[:3]]


def get_glossary_term(term: str) -> dict:
    t = term.strip().lower()
    if t not in data()["glossary"]:
        raise ValueError(f"Unknown term '{term}'. Known terms: {', '.join(data()['glossary'])}.")
    return {"term": t, "definition": data()["glossary"][t]}
