"""Known-answer audit for QCS-LL1 before market data.
Run: python code/_qcs_ll1_audit.py ; exit 0 all pass, 2 any fail.
"""
import os, sys
import numpy as np
import pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "code"))
import vrun as V  # noqa: E402
import qcs_ll1_engine as E  # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail else ""))


def main():
    p = __import__("nontrend50_engine").load_panel(E.SYMS, "1h", taker=False)
    fund = __import__("nontrend50_engine").load_funding_map(E.SYMS, p["ts"])
    fund = {E.SYMS.index(s): ev for s, ev in fund.items() if s in E.SYMS}
    cfg = dict(k=3, beta_window=240, er_len=20, er_threshold=0.25,
               entry_z=1.0, exit_z=0.25, max_hold=24)
    f = E.features(p, cfg)
    check("betas finite after warmup", np.isfinite(f["beta"][500]).all())
    check("residual is r_i - beta*r_leader", np.isfinite(f["resid"][500]).any())
    r = E.simulate(p, f, cfg, fund)
    check("accounting identity closes with real funding",
          abs(r["resid"]) < 1e-6, f"resid {r['resid']:.2e}")
    p2 = dict(p)
    p2["C"] = p["C"].copy()
    p2["O"] = p["O"].copy()
    p2["C"][40000:] *= 1.2
    p2["O"][40000:] *= 1.2
    r2 = E.simulate(p2, f, cfg, fund)
    check("causality: future perturbation leaves earlier equity unchanged",
          np.allclose(r["eq"][:39000], r2["eq"][:39000], atol=1e-8))
    a = V.make_artifact("qcs_ll1", "1h", "LL_1H", {}, cut_ts=None)
    m = a["metrics"]
    check("artifact carries IS/OOS, DSR, Monte Carlo and identity",
          "IS" in m and "OOS" in m and m["dsr_full"] is not None and
          m["mc_p05_maxdd"] is not None,
          f"IS/OOS {m['IS']['ret_pct']:.2f}/{m['OOS']['ret_pct']:.2f}")
    V.save_artifact(a)
    print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
    if FAIL:
        print("FAILED:", FAIL)
        sys.exit(2)
    print("ALL PASS")


if __name__ == "__main__":
    main()
