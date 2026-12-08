#!/usr/bin/env python
"""zlt_engine.py -- Zero Lag Trend Signals (MTF) [AlgoAlpha] port.

Faithful port of the Pine v5 indicator and the strategy wrapper supplied as
the source of record (2026-12-03). Conventions, all declared:

  indicator (1:1 with Pine)
    lag        = floor((length-1)/2)
    zlema      = ema(close + (close - close[lag]), length)   # alpha=2/(n+1), first-value seed
    volatility = highest(atr(length), 3*length) * mult        # atr = rma(tr), SMA-seeded
    trend      : +1 crossover(close, zlema+vol), -1 crossunder(close, zlema-vol), sticky
    flip_up/dn : crossover/crossunder(trend, 0)
    entry_*    : close crosses zlema while trend persists

  execution
    signals evaluated on the CLOSED bar, filled at the NEXT bar open
    "trend" mode: stop-and-reverse on flips; "entry" mode: small-triangle
    entries, flat on the opposite trend flip
    fee and slippage per side, adverse; leverage scales notional; force close
    at the last bar's close; equity <= 0 => ruined, equity zeroed and stop
    funding is NOT charged (declared, kline-only)

  deviations from the source script (declared)
    - MTF filter (Params.mtf) is NOT ported: the harness serves one base-TF
      CSV per run and the Pine table repaints on history anyway. mtf param
      must be empty; the engine refuses otherwise.
    - warm-up: first bar with a finite band is 3*length-1 (Pine highest() na
      until its window fills); no signal can fire before it.

  costs: headline = the source script's own declared constants
    (fee 5.0 + slip 1.0 bps per side = 12.0 bps RT). The repo-standard
    11.0 bps RT variant and the zero-cost control run INSIDE the same
    artifact (drag_pp is measured, never derived).

Known answers: python code/zlt_engine.py (ALL PASS required before any
real-data artifact).

Harness contract: run_symbol(paths, params) -> (metrics, prov, tables).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

ENGINE_VERSION = "zlt-1"
INIT = 10_000.0
# cost variants: source = the script's declared constants, repo = repo standard
COSTS = {"source": dict(fee=0.0005, slip=0.0001),   # 5 + 1 bps per side = 12 bps RT
         "repo": dict(fee=0.0005, slip=0.00005),    # 5 + 0.5 bps per side = 11 bps RT
         "zero": dict(fee=0.0, slip=0.0)}


# ------------------------------------------------------------------ primitives
def ema(x: np.ndarray, n: int) -> np.ndarray:
    """Pine ta.ema: alpha=2/(n+1), seeded with the first non-na value."""
    out = np.full(len(x), np.nan)
    a = 2.0 / (n + 1)
    prev = np.nan
    for i, v in enumerate(x):
        if np.isnan(v):
            continue
        prev = v if np.isnan(prev) else prev + a * (v - prev)
        out[i] = prev
    return out


def rma(x: np.ndarray, n: int) -> np.ndarray:
    """Pine ta.rma: seeded with SMA of the first n values, then Wilder smoothing."""
    out = np.full(len(x), np.nan)
    if len(x) < n:
        return out
    out[n - 1] = x[:n].mean()
    a = 1.0 / n
    for i in range(n, len(x)):
        out[i] = out[i - 1] + a * (x[i] - out[i - 1])
    return out


def true_range(h: np.ndarray, l: np.ndarray, c: np.ndarray) -> np.ndarray:
    pc = np.concatenate([[np.nan], c[:-1]])
    tr = np.maximum.reduce([h - l, np.abs(h - pc), np.abs(l - pc)])
    tr[0] = h[0] - l[0]
    return tr


def _shift(a: np.ndarray, k: int = 1, fill=np.nan) -> np.ndarray:
    out = np.full(len(a), fill, dtype=a.dtype if not np.isnan(fill) else float)
    if k > 0:
        out[k:] = a[:-k]
    return out


# ------------------------------------------------------------------- indicator
def zlt(df: pd.DataFrame, length: int, mult: float) -> dict:
    c = df["close"].to_numpy(float)
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    n = len(c)

    lag = (length - 1) // 2
    c_lag = np.concatenate([np.full(lag, np.nan), c[:-lag]]) if lag > 0 else c
    zl = ema(c + (c - c_lag), length)

    atr = rma(true_range(h, l, c), length)
    hi = pd.Series(atr).rolling(3 * length, min_periods=1).max().to_numpy(dtype=float, copy=True)
    hi[: 3 * length - 1] = np.nan
    vol = hi * mult

    upper, lower = zl + vol, zl - vol
    cp, up_p, lo_p = _shift(c), _shift(upper), _shift(lower)

    trend = np.zeros(n, dtype=np.int8)
    t = 0
    for i in range(1, n):
        if c[i] > upper[i] and cp[i] <= up_p[i]:
            t = 1
        if c[i] < lower[i] and cp[i] >= lo_p[i]:
            t = -1
        trend[i] = t

    tp = _shift(trend.astype(float), fill=0.0)
    zp = _shift(zl)
    flip_up = (trend == 1) & (tp <= 0)
    flip_dn = (trend == -1) & (tp >= 0)
    entry_long = (c > zl) & (cp <= zp) & (trend == 1) & (tp == 1)
    entry_short = (c < zl) & (cp >= zp) & (trend == -1) & (tp == -1)

    return dict(zlema=zl, vol=vol, upper=upper, lower=lower, trend=trend,
                flip_up=flip_up, flip_dn=flip_dn,
                entry_long=entry_long, entry_short=entry_short)


def signals(df: pd.DataFrame, params: dict) -> pd.DataFrame:
    ind = zlt(df, int(params.get("length", 70)), float(params.get("mult", 1.2)))
    return pd.DataFrame(ind, index=df.index)


# -------------------------------------------------------------------- backtest
def backtest(df: pd.DataFrame, sig: pd.DataFrame, params: dict,
             fee: float, slippage: float) -> tuple:
    o = df["open"].to_numpy(float)
    c = df["close"].to_numpy(float)
    idx = df.index
    n = len(df)
    fu, fd = sig["flip_up"].to_numpy(), sig["flip_dn"].to_numpy()
    el, es = sig["entry_long"].to_numpy(), sig["entry_short"].to_numpy()
    mode = params.get("mode", "trend")
    leverage = float(params.get("leverage", 1.0))

    eq = INIT
    pos, qty, entry, ent_i, ent_fee, eq_pre = 0, 0.0, 0.0, 0, 0.0, 0.0
    target = 0
    equity = np.full(n, np.nan)
    rows = []

    for i in range(n + 1):
        last = i == n
        if last:
            target = 0
        if target != pos:
            raw = c[-1] if last else o[i]
            if pos:
                px = raw * (1 - slippage * pos)
                fee_i = fee * qty * px
                gross = pos * qty * (px - entry)
                eq += gross - fee_i
                net = gross - fee_i - ent_fee
                rows.append(dict(entry_i=int(ent_i), exit_i=int(min(i, n - 1)),
                                 side="long" if pos > 0 else "short",
                                 entry_px=float(entry), exit_px=float(px),
                                 bars=int(i - ent_i), net_pnl=float(net),
                                 ret=float(net / eq_pre) if eq_pre else 0.0))
                pos = 0
            if target:
                px = raw * (1 + slippage * target)
                eq_pre = eq
                qty = eq * leverage / px
                ent_fee = fee * qty * px
                eq -= ent_fee
                pos, entry, ent_i = target, px, i
        if last:
            equity[-1] = eq
            break
        equity[i] = eq + pos * qty * (c[i] - entry) if pos else eq
        if equity[i] <= 0:
            equity[i:] = 0.0
            break

        if mode == "trend":
            if fu[i]:
                target = 1
            elif fd[i]:
                target = -1
        else:
            if fu[i] and target == -1:
                target = 0
            elif fd[i] and target == 1:
                target = 0
            if el[i]:
                target = 1
            elif es[i]:
                target = -1

    cols = ["entry_i", "exit_i", "side", "entry_px", "exit_px", "bars",
            "net_pnl", "ret"]
    return pd.Series(equity, index=idx, name="equity"), pd.DataFrame(rows, columns=cols)


def compute_stats(equity: pd.Series, trades: pd.DataFrame) -> dict:
    eq = equity.to_numpy()
    step = equity.index.to_series().diff().median()
    bpy = pd.Timedelta(days=365) / step if step else np.nan
    r = np.diff(eq) / np.where(eq[:-1] != 0, eq[:-1], np.nan)
    r = r[np.isfinite(r)]
    sd = r.std(ddof=1) if len(r) > 1 else 0.0
    years = (equity.index[-1] - equity.index[0]) / pd.Timedelta(days=365.25)
    with np.errstate(over="ignore", invalid="ignore"):
        s = dict(
        total_return=eq[-1] / eq[0] - 1,
        cagr=(np.power(eq[-1] / eq[0], 1 / years) - 1
              if years > 0 and 0 < eq[-1] and np.isfinite(eq[-1] / eq[0])
              else np.nan),
        sharpe=r.mean() / sd * np.sqrt(bpy) if sd > 0 else np.nan,
        max_drawdown=(eq / np.maximum.accumulate(eq) - 1).min(),
        trades=len(trades),
    )
    if len(trades):
        w = trades["net_pnl"] > 0
        gl = -trades.loc[~w, "net_pnl"].sum()
        s.update(
            win_rate=w.mean(),
            profit_factor=trades.loc[w, "net_pnl"].sum() / gl if gl > 0 else np.inf,
            avg_trade_ret=trades["ret"].mean(),
            avg_bars_held=trades["bars"].mean(),
            exposure=trades["bars"].sum() / len(equity),
            long_trades=int((trades["side"] == "long").sum()),
            short_trades=int((trades["side"] == "short").sum()),
        )
    return s


# ------------------------------------------------------------- harness adapter
def run_symbol(paths, params: dict):
    p = dict(params)
    if p.get("mtf"):
        raise ValueError("zlt adapter does not port the MTF filter; mtf must be empty")
    df = pd.concat([pd.read_csv(x) for x in paths], ignore_index=True)
    df.columns = [str(x).strip().lower() for x in df.columns]
    df["open_ts"] = pd.to_datetime(df["open_ts"], unit="ms", utc=True)
    df = df.drop_duplicates("open_ts").sort_values("open_ts").reset_index(drop=True)
    df = df.set_index("open_ts")
    sig = signals(df, p)

    mode = p.get("mode", "trend")
    length = int(p.get("length", 70))
    mult = float(p.get("mult", 1.2))
    leverage = float(p.get("leverage", 1.0))

    rows, m = [], {}
    for cost_name, cc in COSTS.items():
        equity, trades = backtest(df, sig, p, cc["fee"], cc["slip"])
        st = compute_stats(equity, trades)
        ret = float(st["total_return"])
        gp = trades.loc[trades["net_pnl"] > 0, "net_pnl"].sum()
        gl = -trades.loc[trades["net_pnl"] <= 0, "net_pnl"].sum()
        mdd = float(st["max_drawdown"])
        rows.append(dict(id=f"{cost_name}", kind="cost", cost=cost_name,
                         mode=mode, length=length, mult=mult, leverage=leverage,
                         net_pct=100 * ret, pf=float(st["profit_factor"]),
                         n=int(st["trades"]), maxDD_pct=100 * mdd,
                         win_rate=float(st.get("win_rate", np.nan)),
                         sharpe=float(st["sharpe"]),
                         exposure=float(st.get("exposure", 0.0))))
        if cost_name == "source":
            m.update(return_pct=100 * ret, profit_factor=float(st["profit_factor"]),
                     n_trades=int(st["trades"]),
                     win_rate=100 * float(st.get("win_rate", np.nan)),
                     max_dd_pct=100 * mdd, sharpe=float(st["sharpe"]),
                     cagr_pct=100 * float(st["cagr"]) if np.isfinite(st["cagr"]) else np.nan,
                     exposure=float(st.get("exposure", 0.0)),
                     avg_bars_held=float(st.get("avg_bars_held", np.nan)),
                     long_trades=int(st.get("long_trades", 0)),
                     short_trades=int(st.get("short_trades", 0)),
                     expectancy_per_trade=float(trades["net_pnl"].mean()) if len(trades) else 0.0)
        if cost_name == "repo":
            m.update(ret_repo_pct=100 * ret, pf_repo=float(st["profit_factor"]),
                     n_repo=int(st["trades"]))
        if cost_name == "zero":
            m["ret_zero_pct"] = 100 * ret
            m["pf_zero"] = float(st["profit_factor"])
            m["drag_pp"] = m["ret_zero_pct"] - m.get("return_pct", 0.0)
    m["cost_bp_roundtrip"] = 12.0
    m["fill_model"] = "signal close -> next open, fee+slip per side, force close at last close"
    m["mode"] = mode
    m["length"] = length
    m["mult"] = mult
    m["leverage"] = leverage
    m["warmup_bars"] = 3 * length - 1
    prov = {"adapter": "zlt", "engine_version": ENGINE_VERSION}
    return m, prov, rows


# ---------------------------------------------------------------- known answers
def _bars(closes, h_off=50.0, l_off=50.0):
    t0 = 1_600_000_000_000
    return pd.DataFrame(
        [(cl, cl + h_off, cl - l_off, cl, 1.0)
         for i, cl in enumerate(closes)],
        columns=["open", "high", "low", "close", "volume"],
        index=pd.to_datetime([t0 + i * 3_600_000 for i in range(len(closes))],
                             unit="ms", utc=True))


FLAT_RAMP_CASE = [100.0] * 15 + [104, 108, 112, 116, 120, 116, 112, 108]


def _sig_from_arrays(n, fu=(), fd=(), el=(), es=()):
    idx = pd.to_datetime([1_600_000_000_000 + i * 3_600_000 for i in range(n)],
                         unit="ms", utc=True)
    mk = lambda sel: pd.Series(np.isin(np.arange(n), list(sel)), index=idx)
    return pd.DataFrame(dict(flip_up=mk(fu), flip_dn=mk(fd),
                             entry_long=mk(el), entry_short=mk(es)), index=idx)


def _known_answers() -> list:
    cases = []

    # 1. ema: alpha=0.5 for n=3, first-value seed
    e = ema(np.array([1.0, 2.0, 3.0, 4.0]), 3)
    cases.append(("ema literal", list(e), [1.0, 1.5, 2.25, 3.125]))

    # 2. rma: SMA seed at n-1 then Wilder
    r = rma(np.array([2.0, 4.0, 6.0, 8.0, 10.0]), 3)
    cases.append(("rma literal", list(r[2:]), [4.0, 16 / 3, 62 / 9]))

    # 3. true_range: first bar high-low, then max(h-l, |h-pc|, |l-pc|)
    tr = true_range(np.array([11.0, 12.0]), np.array([9.0, 10.0]),
                    np.array([10.0, 11.0]))
    cases.append(("true_range", list(tr), [2.0, 2.0]))

    # 4. warm-up: constant TR=100 bars (h/l offsets 50), length=5, mult=0.01
    #    -> vol nan for i<14 (3*length-1), exactly 1.0 after; no signal at all
    df = _bars([100.0] * 20)
    ind = zlt(df, 5, 0.01)
    ok = (np.all(np.isnan(ind["vol"][:14])) and np.all(ind["vol"][14:] == 1.0)
          and np.all(ind["trend"] == 0) and not ind["flip_up"].any()
          and not ind["flip_dn"].any())
    cases.append(("warmup mask + flat no-signal", bool(ok), True))

    # 5. zlema checkpoints on the flat-then-ramp case (hand-computed fractions,
    #    alpha=1/3, x[i]=2c[i]-c[i-2], flat 100 seed)
    df = _bars(FLAT_RAMP_CASE)
    ind = zlt(df, 5, 0.01)
    zl_expect = {14: 100.0, 15: 924 / 9, 16: 964 / 9, 19: 29096 / 243,
                 20: 86380 / 729}
    ok = all(abs(ind["zlema"][i] - v) < 1e-9 for i, v in zl_expect.items())
    cases.append(("zlema checkpoints", bool(ok), True))

    # 6. flips: crossover fires at bar 15 (c=104 > zlema 102.667 + 1), never
    #    before; crossunder at bar 20 (c=116 < zlema 118.491 - 1); sticky trend
    ok = (list(np.flatnonzero(ind["flip_up"])) == [15]
          and list(np.flatnonzero(ind["flip_dn"])) == [20]
          and list(ind["trend"][15:20]) == [1] * 5
          and list(ind["trend"][20:]) == [-1] * 3
          and np.all(ind["trend"][:15] == 0))
    cases.append(("flip bars 15/20 + sticky trend", bool(ok), True))

    # 7. trend mode, zero cost: SAR -> long at o[16]=108, short at o[21]=112,
    #    force close at c[22]=108; both legs win (long 108->112, short 112->108)
    #    -> final equity 10000*(1+4/108)*(1+4/112)
    eq, trades = backtest(df, pd.DataFrame(ind, index=df.index),
                          dict(mode="trend"), 0.0, 0.0)
    t = trades.to_dict("records")
    ok = (len(t) == 2 and t[0]["side"] == "long" and t[1]["side"] == "short"
          and abs(t[0]["entry_px"] - 108) < 1e-9 and abs(t[0]["exit_px"] - 112) < 1e-9
          and abs(t[1]["entry_px"] - 112) < 1e-9 and abs(t[1]["exit_px"] - 108) < 1e-9
          and abs(t[0]["net_pnl"] - 10000 * 4 / 108) < 1e-9
          and abs(t[1]["net_pnl"] - (10000 + 10000 * 4 / 108) * 4 / 112) < 1e-9
          and abs(eq.iloc[-1] - 10740.74074074074) < 1e-9
          and abs(t[0]["ret"] - 4 / 108) < 1e-12 and abs(t[1]["ret"] - 4 / 112) < 1e-12)
    cases.append(("trend mode SAR zero-cost round trip", bool(ok), True))

    # 8. trend mode, fee=1% per side, slip=0 (hand-computed):
    #    ent_fee = 1% of notional; net1 = 500/3, net2 = 4575/28,
    #    final equity = 10000 + net1 + net2
    eq, trades = backtest(df, pd.DataFrame(ind, index=df.index),
                          dict(mode="trend"), 0.01, 0.0)
    t = trades.to_dict("records")
    ok = (len(t) == 2
          and abs(t[0]["net_pnl"] - 500 / 3) < 1e-9
          and abs(t[1]["net_pnl"] - 4575 / 28) < 1e-9
          and abs(eq.iloc[-1] - (10000 + 500 / 3 + 4575 / 28)) < 1e-9)
    cases.append(("trend mode fee arithmetic", bool(ok), True))

    # 9. entry mode, direct signals: short at o[2], fu while short -> FLAT at
    #    o[5] (no reverse), el at bar 7 -> long at o[8], force close at last
    #    close; zero cost
    closes = [100.0] * 8 + [102, 104, 106, 104]
    df2 = _bars(closes)
    sig2 = _sig_from_arrays(len(closes), fu=[4], el=[7], es=[1])
    eq, trades = backtest(df2, sig2, dict(mode="entry"), 0.0, 0.0)
    t = trades.to_dict("records")
    ok = (len(t) == 2 and t[0]["side"] == "short" and t[1]["side"] == "long"
          and abs(t[0]["net_pnl"]) < 1e-9 and t[0]["exit_i"] == 5
          and t[1]["entry_i"] == 8 and t[1]["exit_i"] == 11
          and abs(eq.iloc[-1] - 10196.078431372549) < 1e-9)
    cases.append(("entry mode: flip closes, entry re-enters", bool(ok), True))

    # 10. ruin: leverage 10, 12% adverse move -> equity <= 0 -> zeroed, no
    #     close row, loop stops
    closes = [100.0, 100.0, 88.0, 87.0]
    df3 = _bars(closes)
    sig3 = _sig_from_arrays(len(closes), fu=[0])
    eq, trades = backtest(df3, sig3, dict(mode="trend", leverage=10.0), 0.0, 0.0)
    ok = (len(trades) == 0 and eq.iloc[0] == 10000.0 and eq.iloc[1] == 10000.0
          and np.all(eq.iloc[2:].to_numpy() == 0.0))
    cases.append(("ruin zeroes equity and stops", bool(ok), True))

    # 11. engine-level: run_symbol on a temp CSV, source costs headline present
    import os
    import tempfile
    tmp = tempfile.NamedTemporaryFile("w", suffix=".csv", delete=False)
    out = df.reset_index()
    out.insert(0, "open_ts", (out["index"].astype("int64") // 10 ** 6))
    out[["open_ts", "open", "high", "low", "close"]].to_csv(tmp, index=False)
    tmp.close()
    try:
        m, prov, tabs = run_symbol([tmp.name], dict(mode="trend", length=5,
                                                    mult=0.01))
        ok = (prov["adapter"] == "zlt"
              and m["n_trades"] == 2 and m["cost_bp_roundtrip"] == 12.0
              and len(tabs) == 3
              and {r["id"] for r in tabs} == {"source", "repo", "zero"})
    finally:
        os.unlink(tmp.name)
    cases.append(("run_symbol harness contract", bool(ok), True))

    return cases


def _selftest() -> int:
    fails = 0
    for name, got, expect in _known_answers():
        if isinstance(expect, list) and isinstance(got, list):
            ok = len(got) == len(expect) and all(
                (abs(a - b) < 1e-9 if isinstance(b, float) else a == b)
                for a, b in zip(got, expect))
            detail = f"got={got}"
        else:
            ok = got == expect
            detail = f"got={got}"
        print(f"{'PASS' if ok else 'FAIL'} {name} {'' if ok else detail}")
        fails += not ok
    print(f"\n{len(_known_answers())} known answers, {fails} FAIL")
    return 1 if fails else 0


if __name__ == "__main__":
    raise SystemExit(_selftest())
