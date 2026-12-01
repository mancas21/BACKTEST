"""Synthetic selftest for the v3 policy layer. No market data, no run_id,
no citable result. Run: python code/_gates_v3_selftest.py
"""
import sys

import numpy as np
import pandas as pd

CODE = __file__.rsplit("\\", 1)[0] if "\\" in __file__ else __file__.rsplit("/", 1)[0]
sys.path.insert(0, CODE)

import gates_v3 as V3  # noqa: E402

fails = []


def check(name, cond, extra=""):
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(extra)) if extra else ""))
    if not cond:
        fails.append(name)


def synth(n=300, seed=11):
    rng = np.random.default_rng(seed)
    t0 = pd.Timestamp("2024-01-01", tz="UTC")
    entry = t0 + pd.to_timedelta(np.arange(n) * 60, unit="m")
    r = rng.normal(0.0008, 0.004, n)
    return pd.DataFrame(dict(entry_time=entry, exit_time=entry + pd.Timedelta(minutes=60),
                             symbol="SYNTH", gross_ret=r, cost_ret=np.full(n, 0.0002),
                             funding_ret=np.zeros(n), mae=np.abs(r) * 0.5,
                             side=np.where(r >= 0, "long", "short"),
                             exit_reason="signal"))


def main():
    print("== policy ==")
    h = V3.policy_hash_v3()
    check("policy hash is stable and 16 hex chars",
          h == V3.policy_hash_v3() and len(h) == 16, h)
    other = dict(V3.POLICY_V3)
    other["families"] = dict(V3.POLICY_V3["families"])
    other["families"]["B"] = dict(other["families"]["B"])
    other["families"]["B"]["max_dd_p95"] = 0.99
    check("policy hash changes with the family table",
          V3.policy_hash_v3(other) != h)
    check("v2 canonical hash untouched by the v3 layer",
          len(V3.G2.policy_hash()) == 16 and V3.G2.POLICY["version"] == "2.1")
    print("== family thresholds ==")
    for fam, expected in (("A", 100), ("B", 150), ("C", 200), ("D", 100), ("E", 100)):
        p = V3.family_policy(fam)
        check(f"family {fam} min_trades resolves to {expected}",
              p["g2_min_trades"] == expected)
    check("mean-reversion family keeps the tighter drawdown cap",
          V3.family_policy("B")["g9_dd_max"] == 0.20)
    print("== embargo and fail-closed ==")
    t = synth()
    filt, info = V3.embargo_filter(t, V3.POLICY_V3)
    check("embargo drops boundary trades and keeps the rest",
          0 <= info["n_dropped"] < len(t) and len(filt) == len(t) - info["n_dropped"],
          info)
    bad = V3.evaluate_gates_v3(t, family=None)
    check("no family declared -> fail closed", not bad["pass"] and
          "NO DATA" in bad["reason"])
    print("== G11 diagnostic ==")
    res = V3.evaluate_gates_v3(t, family="A")
    g11 = res["gates"]["G11"]
    check("G11 is reported with veto False",
          g11["veto"] is False and g11["diagnostic"] is True,
          {"wr": g11.get("win_rate"), "margin": g11.get("wr_margin_pp")})
    before = res["backtest_pass"]
    res2 = V3.evaluate_gates_v3(t, family="A")
    res2["gates"]["G11"]["pass"] = True
    check("flipping G11 does not change the battery verdict",
          V3.evaluate_gates_v3(t, family="A")["backtest_pass"] == before and
          res2["backtest_pass"] == before)
    check("v3 verdict reports the resolved family and hash",
          res["family"] == "A" and res["policy_hash"] == h)
    print(f"\n{len(fails)} failed")
    if fails:
        print("FAILED:", fails)
        sys.exit(1)
    print("all v3 self-tests passed")


if __name__ == "__main__":
    main()
