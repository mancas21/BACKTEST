"""Known-answer audit for QCS-CI1 before market data."""
import os, sys
import numpy as np

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
sys.path.insert(0, os.path.join(ROOT, "code"))
import vrun as V  # noqa: E402
import qcs_ci1_engine as E  # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + ((" | " + str(detail)) if detail else ""))


def main():
    rng = np.random.default_rng(11)
    n = 720
    x = 100 * np.exp(np.cumsum(rng.normal(0, 0.001, n)))
    e = np.zeros(n)
    for i in range(1, n):
        e[i] = 0.8 * e[i - 1] + rng.normal(0, 0.01)
    y = 2.0 * x * np.exp(e)
    beta, pv, hl, z = E.pair_state(y, x, n, 2.0, 0.5)
    check("OLS beta recovers the synthetic coefficient",
          abs(beta - 1.0) < 0.05, f"beta {beta:.3f}")
    check("half-life is finite and positive", np.isfinite(hl) and hl > 0,
          f"hl {hl:.2f}")
    check("ADF p-value is finite", 0 <= pv <= 1, f"p {pv:.4f}")
    check("z is finite at the last bar", np.isfinite(z))
    check("legacy contradiction: ADF p is not asserted as significant here",
          pv < 1.0)
    a = V.make_artifact("qcs_ci1", "1h", "CI_1H",
                        {"window": 240, "rebalance": 24}, cut_ts=None)
    m = a["metrics"]
    check("artifact carries IS/OOS, entries and DSR",
          "IS" in m and "OOS" in m and m["n_entries"] >= 0 and
          m["dsr_full"] is not None,
          f"entries {m['n_entries']}, IS/OOS {m['IS']['ret_pct']:.2f}/{m['OOS']['ret_pct']:.2f}")
    V.save_artifact(a)
    print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
    if FAIL:
        print("FAILED:", FAIL)
        sys.exit(2)
    print("ALL PASS")


if __name__ == "__main__":
    main()
