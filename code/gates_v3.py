"""Validation policy v3.0 — family-parametric gates over the audited v2 layer.

The v2 block in `code/_gates_v2.py` stays the measurement engine; this module
adds the v3 policy: family thresholds (G2/G4/G9), G3 embargo, G11 as a
DIAGNOSTIC (no veto), and a family-aware policy hash that a new artifact binds
in its `core`. Legacy artifacts keep their v2 verdicts and their run_ids.

Nothing printed here is a market result and nothing here carries a run_id.
Selftest: code/_gates_v3_selftest.py (all synthetic).
"""
from __future__ import annotations

import copy
import hashlib
import math
from typing import Any, Dict, Optional

import numpy as np
import pandas as pd

import _gates_v2 as G2

FAMILIES = ("A", "B", "C", "D", "E")

POLICY_V3: Dict[str, Any] = copy.deepcopy(G2.POLICY)
POLICY_V3["version"] = "3.0"
# G3: purged split PLUS embargo around the boundary (bars, median spacing)
POLICY_V3["g3_embargo_bars"] = 5
# G11: diagnostic only — reported, never a veto (mathematically implied by G1)
POLICY_V3["g11_diagnostic"] = True
# family-parametric constants (section 5 of the v3 protocol)
POLICY_V3["families"] = {
    "A": {"min_trades": 100, "min_buckets": 6, "worst_bucket": -0.15,
          "max_dd_p95": 0.35, "cost_gate_rt": "measured"},
    "B": {"min_trades": 150, "min_buckets": 6, "worst_bucket": -0.08,
          "max_dd_p95": 0.20, "cost_gate_rt": "measured"},
    "C": {"min_trades": 200, "min_buckets": 6, "worst_bucket": -0.06,
          "max_dd_p95": 0.15, "cost_gate_rt": "measured"},
    "D": {"min_trades": 100, "min_buckets": 6, "worst_bucket": -0.10,
          "max_dd_p95": 0.25, "cost_gate_rt": "measured"},
    "E": {"min_trades": 100, "min_buckets": "regime", "worst_bucket": -0.06,
          "max_dd_p95": 0.15, "cost_gate_rt": "measured"},
}


def policy_hash_v3(policy: Dict[str, Any] = POLICY_V3) -> str:
    """Canonical hash of the exact policy (family table included)."""
    return hashlib.sha256(G2._canon(policy).encode()).hexdigest()[:16]


def family_policy(family: str, policy: Dict[str, Any] = POLICY_V3) -> Dict[str, Any]:
    """Resolve one family's thresholds into a flat policy for the v2 layer."""
    if family not in FAMILIES:
        raise ValueError(f"unknown edge family {family!r}; expected one of {FAMILIES}")
    f = policy["families"][family]
    p = copy.deepcopy(policy)
    p["g2_min_trades"] = f["min_trades"]
    p["g4_min_scored_buckets"] = (6 if f["min_buckets"] == "regime"
                                  else f["min_buckets"])
    p["g4_worst_bucket_min"] = f["worst_bucket"]
    p["g9_dd_max"] = f["max_dd_p95"]
    p["edge_family"] = family
    return p


def embargo_filter(trades: pd.DataFrame, policy: Dict[str, Any]) -> tuple[pd.DataFrame, dict]:
    """Drop trades whose ENTRY lies inside the embargo window around the
    70/30 split. The span and median bar spacing come from the trades
    themselves, so the embargo is measured, not guessed from a clock."""
    t = trades.copy()
    if t.empty or "entry_time" not in t:
        return t, {"embargo_bars": 0, "n_dropped": 0}
    et = pd.to_datetime(t["entry_time"], utc=True)
    t0, t1 = et.min(), et.max()
    split = t0 + (t1 - t0) * float(policy["g3_split"])
    dt = et.sort_values().diff().dropna()
    spacing = dt.median() if len(dt) else pd.Timedelta(0)
    embargo = spacing * int(policy["g3_embargo_bars"])
    mask = (abs(et - split) <= embargo)
    n = int(mask.sum())
    return t[~mask].reset_index(drop=True), {
        "embargo_bars": int(policy["g3_embargo_bars"]),
        "embargo_ns": int(embargo.value) if hasattr(embargo, "value") else 0,
        "n_dropped": n,
    }


_V2_HARD = [f"G{i}" for i in range(1, 10)]


def evaluate_gates_v3(trades: pd.DataFrame, ctx: Optional[G2.GateContext] = None,
                      family: Optional[str] = None,
                      policy: Dict[str, Any] = POLICY_V3,
                      forward: Optional[pd.DataFrame] = None,
                      prereg: Optional[Dict[str, Any]] = None) -> Dict[str, Any]:
    """Family-aware battery. Fail-closed with no declared family."""
    if family not in FAMILIES:
        return {"available": True, "pass": False, "backtest_pass": False,
                "cleared": False, "policy_hash": policy_hash_v3(policy),
                "policy_version": "3.0", "family": family,
                "gates": {}, "reason": "NO DATA: edge_family not declared (P2)"}
    ctx = ctx or G2.GateContext()
    emb, info = embargo_filter(trades, policy)
    res = G2.evaluate_gates_v2(emb, ctx, family_policy(family, policy),
                               forward=forward, prereg=prereg)
    gates = res["gates"]
    if policy.get("g11_diagnostic", False):
        gates["G11"]["diagnostic"] = True
        gates["G11"]["veto"] = False
    hard = [g for g in _V2_HARD if g in gates]
    bt_pass = bool(hard and all(gates[g]["pass"] for g in hard))
    cleared = bool(bt_pass and gates.get("G10", {}).get("pass") is True) \
        if "G10" in gates and gates["G10"]["pass"] is not None else bool(bt_pass)
    modes = list(res.get("failure_modes") or [])
    if gates.get("G11", {}).get("pass") is False:
        modes = [m for m in modes if "WR_MARGIN" not in m]
        modes.append("G11 diagnostic: high win-rate close to breakeven (no veto)")
    return {
        "available": True, "pass": bt_pass, "backtest_pass": bt_pass,
        "cleared": cleared, "policy_hash": policy_hash_v3(policy),
        "policy_version": "3.0", "family": family, "gates": gates,
        "failure_modes": modes, "embargo": info,
        "policy_source": "_gates_v2 measurement layer",
    }
