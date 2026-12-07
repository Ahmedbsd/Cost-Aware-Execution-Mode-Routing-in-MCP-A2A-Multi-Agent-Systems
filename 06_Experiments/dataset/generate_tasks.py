"""Generate the benchmark tasks (deterministic, seed 42) with code-computed ground truth.

Tiers (experimental_design.md §2.5):
  simple  : 1 capability, 1-2 tool calls
  medium  : 2 capabilities with a dependency
  complex : 3-4 capabilities, >=2 entities, parallel branches + a policy rule
Some medium/complex tasks use deliberately short wording ("hidden_complexity": true) for H2.

Output: tasks/test.jsonl (45 tasks) and tasks/calibration.jsonl (15 tasks), disjoint instances.
Usage:  python generate_tasks.py
"""
from __future__ import annotations

import itertools
import json
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "05_Implementation"))
from common import domain as d  # noqa: E402

SEED = 42
OUT_DIR = Path(__file__).parent / "tasks"
FX = d.data()["fx_rates"]["USD_EUR"]
PRODUCTS = [p["id"] for p in d.data()["products"]]
MONTHS = d.data()["meta"]["months"]
REGIONS = d.data()["meta"]["regions"]


# ------------------------------------------------------------------ ground-truth helpers (policy rules)
def gt_margin_pct(pid: str, month: str) -> float:          # POL-02
    s = d.get_sales(pid, month)
    cost = s["units"] * d.get_unit_cost(pid)["unit_cost_usd"]
    return round((s["revenue_usd"] - cost) / s["revenue_usd"] * 100, 2)


def gt_reorder(pid: str) -> tuple[bool, int]:               # POL-01
    total = d.get_stock(pid)["total_units"]
    level = d.get_reorder_level(pid)["reorder_level"]
    return (total < level, (2 * level - total) if total < level else 0)


def gt_po_cost_eur(pid: str) -> float:                       # POL-03
    need, qty = gt_reorder(pid)
    return round(qty * d.get_unit_cost(pid)["unit_cost_usd"] * FX, 2) if need else 0.0


# ------------------------------------------------------------------ templates
NEED = [p for p in PRODUCTS if gt_reorder(p)[0]]          # products below reorder level (POL-01)
NO_NEED = [p for p in PRODUCTS if not gt_reorder(p)[0]]


def simple_tasks(rng: random.Random):
    kinds = itertools.cycle(["revenue", "stock", "cost", "top", "supplier"])   # balanced rotation
    while True:
        p, m = rng.choice(PRODUCTS), rng.choice(MONTHS)
        kind = next(kinds)
        if kind == "revenue":
            yield ("S-revenue", f"What was the total revenue in USD of product {p} in {m}?",
                   {"revenue_usd": d.get_sales(p, m)["revenue_usd"]}, ["sales"])
        elif kind == "stock":
            yield ("S-stock", f"How many units of product {p} are in stock in total across all warehouses?",
                   {"total_units": d.get_stock(p)["total_units"]}, ["inventory"])
        elif kind == "cost":
            yield ("S-cost", f"What is the unit cost in USD of product {p}?",
                   {"unit_cost_usd": d.get_unit_cost(p)["unit_cost_usd"]}, ["finance"])
        elif kind == "top":
            yield ("S-top", f"Which product had the highest revenue in {m}? Give its product id.",
                   {"product_id": d.top_products(m, 1)[0]["product_id"]}, ["sales"])
        else:
            yield ("S-supplier", f"What is the name of the supplier of product {p}?",
                   {"supplier_name": d.get_supplier(p)["supplier_name"]}, ["inventory"])


def medium_tasks(rng: random.Random):
    kinds = itertools.cycle(["margin", "reorder", "revenue_eur", "reorder_hidden", "bonus"])
    flip = itertools.cycle([True, False])                   # alternate positive / negative reorder labels
    while True:
        p, m, r = rng.choice(PRODUCTS), rng.choice(MONTHS), rng.choice(REGIONS)
        kind = next(kinds)
        if kind in ("reorder", "reorder_hidden"):
            p = rng.choice(NEED if next(flip) else NO_NEED)
        if kind == "margin":
            yield ("M-margin", f"What was the gross margin percentage of product {p} in {m}, according to the "
                   f"company's gross margin definition?", {"margin_pct": gt_margin_pct(p, m)}, ["sales", "finance", "knowledge"], False)
        elif kind in ("reorder", "reorder_hidden"):
            need, qty = gt_reorder(p)
            q = (f"Should we restock {p}? If yes, how many units?" if kind == "reorder_hidden" else
                 f"According to the company reorder policy, does product {p} need to be reordered, and if so what "
                 f"reorder quantity applies (0 if no reorder)?")
            yield ("M-reorder", q, {"reorder_needed": need, "reorder_quantity": qty}, ["inventory", "knowledge"],
                   kind == "reorder_hidden")
        elif kind == "revenue_eur":
            yield ("M-revenue-eur", f"What was the revenue of product {p} in {m}, converted to EUR with the official rate?",
                   {"revenue_eur": round(d.get_sales(p, m)["revenue_usd"] * FX, 2)}, ["sales", "finance"], False)
        else:
            rev = next(x for x in d.sales_by_region(m) if x["region"] == r)["revenue_usd"]
            yield ("M-bonus", f"Does the {r} region qualify for the monthly sales bonus in {m} under company policy? "
                   f"Also give its revenue in USD.", {"qualifies": rev > 120000, "revenue_usd": rev},
                   ["sales", "knowledge"], False)


def complex_tasks(rng: random.Random):
    kinds = itertools.cycle(["reorder_cost", "margin_review", "budget", "top_check", "budget_hidden"])
    flip_budget = itertools.cycle([True, False])            # alternate approved / rejected
    flip_margin = itertools.cycle([True, False])            # alternate flagged / not flagged
    while True:
        a, b, c = rng.sample(PRODUCTS, 3)
        m = rng.choice(MONTHS)
        kind = next(kinds)
        if kind == "reorder_cost":                          # at least one product needs reorder
            a = rng.choice(NEED); b = rng.choice([x for x in PRODUCTS if x != a])
        elif kind == "margin_review" and next(flip_margin):  # include one low-margin product
            lows = [x for x in PRODUCTS if gt_margin_pct(x, m) < 25]
            if lows:
                a = rng.choice(lows); b = rng.choice([x for x in PRODUCTS if x != a])
        elif kind in ("budget", "budget_hidden"):
            want_approved = next(flip_budget)
            remaining = d.get_department_budget("Operations")["remaining_eur"]
            for _ in range(200):
                a, b, c = rng.sample(NEED, 2) + [rng.choice(PRODUCTS)]
                if len({a, b, c}) == 3 and ((sum(gt_po_cost_eur(x) for x in (a, b, c)) <= remaining) == want_approved):
                    break
        if kind == "reorder_cost":
            ids = [x for x in (a, b) if gt_reorder(x)[0]]
            yield ("C-reorder-cost", f"For products {a} and {b}: which of them must be reordered under the reorder "
                   f"policy, and what is the total cost in EUR of the purchase orders for those products, following "
                   f"the supplier payment policy?", {"products_to_reorder": sorted(ids),
                   "total_cost_eur": round(sum(gt_po_cost_eur(x) for x in (a, b)), 2)},
                   ["inventory", "finance", "knowledge"], False)
        elif kind == "margin_review":
            margins = {x: gt_margin_pct(x, m) for x in (a, b)}
            yield ("C-margin-review", f"Compare the gross margin percentages of products {a} and {b} in {m}. Which of "
                   f"them are flagged for price review under company policy?",
                   {"margins": margins, "flagged_for_review": sorted(x for x, v in margins.items() if v < 25)},
                   ["sales", "finance", "knowledge"], False)
        elif kind in ("budget", "budget_hidden"):
            total = round(sum(gt_po_cost_eur(x) for x in (a, b, c)), 2)
            remaining = d.get_department_budget("Operations")["remaining_eur"]
            q = (f"Can we afford to restock {a}, {b} and {c}?" if kind == "budget_hidden" else
                 f"Following the reorder, supplier payment and restock budget policies, compute the total EUR cost of "
                 f"the purchase orders needed for products {a}, {b} and {c}, and say whether they would be approved "
                 f"against the Operations budget remaining.")
            yield ("C-budget", q, {"total_cost_eur": total, "approved": total <= remaining},
                   ["inventory", "finance", "knowledge"], kind == "budget_hidden")
        else:
            top = d.top_products(m, 1)[0]["product_id"]
            need, _ = gt_reorder(top)
            yield ("C-top-check", f"For the product with the highest revenue in {m}: what was its gross margin "
                   f"percentage that month, and does it need to be reordered under the reorder policy?",
                   {"product_id": top, "margin_pct": gt_margin_pct(top, m), "reorder_needed": need},
                   ["sales", "finance", "inventory", "knowledge"], False)


def build(n_test: int = 15, n_calib: int = 5):
    rng = random.Random(SEED)
    out = {"test": [], "calibration": []}
    seen = set()
    for tier, gen in (("simple", simple_tasks(rng)), ("medium", medium_tasks(rng)), ("complex", complex_tasks(rng))):
        tasks = []
        while len(tasks) < n_test + n_calib:
            item = next(gen)
            template, question, expected, caps = item[0], item[1], item[2], item[3]
            hidden = item[4] if len(item) > 4 else False
            if question in seen:
                continue
            seen.add(question)
            tasks.append({"template": template, "question": question, "expected": expected,
                          "answer_keys": list(expected), "capabilities": caps, "hidden_complexity": hidden})
        rng.shuffle(tasks)
        for split, part in (("test", tasks[:n_test]), ("calibration", tasks[n_test:])):
            for i, t in enumerate(part, start=1):
                out[split].append({"task_id": f"{split[:3].upper()}-{tier[0].upper()}{i:02d}", "tier": tier, **t})
    return out


if __name__ == "__main__":
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    sets = build()
    for split, rows in sets.items():
        path = OUT_DIR / f"{split}.jsonl"
        path.write_text("\n".join(json.dumps(r) for r in rows) + "\n", encoding="utf-8")
        hidden = sum(r["hidden_complexity"] for r in rows)
        print(f"Wrote {path.name}: {len(rows)} tasks, hidden_complexity={hidden}")
