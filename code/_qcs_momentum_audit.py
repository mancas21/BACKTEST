"""Known-answer audit for QCS-MOM-1 before any market number.
Run: python code/_qcs_momentum_audit.py ; exit 0 all pass, 2 any fail.
"""
import os
import sys

import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "code"))

import vrun as V  # noqa: E402
import qcs_momentum_engine as E  # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail else ""))


def main():
    print("== sizing and gate ==")
    n = 20
    z = np.tile(np.arange(n, dtype=float), (n, 1))
    vol = np.full((n, n), 0.3)
    trend = np.full(n, True)
    cfg = dict(k=3, rebalance=168)
    w, viol = E.weights(z, vol, trend, 0, cfg, E.INIT)
    check("dollar-neutral at fill and top/bottom 3 selected",
          np.isclose(w.sum(), 0.0, atol=1e-9) and
          (w > 0).sum() == 3 and (w < 0).sum() == 3, f"viol {viol}")
    w_off, _ = E.weights(z, vol, np.full(n, False), 0, cfg, E.INIT)
    check("regime gate forces flat when not trending", np.all(w_off == 0))
    w2, _ = E.weights(z, np.full((n, n), 0.9), trend, 0, cfg, E.INIT)
    check("vol-target normalizes gross to 1.0", np.isclose(np.abs(w2).sum(), 1.0))

    print("== real panel mechanics ==")
    syms = __import__("nontrend50_engine").u_symbols()
    p, fund = E._panel(syms)
    sig = E._series(p, dict(lookback=168, er_len=20, er_threshold=0.25))
    check("cross-sectional z has finite values on the real universe",
          np.isfinite(sig["z"][1000]).sum() >= 10)
    res = E.simulate(p, sig, dict(k=3, rebalance=168), funding=True, fund_map=fund)
    check("accounting identity closes with real funding",
          abs(res["resid"]) < 1e-6, f"resid {res['resid']:.2e}")
    check("book is flat or neutral at every fill",
          all(np.isclose(float(np.asarray(x["w"]).sum()), 0.0, atol=1e-6)
              for x in res["phase"]))
    p2 = dict(p)
    p2["C"] = p["C"].copy()
    p2["C"][40000:] *= 1.2
    r2 = E.simulate(p2, sig, dict(k=3, rebalance=168), funding=True, fund_map=fund)
    rb = int(40000 / 168 * 168)
    check("causality: future perturbation leaves earlier equity unchanged",
          np.allclose(res["eq"][:rb - 1], r2["eq"][:rb - 1], atol=1e-8))

    print("== artifact ==")
    a = V.make_artifact("qcs_momentum", "1h", "U_1H", {}, cut_ts=None)
    m = a["metrics"]
    check("artifact carries IS/OOS, DSR and Monte Carlo percentile",
          "IS" in m and "OOS" in m and m["dsr_full"] is not None and
          m["mc_p05_maxdd"] is not None,
          f"IS/OOS ret {m['IS']['ret_pct']:.2f}/{m['OOS']['ret_pct']:.2f}")
    V.save_artifact(a)
    print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
    if FAIL:
        print("FAILED:", FAIL)
        sys.exit(2)
    print("ALL PASS")


if __name__ == "__main__":
    main()
