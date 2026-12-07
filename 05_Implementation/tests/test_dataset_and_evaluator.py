"""Milestone 1 tests: dataset integrity, ground truth consistency and the success evaluator."""
import importlib.util
import json

from common import domain as d
from common.config import EXP_DIR, TASKS_DIR
from common.evaluator import evaluate, extract_json, match


def _load(split):
    return [json.loads(l) for l in (TASKS_DIR / f"{split}.jsonl").read_text(encoding="utf-8").splitlines() if l]


def test_dataset_shape():
    data = d.data()
    assert len(data["products"]) == 20 and len(data["sales"]) == 20 * 6 * 3 and len(data["policies"]) == 6


def test_task_sets_sizes_and_disjoint():
    test, cal = _load("test"), _load("calibration")
    assert len(test) == 45 and len(cal) == 15
    for tier in ("simple", "medium", "complex"):
        assert sum(t["tier"] == tier for t in test) == 15
    assert not ({t["question"] for t in test} & {t["question"] for t in cal}), "calibration must be disjoint"


def test_ground_truth_is_reproducible():
    """Regenerating the tasks from the frozen data gives exactly the stored expected answers."""
    spec = importlib.util.spec_from_file_location("gen", EXP_DIR / "dataset" / "generate_tasks.py")
    gen = importlib.util.module_from_spec(spec); spec.loader.exec_module(gen)
    rebuilt = gen.build()
    assert [t["expected"] for t in rebuilt["test"]] == [t["expected"] for t in _load("test")]


def test_ground_truth_spot_checks():
    s = d.get_sales("P07", "2026-03")
    assert s["revenue_usd"] == round(sum(r["revenue_usd"] for r in d.data()["sales"]
                                         if r["product_id"] == "P07" and r["month"] == "2026-03"), 2)
    assert d.convert_currency(100, "USD", "EUR")["amount"] == 92.0
    assert d.compute_margin(200, 150)["margin_pct"] == 25.0


def test_extract_last_json():
    txt = 'Thinking {"a": 1}\nFinal:\n```json\n{"revenue_usd": 12.5}\n```'
    assert extract_json(txt) == {"revenue_usd": 12.5}
    assert extract_json("no json here") is None


def test_match_rules():
    assert match(100.0, 100.9) and not match(100.0, 102.0)          # ±1 % tolerance
    assert match(0.0, 0.005) and not match(0.0, 0.5)                  # near-zero absolute tolerance
    assert match(True, "yes") and not match(True, False)
    assert match(["P01", "P03"], ["p03", "P01"]) and not match(["P01"], ["P01", "P02"])
    assert match({"P01": 20.0, "P02": 30.0}, {"p01": 20.1, "P02": 30.0})
    assert match("Apex Components", "apex components")


def test_evaluate():
    ok = evaluate({"margin_pct": 31.25, "reorder_needed": False}, 'blah\n{"margin_pct": 31.3, "reorder_needed": false}')
    assert ok["success"]
    bad = evaluate({"margin_pct": 31.25}, '{"margin": 31.25}')
    assert not bad["success"] and bad["reason"] == "mismatch"
    assert evaluate({"x": 1}, "")["reason"] == "no_json"
