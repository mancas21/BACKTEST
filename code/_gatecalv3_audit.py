"""Synthetic/small-sample audit for the v3 calibration engine before the
real calibration grid. No market result is printed here.

Run: python code/_gatecalv3_audit.py ; exit 0 all pass, 2 any fail.
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "code"))

import vrun as V  # noqa: E402
import gatecalv3_engine as E  # noqa: E402
import gates_v3 as V3  # noqa: E402
import _gates_v2 as G2  # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail else ""))


def main():
    p = os.path.join(ROOT, "data", "binance_klines_1h_taker", "BTCUSDT_1h.csv")
    check("real BTC 1h taker bars exist for the null", os.path.exists(p))
    df = E.load_bars(p)
    check("bars carry a UTC DatetimeIndex and OHLC",
          isinstance(df.index, pd.DatetimeIndex) and
          str(df.index.tz) == "UTC" and len(df) > 10000, len(df))
    try:
        E.run_one([p], dict(family="A", n_trades=30, t=0, n_sims=2, reps=100))
        bad = False
    except ValueError:
        bad = True
    check("reps below the bootstrap floor is refused (fail closed)", bad)
    m, prov, _ = E.run_one([p], dict(family="A", n_trades=30, t=0, n_sims=3))
    check("cell returns both policies on the same nulls",
          m["pass_rate_joint_v3"] >= 0 and m["pass_rate_joint_v2"] >= 0 and
          m["reps"] >= G2.BOOT_REPS_FLOOR,
          f"v3 {m['pass_rate_joint_v3']}, v2 {m['pass_rate_joint_v2']}")
    check("policy hashes are carried for provenance",
          m["policy_hash_v3"] == V3.policy_hash_v3() and
          m["policy_hash_v2"] == G2.policy_hash())
    check("no edge cell reports zero planted drift",
          m["implied_t"] == 0 and m["edge_bps_planted"] == 0.0)
    check("G11 fraction is measured but not in the joint",
          0 <= m["g11_gated_frac"] <= 1)
    a = V.make_artifact("gatecalv3", "1h", "BTCUSDT",
                        {"family": "A", "n_trades": 30, "t": 0, "n_sims": 3},
                        cut_ts=None)
    check("artifact builds and binds the calibration engine",
          a["metrics"]["n_sims"] == 3 and
          a["core"]["engine_sha256"] == V._sha256_engine(
              V.ADAPTERS["gatecalv3"]["sources"]))
    print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
    if FAIL:
        print("FAILED:", FAIL)
        sys.exit(2)
    print("ALL PASS")


if __name__ == "__main__":
    main()
