"""Programmatic task-success check against code-computed ground truth (experimental_design.md §3).

Rules: every expected key must be present; numbers within ±1 % relative tolerance (abs 0.01 for
values near 0); strings case-insensitive exact; booleans exact; lists compared as sets
(order-insensitive); dicts compared key by key with the same rules.
"""
from __future__ import annotations

import json
import re
from typing import Any

REL_TOL = 0.01


def extract_json(text: str) -> dict | None:
    """Return the LAST top-level JSON object found in the text (agents end with the JSON line)."""
    if not text:
        return None
    text = re.sub(r"```(?:json)?", "", text)
    candidates, depth, start = [], 0, None
    for i, ch in enumerate(text):
        if ch == "{":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "}" and depth:
            depth -= 1
            if depth == 0 and start is not None:
                candidates.append(text[start:i + 1])
    for c in reversed(candidates):
        try:
            obj = json.loads(c)
            if isinstance(obj, dict):
                return obj
        except json.JSONDecodeError:
            continue
    return None


def _num(v: Any) -> float | None:
    if isinstance(v, bool):
        return None
    if isinstance(v, (int, float)):
        return float(v)
    if isinstance(v, str):
        s = v.replace(",", "").replace("%", "").replace("$", "").replace("€", "").strip()
        try:
            return float(s)
        except ValueError:
            return None
    return None


def _bool(v: Any) -> bool | None:
    if isinstance(v, bool):
        return v
    if isinstance(v, str) and v.strip().lower() in ("true", "yes", "false", "no"):
        return v.strip().lower() in ("true", "yes")
    return None


def match(expected: Any, got: Any) -> bool:
    if isinstance(expected, bool):
        return _bool(got) is expected
    if isinstance(expected, (int, float)):
        g = _num(got)
        if g is None:
            return False
        tol = max(abs(expected) * REL_TOL, 0.01)
        return abs(g - expected) <= tol
    if isinstance(expected, str):
        return isinstance(got, str) and got.strip().lower() == expected.strip().lower()
    if isinstance(expected, list):
        if not isinstance(got, list):
            return False
        norm = lambda xs: sorted(str(x).strip().upper() for x in xs)
        return norm(expected) == norm(got)
    if isinstance(expected, dict):
        if not isinstance(got, dict):
            return False
        gl = {str(k).strip().upper(): v for k, v in got.items()}
        return all(str(k).upper() in gl and match(v, gl[str(k).upper()]) for k, v in expected.items())
    return expected == got


def evaluate(expected: dict, final_text: str) -> dict:
    answer = extract_json(final_text)
    if answer is None:
        return {"success": False, "parsed": None, "per_key": {}, "reason": "no_json"}
    lower = {str(k).strip().lower(): v for k, v in answer.items()}
    per_key = {k: (k.lower() in lower and match(v, lower[k.lower()])) for k, v in expected.items()}
    return {"success": all(per_key.values()), "parsed": answer, "per_key": per_key,
            "reason": "ok" if all(per_key.values()) else "mismatch"}
