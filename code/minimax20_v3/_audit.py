"""
_audit.py - SYNTHETIC known-answer + causality audit of the RECONSTRUCTED glue.

Nothing here is a performance claim. Run BEFORE real data:
  python code/minimax20_v3/_audit.py
Checks canonical formulas against naive loop references, causality (truncation),
engine accounting identity, and that every strategy executes without error on
synthetic data.
"""
from __future__ import annotations

import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)

import indicators as ind
from precompute_v3 import precompute_all
from engine import Portfolio, compute_metrics
import strategies_v3 as S3

PASSED, FAILED = [], []


def ck(name, ok, detail=""):
    (PASSED if ok else FAILED).append(name)
    print(f"{'PASS' if ok else 'FAIL'} {name} {detail}")


def close(a, b, tol=1e-9):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a.shape == b.shape and np.allclose(a, b, rtol=tol, atol=tol, equal_nan=True)


def naive_ema(x, n):
    a = 2.0 / (n + 1); out = [x[0]]
    for v in x[1:]:
        out.append(a * v + (1 - a) * out[-1])
    return np.array(out)


def naive_rsi(x, n):
    x = np.asarray(x, float)
    d = np.diff(x, prepend=np.nan)
    g = np.where(d > 0, d, 0.0); l = np.where(d < 0, -d, 0.0)
    g[np.isnan(d)] = np.nan; l[np.isnan(d)] = np.nan
    ag = al = np.nan
    out = []
    for i in range(len(x)):
        if np.isnan(g[i]):
            out.append(np.nan); continue
        if np.isnan(ag):
            ag, al = g[i], l[i]
        else:
            ag = g[i] / n + ag * (n - 1) / n
            al = l[i] / n + al * (n - 1) / n
        out.append(100.0 if al == 0 else 100.0 - 100.0 / (1 + ag / al))
    return np.array(out)


def synth(n=1200, seed=7):
    rng = np.random.default_rng(seed)
    c = 100 * np.exp(np.cumsum(rng.normal(0.0002, 0.01, n)))
    o = np.r_[c[0], c[:-1]]
    wick = np.abs(rng.normal(0, 0.005, n))
    h = np.maximum(o, c) * (1 + wick)
    l = np.minimum(o, c) * (1 - wick)
    v = rng.uniform(10, 100, n)
    ts = (np.arange(n) * 3_600_000 + 1_700_000_000_000).astype(np.int64)
    return {"open": o, "high": h, "low": l, "close": c, "volume": v, "timestamp": ts}


def main():
    d = synth()
    c, h, l, v = d["close"], d["high"], d["low"], d["volume"]

    ck("ema matches naive", close(ind.ema(c, 14), naive_ema(c, 14)))
    # RSI: compare only the finite overlapping region (warmup seeding differs:
    # Wilder-rma NaNs the first n bars; the naive reference is finite from bar 1)
    ra, rb = ind.rsi(c, 14), naive_rsi(c, 14)
    m = np.isfinite(ra) & np.isfinite(rb)
    ck("rsi matches naive (finite overlap)", bool(m.sum()) and np.max(np.abs(ra[m] - rb[m])) < 1e-8,
       f"maxdiff={np.max(np.abs(ra[m]-rb[m])):.2e}")
    ck("atr warmup leading NaN", np.isnan(ind.atr(h, l, c, 14)[:13]).all())

    # supertrend direction in domain, causal direction flips only on close
    _, sd = ind.supertrend(h, l, c, 10, 3.0)
    ck("supertrend dir in {-1,1}", set(np.unique(sd[10:])) <= {-1.0, 1.0})

    # rolling_corr naive
    a, b = c, c * 0.5 + 10
    rc = ind.rolling_corr(a, b, 20)
    ref = np.full(len(c), np.nan)
    for i in range(19, len(c)):
        ref[i] = np.corrcoef(a[i - 19:i + 1], b[i - 19:i + 1])[0, 1]
    ck("rolling_corr matches naive", close(rc, ref, 1e-8))

    # precompute causality: truncation prefix equality
    pc_full = precompute_all({"SOL/USDC": d})
    d2 = {k: val[:700] for k, val in d.items()}
    pc_cut = precompute_all({"SOL/USDC": d2})
    keys = ("atr14", "st_dir", "cmo14", "aroon_up", "slope48", "vwma20",
            "pct24", "rsi14", "close_high22", "hv30", "ret48", "ret_mean168", "max720")
    ok = all(close(pc_full["SOL/USDC"][k][:700], pc_cut["SOL/USDC"][k]) for k in keys)
    ck("precompute causal (truncation invariance)", ok)

    # engine accounting: the AUTHOR engine has a declared defect -- close_position
    # debits the exit fee but NOT the entry fee from trade.pnl (entry fee leaves
    # cash only). So equity = INIT + sum(pnl) - sum(entry_fees). We AUDIT that the
    # gap equals exactly the entry fee, and the adapter corrects pnl by adding it
    # back (declared), never editing the byte-identical engine.
    port = Portfolio(initial_cash=100000, fee_rate=0.0005, slippage_rate=0.0005)
    for i in range(50, len(c)):
        ts_ = int(d["timestamp"][i]); marks = {"SOL/USDC": c[i]}
        port.mark(ts_, marks)
        if i == 60:
            pos = port.open_position("SOL/USDC", c[i], c[i] * 0.98, ts_, i, port.equity(marks))
            entry_notional = pos.entry_price * pos.qty
        if i == 80:
            port.close_position("SOL/USDC", c[i], ts_, "audit-close")
    eq_end = port.equity({"SOL/USDC": c[-1]})
    pnl_sum = sum(t.pnl for t in port.closed_trades)
    entry_fee = entry_notional * 0.0005
    gap = eq_end - (100000 + pnl_sum)
    ck("engine gap == -entry fee (declared author defect)", abs(gap + entry_fee) < 1e-6,
       f"gap={gap:.2e} entry_fee={entry_fee:.2e}")
    # trade.pnl omits the entry fee -> it overstates true PnL by entry_fee.
    # Corrected PnL = pnl - entry_fee, which closes the identity.
    ck("corrected pnl (pnl - entry_fee) closes identity",
       abs(eq_end - (100000 + pnl_sum - entry_fee)) < 1e-6,
       f"resid={eq_end - (100000 + pnl_sum - entry_fee):.2e}")

    # install adapter shim: strategies_v3's strat_36 calls _open(risk_pct=...),
    # but the byte-identical strategies_v2._open has no such arg. Declared shim
    # in the adapter namespace only (source files untouched).
    import strategies_v2 as V2
    _orig_open = V2._open
    def _open_shim(port, s, pc, i, eq, atr_mult=2.0, risk_pct=None):
        saved = port.risk_per_trade
        if risk_pct is not None:
            port.risk_per_trade = float(risk_pct)
        try:
            return _orig_open(port, s, pc, i, eq, atr_mult)
        finally:
            port.risk_per_trade = saved
    S3._open = _open_shim

    # every strategy runs on the 5-name synthetic panel without error
    panel = {}
    for j, s in enumerate(("BTC/USDC", "ETH/USDC", "SOL/USDC", "AVAX/USDC", "LINK/USDC")):
        dd = synth(seed=100 + j)
        dd["close"] = dd["close"] * (1 + 0.01 * j)
        panel[s] = dd
    pcp = precompute_all(panel)
    ran = 0
    for sid, name, arch, fn in S3.STRATEGIES_V3:
        try:
            port = fn(pcp)
            m = compute_metrics(port)
            assert np.isfinite(m["cum_return_pct"]) or m["cum_return_pct"] == 0
            ran += 1
        except Exception as e:
            print(f"  strategy {sid} error: {type(e).__name__}: {e}")
    ck("all 20 strategies execute on synthetic panel (with declared shim)", ran == 20, f"ran={ran}")

    print(f"\n{len(PASSED)} passed, {len(FAILED)} failed (SYNTHETIC; no performance claim)")
    if FAILED:
        print("FAILED:", FAILED); sys.exit(1)


if __name__ == "__main__":
    main()
