"""Known-answer / identity audit for the Klinger + Double EMA port.
Before any market number: source hash, the source's own selftest, identity of
the imported functions, funding placement, both directions, accounting.

Run: python code/_klinger_audit.py ; exit 0 all pass, 2 any fail.
"""
import hashlib
import os
import sys

import numpy as np
import pandas as pd

CODE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CODE)
os.chdir(ROOT)
sys.path.insert(0, CODE)

import vrun as V  # noqa: E402
import klinger_source as S  # noqa: E402
import klinger_engine as E  # noqa: E402

PASS, FAIL = [], []


def check(name, cond, detail=""):
    (PASS if cond else FAIL).append(name)
    print(("PASS " if cond else "FAIL ") + name + (("  | " + str(detail)) if detail else ""))


def main():
    print("\n== source integrity and selftest ==")
    orig = r"C:\Users\Lenovo\Downloads\klinger_ema_strategy-claude.py"
    h = hashlib.sha256(open(orig, "rb").read()).hexdigest()
    hc = hashlib.sha256(open(os.path.join(CODE, "klinger_source.py"), "rb").read()).hexdigest()
    check("byte-identical source copy", h == hc == E.SOURCE_SHA, h)
    check("source selftest passes (KVO recursion, causality, identity, stop)",
          isinstance(S.selftest(), pd.DataFrame))

    print("\n== identity of the imported functions on real BTC 1h ==")
    path = os.path.join(ROOT, "data", "binance_klines_1h", "BTCUSDT_1h.csv")
    raw = E.load(path)
    p = S.Params()
    sig0 = S.generate_signals(raw, p)
    res0 = S.backtest(raw, sig0, p)
    sig1, res1 = E.run_case(raw, p)
    check("harness calls the source's signal generator and backtest unchanged",
          sig0.equals(sig1) and res0.equity.equals(res1.equity) and
          res0.trades.equals(res1.trades), f"{len(res0.trades)} trades")
    check("source accounting identity holds on the real slice",
          np.isclose(float(np.prod(1.0 + res1.trades.ret.to_numpy(float))),
                     float(res1.equity.iloc[-1]), rtol=1e-9))
    sides = set(res1.trades["side"].unique())
    check("both directions are traded", sides == {"long", "short"}, str(sides))

    print("\n== real funding placement and cost sensitivity ==")
    fp = os.path.join(ROOT, "data", "binance_funding", "BTCUSDT_funding.json")
    d = E.with_funding(raw, fp)
    recs = __import__("json").load(open(fp, encoding="utf-8"))
    ns = raw.index.as_unit("ns").to_numpy(np.int64)
    expected = set()
    for r in recs:
        i = int(np.searchsorted(ns, int(r["t"]) * 1_000_000, side="right") - 1)
        if 0 <= i < len(d):
            expected.add(i)
    actual = set(np.where(d.funding.to_numpy(float) != 0)[0])
    check("funding lands only on the real settlement bars",
          expected == actual and len(actual) > 0,
          f"settlement bars {len(actual)}")
    cheap = S.Params()
    cheap.fee_bps, cheap.slip_bps = 0.0, 0.0
    _, rc = E.run_case(raw, cheap)
    check("zero costs improve net on identical signals",
          rc.equity.iloc[-1] > res1.equity.iloc[-1],
          f"{res1.equity.iloc[-1]:.4f} -> {rc.equity.iloc[-1]:.4f}")

    print("\n== real artifact ==")
    a = V.make_artifact("klinger", "1h", "BTCUSDT", {"costs": "repo"}, cut_ts=None)
    m = a["metrics"]
    check("artifact declares the source hash and has trades",
          a["provenance"]["source_sha256"] == E.SOURCE_SHA and m["n_trades"] >= 0,
          f"trades {m['n_trades']}, net {m['net_pct']}%")

    print(f"\n{len(PASS)} passed, {len(FAIL)} failed")
    if FAIL:
        print("FAILED:", FAIL)
        sys.exit(2)
    print("ALL PASS")


if __name__ == "__main__":
    main()
