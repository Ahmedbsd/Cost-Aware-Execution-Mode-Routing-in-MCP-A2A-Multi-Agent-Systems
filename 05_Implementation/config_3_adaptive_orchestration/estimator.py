"""Calibrated cost & success estimator per execution mode [DD6, DD7; routing_algorithm.md §4].

Parametric forms (shapes motivated by the literature; coefficients fitted on CALIBRATION runs only):
  M1  tokens = a + b*n_tools + c*n_sub^2      latency = e + d*n_sub        (one growing context; A030, A025)
  M2  tokens = a + b*n_sub                    latency = e + d*n_sub        (delegation overhead; A007, A030)
  M3  tokens = a*n_agents + b*n_sub + s       latency = e + d*depth        (distributed contexts, critical path)
Normalised cost  C = tokens/tok_ref + mu * latency/lat_ref     (refs = calibration means)
Success          P = (successes + 1) / (runs + 2) per (mode, n_caps bucket)  (Laplace; calibration only)
Online update: cost coefficients' residual correction by EMA of observed/predicted ratio per mode.
Success estimates are NOT updated online (ground truth is unknown at run time).
"""
from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np

MODES = ("M1", "M2", "M3")


def _design_row(mode: str, f: dict, target: str) -> list[float]:
    n_sub, n_tools, n_agents, depth = f["n_sub"], f["n_tools"], f["n_agents"], f["depth"]
    if target == "tokens":
        return {"M1": [1, n_tools, n_sub ** 2], "M2": [1, n_sub], "M3": [n_agents, n_sub, 1]}[mode]
    return {"M1": [1, n_sub], "M2": [1, n_sub], "M3": [1, depth]}[mode]


@dataclass
class Estimator:
    coef: dict = field(default_factory=dict)          # (mode, target) -> list[float]
    success: dict = field(default_factory=dict)       # "mode|bucket" -> [successes, runs]
    tok_ref: float = 3000.0
    lat_ref: float = 30.0
    mu: float = 1.0
    ema_alpha: float = 0.2
    ratio: dict = field(default_factory=lambda: {m: 1.0 for m in MODES})   # online correction

    # ------------------------------------------------------------------ prediction
    def predict(self, mode: str, f: dict) -> tuple[float, float]:
        tok = float(np.dot(self.coef.get(f"{mode}|tokens", [0] * 3), _design_row(mode, f, "tokens")))
        lat = float(np.dot(self.coef.get(f"{mode}|latency", [0] * 2), _design_row(mode, f, "latency")))
        r = self.ratio.get(mode, 1.0)
        return max(tok * r, 1.0), max(lat * r, 0.1)

    def cost(self, mode: str, f: dict) -> float:
        tok, lat = self.predict(mode, f)
        return tok / self.tok_ref + self.mu * lat / self.lat_ref

    def p_success(self, mode: str, f: dict) -> float:
        s, n = self.success.get(f"{mode}|{bucket(f)}", [0, 0])
        return (s + 1) / (n + 2)

    # ------------------------------------------------------------------ calibration
    @classmethod
    def fit(cls, rows: list[dict], mu: float = 1.0) -> "Estimator":
        """rows: [{"mode", "features", "tokens", "latency", "success"}] from calibration runs only."""
        est = cls(mu=mu)
        for mode in MODES:
            mr = [r for r in rows if r["mode"] == mode]
            for target in ("tokens", "latency"):
                if not mr:
                    continue
                X = np.array([_design_row(mode, r["features"], target) for r in mr], dtype=float)
                y = np.array([r[target] for r in mr], dtype=float)
                c, *_ = np.linalg.lstsq(X, y, rcond=None)
                est.coef[f"{mode}|{target}"] = [round(float(v), 4) for v in c]
            for r in mr:
                key = f"{mode}|{bucket(r['features'])}"
                s, n = est.success.get(key, [0, 0])
                est.success[key] = [s + int(bool(r["success"])), n + 1]
        if rows:
            est.tok_ref = float(np.mean([r["tokens"] for r in rows]))
            est.lat_ref = float(np.mean([r["latency"] for r in rows]))
        return est

    def update(self, mode: str, f: dict, tokens: float, latency: float) -> None:
        """Online cost adaptation (EMA of observed/predicted ratio)."""
        p_tok, p_lat = self.predict(mode, f)
        r_obs = 0.5 * (tokens / max(p_tok / self.ratio[mode], 1.0) + latency / max(p_lat / self.ratio[mode], 0.1))
        self.ratio[mode] = round((1 - self.ema_alpha) * self.ratio[mode] + self.ema_alpha * r_obs, 4)

    # ------------------------------------------------------------------ persistence
    def save(self, path: Path) -> None:
        path.write_text(json.dumps(self.__dict__, indent=1), encoding="utf-8")

    @classmethod
    def load(cls, path: Path) -> "Estimator":
        return cls(**json.loads(path.read_text(encoding="utf-8")))


def bucket(f: dict) -> str:
    return "1cap" if f["n_caps"] <= 1 else ("2cap" if f["n_caps"] == 2 else "3cap+")
