#!/usr/bin/env python
"""_gate_layers_diff.py -- differential oracle for the two gate layers.

D2 of the 2026-11-29 audit: `gate2.py` and `_gates_v2.py` computed the same
gates with different estimators and published different `policy_hash` values;
both were accepted for promotion, which doubles the surface for a gate bug
(the N4 PBO auto-pass lived in one layer only). The canonical policy of record
is now `_gates_v2`. This script keeps `gate2` alive ONLY as a differential
oracle: it runs both on the same synthetic trade book and reports divergent
verdicts. It never promotes anything.

SYNTHETIC: seeded random returns; no market result, no run_id.
Run: python code/_gate_layers_diff.py   (0 = no divergence / 1 = divergence)
"""
from __future__ import annotations

import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import gate2 as G2  # noqa: E402
import _gates_v2 as GV  # noqa: E402

rng = np.random.default_rng(20261129)
n = 240
entry = pd.date_range("2024-01-01", periods=n, freq="D", tz="UTC")
exit_ = entry + pd.Timedelta(hours=6)
ret = rng.normal(0.0012, 0.012, n)
tr = pd.DataFrame({
    "entry_time": entry, "exit_time": exit_,
    "gross_ret": ret + 0.0011, "cost_ret": np.full(n, 0.0011),
    "funding_ret": np.zeros(n), "mae": np.abs(rng.normal(0.01, 0.02, n)),
    "side": np.where(ret >= 0, 1, -1), "exit_reason": "signal", "symbol": "SYNTH",
})
ctx = GV.GateContext(benchmark_close=pd.Series(100 * np.exp(np.cumsum(rng.normal(0, 0.006, n))),
                                               index=entry),
                     max_leverage=5.0, n_trials=1, trial_sr_var=1e-4)
res = GV.evaluate_gates_v2(tr, ctx)

# gate2's comparable measurements on the same fixed-size net returns
e_ts = entry.astype("int64").to_numpy()
x_ts = exit_.astype("int64").to_numpy()
lb = G2.expectancy_lb_bps(ret)[0] > 0  # (lb, observed, block length)
g2_split = G2.purged_split(e_ts, x_ts, ret * 100.0, min_oos=30)["pass"]

pairs = [
    ("G1 expectancy LB", bool(lb), bool(res["gates"]["G1"]["pass"])),
    ("G3 purged split", bool(g2_split), bool(res["gates"]["G3"]["pass"])),
]
print(f"canonical policy_hash: {GV.policy_hash()}")
print(f"differential oracle (gate2) policy_hash: {G2.policy_hash()} — NOT promotable")
bad = []
for name, a, b in pairs:
    print(f"  {name:<22} gate2={a!s:<5} canonical={b!s:<5}"
          + ("  <-- DIVERGENCE" if a != b else ""))
    if a != b:
        bad.append(name)
if bad:
    print(f"DIFF: {len(bad)} divergence(s): {bad}")
    sys.exit(1)
print(f"DIFF: OK — both layers agree on {len(pairs)} comparable measurements "
      "(oracle only; canonical policy is _gates_v2)")
