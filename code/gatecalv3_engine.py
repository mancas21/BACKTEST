#!/usr/bin/env python
"""v3 calibration engine: measure the gate set itself under random-entry
nulls on REAL BTCUSDT 1h bars, for the v3 family policies and v2.2.

No strategy signal, no promotion. Every number lives in the artifact.
Pre-registration: results/v3_calibration_pre_registration.md.
"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd

import _gates_v2 as G2
import gates_v3 as V3

REPS = 5000          # canonical floor, never below
HOLDS = [2, 4, 8, 16, 32, 72]
RT_BPS = 11.0
HARD_V2 = [f"G{i}" for i in range(1, 10)]


def load_bars(path):
    d = pd.read_csv(path)
    d.columns = [str(c).strip().lower() for c in d.columns]
    d.index = pd.to_datetime(d["open_ts"], unit="ms", utc=True)
    return d[["open", "high", "low", "close", "volume"]].sort_index()


def _joint(gates, keys):
    vals = [gates.get(k, {}).get("pass") for k in keys]
    return bool(vals and all(v is True for v in vals))


def run_one(paths, params):
    fam = str(params["family"]).upper()
    if fam not in V3.FAMILIES:
        raise ValueError(f"family must be one of {V3.FAMILIES}")
    n_target = int(params["n_trades"])
    t = float(params["t"])
    n_sims = int(params["n_sims"])
    reps = int(params.get("reps", REPS))
    if reps < G2.BOOT_REPS_FLOOR:
        raise ValueError("reps below boot_reps_floor")
    seed = (int(params.get("seed", 7)) +
            {"A": 1, "B": 2, "C": 3, "D": 4, "E": 5}[fam] * 1000 +
            {100: 10, 300: 30}.get(n_target, n_target) + int(t))
    rng = np.random.default_rng(seed)
    df = load_bars(paths[0])
    ctx = G2.GateContext(benchmark_close=df["close"], max_leverage=1.0,
                         n_trials=1)
    pol_v3 = V3.family_policy(fam)
    pol_v3 = dict(pol_v3)
    pol_v3["boot_reps"] = reps
    pol_v2 = dict(G2.POLICY)
    pol_v2["boot_reps"] = reps

    # null dispersion measured on the same bars, before planting any edge
    null_r = []
    for _ in range(n_sims):
        tr = G2.random_entry_trades(df, n_target, HOLDS, rng, rt_cost_bps=RT_BPS)
        null_r.extend((tr["gross_ret"] - tr["cost_ret"] - tr["funding_ret"]).to_numpy(float))
    sigma = float(np.std(null_r))
    edge_bps = t * sigma / np.sqrt(n_target) * 1e4 + (RT_BPS if t > 0 else 0.0)

    per_gate = {g: 0 for g in HARD_V2}
    per_v2 = {g: 0 for g in HARD_V2}
    j3 = j3x7 = j2 = j2x7 = g11_on = 0
    for _ in range(n_sims):
        tr = G2.random_entry_trades(df, n_target, HOLDS, rng, rt_cost_bps=RT_BPS,
                                    edge_bps=edge_bps)
        v3 = V3.evaluate_gates_v3(tr, ctx, fam, policy=pol_v3)["gates"]
        v2 = G2.evaluate_gates_v2(tr, ctx, pol_v2)["gates"]
        for g in HARD_V2:
            per_gate[g] += int(v3[g]["pass"] is True)
            per_v2[g] += int(v2[g]["pass"] is True)
        j3 += int(_joint(v3, HARD_V2))
        j3x7 += int(_joint(v3, [g for g in HARD_V2 if g != "G7"]))
        j2 += int(_joint(v2, HARD_V2))
        j2x7 += int(_joint(v2, [g for g in HARD_V2 if g != "G7"]))
        g11_on += int(v3["G11"]["gated"])

    out = dict(family=fam, n_trades=n_target, implied_t=t, n_sims=n_sims,
               reps=reps, edge_bps_planted=round(edge_bps, 4),
               expectancy_bps=round(float(np.mean(null_r) * 1e4), 4),
               net_std_bps=round(float(sigma * 1e4), 4),
               pass_rate_joint_v3=round(j3 / n_sims, 6),
               pass_rate_joint_ex_G7_v3=round(j3x7 / n_sims, 6),
               pass_rate_joint_v2=round(j2 / n_sims, 6),
               pass_rate_joint_ex_G7_v2=round(j2x7 / n_sims, 6),
               upper95_joint_v3=round(G2._upper95_rate(j3, n_sims), 6),
               upper95_joint_v2=round(G2._upper95_rate(j2, n_sims), 6),
               pass_rate_by_gate_v3={g: round(per_gate[g] / n_sims, 6)
                                     for g in HARD_V2},
               pass_rate_by_gate_v2={g: round(per_v2[g] / n_sims, 6)
                                     for g in HARD_V2},
               g11_gated_frac=round(g11_on / n_sims, 6),
               policy_hash_v3=V3.policy_hash_v3(),
               policy_hash_v2=G2.policy_hash(),
               seed=seed)
    prov = dict(adapter="gatecalv3", engine_version="gatecalv3-1",
                source="results/v3_calibration_pre_registration.md")
    return out, prov, []
