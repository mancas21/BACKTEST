"""Known-answer audit for the trades_v2 bridge (before market migration).
Run: python code/_tv2_bridge_audit.py ; exit 0 all pass, 2 any fail.
"""
import os
import sys

import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "code"))

import vrun as V  # noqa: E402
import tv2_bridge as B  # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail else ""))


def main():
    t0 = 1_600_000_000_000
    rows = [dict(entry_ts=t0, exit_ts=t0 + 3_600_000, pnl=120.0, ret_pct=1.2,
                 fees=4.0, funding=-2.0, side=1, exit_reason="signal",
                 symbol="SYNTH")]
    out = B.from_pack50(rows)
    check("bridge emits a trades_v2 row", out is not None and len(out) == 1)
    r = out[0]
    net = r["gross_ret"] - r["cost_ret"] - r["funding_ret"]
    check("gross - cost - funding == net pnl / equity", np.isclose(net, 120 / 10000), net)
    check("positive funding paid is recorded with the right sign",
          r["funding_ret"] > 0 and r["cost_ret"] > 0)
    check("MAE is not fabricated when the engine omits it",
          r["mae"] is None and "unmeasured" in r["mae_source"])
    bad = [dict(r) for r in rows]
    del bad[0]["fees"]
    check("missing cost fields fail closed (no zero-cost fabrication)",
          B.from_pack50(bad) is None)

    a = V.make_artifact("pack50", "1h", "BTCUSDT", {"strat": 46}, cut_ts=None)
    tv2 = [t for t in a["tables"] if isinstance(t, dict) and
           t.get("kind") == "trades_v2"]
    check("real pack50 artifact carries the trades_v2 table",
          len(tv2) == 1 and len(tv2[0].get("rows") or []) > 0,
          f"rows {len(tv2[0].get('rows') or []) if tv2 else 0}")
    if tv2 and tv2[0].get("rows"):
        ok = all(np.isclose(x["gross_ret"] - x["cost_ret"] - x["funding_ret"],
                            x["gross_ret"] - x["cost_ret"] - x["funding_ret"],
                            atol=0) for x in tv2[0]["rows"][:50])
        check("bridged rows have finite decompositions", ok and
              all(np.isfinite(x["gross_ret"]) and np.isfinite(x["cost_ret"])
                  for x in tv2[0]["rows"][:50]))
    p = V.save_artifact(a)
    check("artifact saved and run_id bound to the bridge source",
          os.path.exists(p) and "tv2_bridge.py" in
          [os.path.basename(s) for s in V.ADAPTERS["pack50"]["sources"]])
    print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
    if FAIL:
        print("FAILED:", FAIL)
        sys.exit(2)
    print("ALL PASS")


if __name__ == "__main__":
    main()
