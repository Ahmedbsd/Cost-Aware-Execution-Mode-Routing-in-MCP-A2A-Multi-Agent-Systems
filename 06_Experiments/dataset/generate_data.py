"""Generate the synthetic NorthStar Retail dataset (deterministic, seed 42).

SYNTHETIC DATA: invented for the benchmark and declared as such in experimental_design.md.
The output (northstar.json) is versioned and must not be regenerated with a different seed
once measured runs have begun.

Usage:  python generate_data.py
"""
import json
import random
from pathlib import Path

SEED = 42
OUT = Path(__file__).parent / "data" / "northstar.json"

MONTHS = ["2026-01", "2026-02", "2026-03", "2026-04", "2026-05", "2026-06"]
REGIONS = ["North", "South", "West"]
WAREHOUSES = ["WH-A", "WH-B"]
CATEGORIES = ["Electronics", "Home", "Outdoor", "Toys"]
SUPPLIERS = [
    {"id": "S1", "name": "Apex Components", "country": "DE", "lead_time_days": 14},
    {"id": "S2", "name": "Borealis Goods", "country": "FR", "lead_time_days": 21},
    {"id": "S3", "name": "Cobalt Trading", "country": "IT", "lead_time_days": 10},
    {"id": "S4", "name": "Delta Supply", "country": "ES", "lead_time_days": 18},
    {"id": "S5", "name": "Evergreen Wholesale", "country": "NL", "lead_time_days": 12},
]
NAMES = ["Aurora Lamp", "Breeze Fan", "Cascade Kettle", "Drift Kayak", "Ember Grill", "Falcon Drone",
         "Glacier Cooler", "Harbor Tent", "Iris Speaker", "Jade Planter", "Kite Set", "Lumen Desk Light",
         "Meadow Chair", "Nimbus Router", "Orbit Puzzle", "Pioneer Backpack", "Quartz Clock", "Ripple Blender",
         "Summit Boots", "Tango Robot"]

POLICIES = [
    {"id": "POL-01", "title": "Reorder policy",
     "text": ("A product must be reordered when its total stock across all warehouses is strictly below its "
              "reorder level. The reorder quantity is two times the reorder level minus the current total stock.")},
    {"id": "POL-02", "title": "Gross margin definition",
     "text": ("Gross margin percentage for a product and month = (revenue - units sold x unit cost) / revenue x 100. "
              "Revenue and unit cost are expressed in USD.")},
    {"id": "POL-03", "title": "Supplier payments",
     "text": ("All supplier purchase orders are paid in EUR. The cost of a purchase order is the reorder quantity "
              "multiplied by the unit cost in USD, converted to EUR with the official rate table.")},
    {"id": "POL-04", "title": "Margin review rule",
     "text": "A product is flagged for price review in a month when its gross margin percentage is below 25."},
    {"id": "POL-05", "title": "Regional bonus rule",
     "text": "A region qualifies for the monthly sales bonus when its total revenue in that month exceeds 120000 USD."},
    {"id": "POL-06", "title": "Restock budget rule",
     "text": ("Purchase orders are charged to the Operations department. A set of purchase orders is approved only "
              "if its total cost in EUR does not exceed the Operations budget remaining in EUR.")},
]
GLOSSARY = {
    "reorder level": "Minimum total stock below which a product must be reordered (see POL-01).",
    "gross margin": "Share of revenue left after subtracting the cost of the units sold (see POL-02).",
    "purchase order": "An order sent to a supplier to restock a product (see POL-03).",
    "price review": "A pricing check triggered by a low gross margin (see POL-04).",
}


def generate() -> dict:
    rng = random.Random(SEED)
    products = []
    for i, name in enumerate(NAMES, start=1):
        price = round(rng.uniform(15, 400), 2)
        cost = round(price * rng.uniform(0.45, 0.85), 2)
        products.append({
            "id": f"P{i:02d}", "name": name, "category": CATEGORIES[(i - 1) % len(CATEGORIES)],
            "unit_price_usd": price, "unit_cost_usd": cost,
            "supplier_id": SUPPLIERS[(i - 1) % len(SUPPLIERS)]["id"],
            "reorder_level": rng.choice([40, 60, 80, 100, 120]),
        })
    sales = []  # one record per product x month x region
    for p in products:
        for m in MONTHS:
            for r in REGIONS:
                units = rng.randint(5, 160)
                sales.append({"product_id": p["id"], "month": m, "region": r, "units": units,
                              "revenue_usd": round(units * p["unit_price_usd"], 2)})
    stock = []
    for p in products:
        for w in WAREHOUSES:
            stock.append({"product_id": p["id"], "warehouse": w, "units": rng.randint(0, 90)})
    fx = {"USD_EUR": 0.92, "EUR_USD": 1.087, "USD_GBP": 0.79, "GBP_USD": 1.266}
    budgets = {"Operations": {"annual_eur": 250000, "spent_eur": round(rng.uniform(150000, 240000), 2)},
               "Marketing": {"annual_eur": 120000, "spent_eur": round(rng.uniform(40000, 110000), 2)}}
    return {"meta": {"name": "NorthStar Retail (synthetic)", "seed": SEED, "months": MONTHS,
                     "regions": REGIONS, "warehouses": WAREHOUSES, "currency": "USD"},
            "products": products, "suppliers": SUPPLIERS, "sales": sales, "stock": stock,
            "fx_rates": fx, "budgets": budgets, "policies": POLICIES, "glossary": GLOSSARY}


if __name__ == "__main__":
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(generate(), indent=1), encoding="utf-8")
    print(f"Wrote {OUT}")
