#!/usr/bin/env python3
"""
Klinger + Double EMA strategy (FINGRAD infographic) -- single file, backtest-ready.

Rules (from the image)
  LONG  entry : EMA(5) crosses above EMA(20)  AND  Klinger crosses above its Signal
  LONG  exit  : EMA(5) crosses below EMA(20)  OR   Klinger crosses below its Signal
  SHORT entry : EMA(5) crosses below EMA(20)  AND  Klinger crosses below its Signal
  SHORT exit  : EMA(5) crosses above EMA(20)  OR   Klinger crosses above its Signal

Interpretation choices (all switchable via Params / CLI)
  * The two crosses rarely land on the same bar, so entry requires both crosses within
    `confirm_window` bars (0 = strict same-bar) and both states still aligned. Edge-triggered.
  * Exit is "any" (either cross) by default; "all" waits for both states to flip.
  * Opposite entry while in a position = reverse.
  * Klinger = TradingView built-in (sv = +/-volume by hlc3 change). "classic" = original
    Klinger volume-force with cumulative measurement.

Execution: signals on bar close, fills at NEXT bar open (no lookahead). Per-fill fee+slippage.
Optional ATR stop (intrabar, gap-aware). Optional per-bar `funding` column (rate already
aligned to bars, charged on notional: longs pay when positive).

Usage
  python klinger_ema_strategy.py --data BTCUSDT_1h.csv
  python klinger_ema_strategy.py --data X.parquet --confirm-window 0 --no-allow-short --sl-atr 2
  python klinger_ema_strategy.py --selftest

Drop-in for another engine: `generate_signals(df, Params())` -> DataFrame with
enter_long / enter_short / exit_long / exit_short (bool, evaluated at bar close) + indicators.
"""
from __future__ import annotations

import argparse
import sys
from dataclasses import dataclass, fields
from typing import Optional

import numpy as np
import pandas as pd


# ----------------------------------------------------------------------------- params
@dataclass
class Params:
    # indicators
    ema_fast: int = 5
    ema_slow: int = 20
    kvo_fast: int = 34
    kvo_slow: int = 55
    kvo_signal: int = 13
    kvo_mode: str = "tv"          # "tv" | "classic"
    # rules
    confirm_window: int = 3       # entry: both crosses within N bars (0 = same bar)
    exit_mode: str = "any"        # "any" | "all"
    allow_long: bool = True
    allow_short: bool = True
    # risk / costs
    sl_atr: Optional[float] = None
    atr_len: int = 14
    fee_bps: float = 5.0          # per fill
    slip_bps: float = 1.0         # per fill, adverse  (5+1 bps x2 fills = 12 bps round trip)
    warmup: int = 200             # bars ignored while indicators settle


# ----------------------------------------------------------------------------- indicators
def ema(s: pd.Series, n: int) -> pd.Series:
    return s.ewm(span=n, adjust=False).mean()


def atr(df: pd.DataFrame, n: int) -> pd.Series:
    pc = df["close"].shift(1)
    tr = pd.concat(
        [df["high"] - df["low"], (df["high"] - pc).abs(), (df["low"] - pc).abs()], axis=1
    ).max(axis=1)
    return tr.ewm(alpha=1.0 / n, adjust=False).mean()


def klinger(df: pd.DataFrame, p: Params) -> tuple[pd.Series, pd.Series]:
    h, l, c, v = df["high"], df["low"], df["close"], df["volume"]
    hlc3 = (h + l + c) / 3.0
    if p.kvo_mode == "tv":
        vf = pd.Series(np.where(hlc3.diff() >= 0, v, -v), index=df.index)
    elif p.kvo_mode == "classic":
        trend = np.where(hlc3 > hlc3.shift(1), 1.0, -1.0)
        dm = (h - l).to_numpy(float)
        cm = np.empty(len(df))
        cm[0] = dm[0]
        for i in range(1, len(df)):
            cm[i] = cm[i - 1] + dm[i] if trend[i] == trend[i - 1] else dm[i - 1] + dm[i]
        ratio = np.divide(2.0 * dm, cm, out=np.zeros_like(dm), where=cm > 0)
        vf = pd.Series(v.to_numpy(float) * np.abs(ratio - 1.0) * trend * 100.0, index=df.index)
    else:
        raise ValueError(f"kvo_mode must be 'tv' or 'classic', got {p.kvo_mode!r}")
    ko = ema(vf, p.kvo_fast) - ema(vf, p.kvo_slow)
    return ko, ema(ko, p.kvo_signal)


# ----------------------------------------------------------------------------- signals
def _cross_up(a: pd.Series, b: pd.Series) -> pd.Series:
    return (a > b) & (a.shift(1) <= b.shift(1))


def _cross_dn(a: pd.Series, b: pd.Series) -> pd.Series:
    return (a < b) & (a.shift(1) >= b.shift(1))


def _within(x: pd.Series, n: int) -> pd.Series:
    return x.astype(float).rolling(n + 1, min_periods=1).max() > 0


def _edge(x: pd.Series) -> pd.Series:
    return x & ~x.shift(1, fill_value=False)


def generate_signals(df: pd.DataFrame, p: Params) -> pd.DataFrame:
    ef, es = ema(df["close"], p.ema_fast), ema(df["close"], p.ema_slow)
    ko, sg = klinger(df, p)

    e_up, e_dn = _cross_up(ef, es), _cross_dn(ef, es)
    k_up, k_dn = _cross_up(ko, sg), _cross_dn(ko, sg)
    bull = (ef > es) & (ko > sg)
    bear = (ef < es) & (ko < sg)

    n = p.confirm_window
    enter_long = _edge(_within(e_up, n) & _within(k_up, n) & bull)
    enter_short = _edge(_within(e_dn, n) & _within(k_dn, n) & bear)

    if p.exit_mode == "any":
        exit_long, exit_short = e_dn | k_dn, e_up | k_up
    elif p.exit_mode == "all":
        exit_long, exit_short = _edge(bear), _edge(bull)
    else:
        raise ValueError(f"exit_mode must be 'any' or 'all', got {p.exit_mode!r}")

    out = pd.DataFrame(
        {
            "enter_long": enter_long, "enter_short": enter_short,
            "exit_long": exit_long, "exit_short": exit_short,
            "ema_fast": ef, "ema_slow": es, "ko": ko, "ko_signal": sg,
            "atr": atr(df, p.atr_len),
        },
        index=df.index,
    )
    flags = ["enter_long", "enter_short", "exit_long", "exit_short"]
    out.loc[out.index[: p.warmup], flags] = False
    return out


# ----------------------------------------------------------------------------- backtest
@dataclass
class Result:
    equity: pd.Series
    bar_ret: pd.Series
    pos: pd.Series
    trades: pd.DataFrame


def backtest(df: pd.DataFrame, sig: pd.DataFrame, p: Params) -> Result:
    n = len(df)
    idx = df.index
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    fund = df["funding"].to_numpy(float) if "funding" in df.columns else np.zeros(n)
    el = sig["enter_long"].to_numpy(bool) & p.allow_long
    es = sig["enter_short"].to_numpy(bool) & p.allow_short
    xl = sig["exit_long"].to_numpy(bool)
    xs = sig["exit_short"].to_numpy(bool)
    atr_ = sig["atr"].to_numpy(float)
    fee, slip = p.fee_bps / 1e4, p.slip_bps / 1e4
    use_stop = p.sl_atr is not None and p.sl_atr > 0

    eq = 1.0
    equity = np.empty(n)
    pos_arr = np.zeros(n, dtype=int)
    pos, mark, stop = 0, 0.0, np.nan
    cur: dict = {}
    trades: list[dict] = []

    def close_trade(i: int, px: float, reason: str) -> None:
        nonlocal eq
        eq *= 1.0 + pos * (px / mark - 1.0)
        eq *= 1.0 - fee
        trades.append(
            {
                "entry_time": idx[cur["i"]], "exit_time": idx[i],
                "side": "long" if pos == 1 else "short",
                "entry_px": cur["px"], "exit_px": px,
                "bars": i - cur["i"], "reason": reason,
                "ret": eq / cur["eq0"] - 1.0,
            }
        )

    for i in range(n):
        # 1) act at this bar's open on last bar's close signals
        if i > 0:
            want = pos
            if pos == 1 and (xl[i - 1] or es[i - 1]):
                want = 0
            elif pos == -1 and (xs[i - 1] or el[i - 1]):
                want = 0
            if want == 0:
                if el[i - 1]:
                    want = 1
                elif es[i - 1]:
                    want = -1
            if want != pos:
                if pos != 0:
                    close_trade(i, o[i] * (1.0 - pos * slip), "signal")
                    pos = 0
                if want != 0:
                    px = o[i] * (1.0 + want * slip)
                    cur = {"i": i, "px": px, "eq0": eq}
                    eq *= 1.0 - fee
                    pos, mark = want, px
                    a = atr_[i - 1]
                    stop = px - want * p.sl_atr * a if (use_stop and np.isfinite(a)) else np.nan

        # 2) funding on held notional
        if pos != 0:
            eq *= 1.0 - pos * fund[i]

        # 3) intrabar stop (gap-aware)
        if pos != 0 and np.isfinite(stop):
            hit = l[i] <= stop if pos == 1 else h[i] >= stop
            if hit:
                raw = min(stop, o[i]) if pos == 1 else max(stop, o[i])
                close_trade(i, raw * (1.0 - pos * slip), "stop")
                pos = 0

        # 4) mark to close
        if pos != 0:
            eq *= 1.0 + pos * (c[i] / mark - 1.0)
            mark = c[i]

        equity[i] = eq
        pos_arr[i] = pos

    if pos != 0:  # liquidate at final close
        close_trade(n - 1, c[-1] * (1.0 - pos * slip), "eod")
        equity[-1] = eq
        pos = 0

    eq_s = pd.Series(equity, index=idx, name="equity")
    bar_ret = eq_s.pct_change()
    bar_ret.iloc[0] = eq_s.iloc[0] - 1.0
    cols = ["entry_time", "exit_time", "side", "entry_px", "exit_px", "bars", "reason", "ret"]
    return Result(eq_s, bar_ret, pd.Series(pos_arr, index=idx, name="pos"), pd.DataFrame(trades, columns=cols))


# ----------------------------------------------------------------------------- metrics
def _periods_per_year(index: pd.DatetimeIndex) -> float:
    dt = float(np.median(np.diff(index.values).astype("timedelta64[s]").astype(float)))
    return 365.25 * 86400.0 / dt


def _boot_lb(r: np.ndarray, q: float = 5.0, B: int = 2000) -> float:
    rng = np.random.default_rng(0)
    return float(np.percentile(rng.choice(r, size=(B, len(r))).mean(axis=1), q))


def perf(bar_ret: pd.Series, trades: pd.DataFrame, pos: pd.Series, ppy: float) -> dict:
    eq = (1.0 + bar_ret).cumprod()
    yrs = len(bar_ret) / ppy
    end = float(eq.iloc[-1])
    sd = float(bar_ret.std())
    out = {
        "return_%": (end - 1.0) * 100,
        "cagr_%": (end ** (1.0 / yrs) - 1.0) * 100 if yrs > 0 and end > 0 else np.nan,
        "sharpe": float(bar_ret.mean() / sd * np.sqrt(ppy)) if sd > 0 else np.nan,
        "maxdd_%": float((eq / eq.cummax() - 1.0).min() * 100),
        "exposure_%": float((pos != 0).mean() * 100),
        "trades": int(len(trades)),
    }
    if len(trades):
        r = trades["ret"].to_numpy(float)
        w, lo = r[r > 0], r[r <= 0]
        out.update(
            {
                "win_%": len(w) / len(r) * 100,
                "profit_factor": (w.sum() / abs(lo.sum())) if lo.sum() != 0 else np.inf,
                "expectancy_bps": r.mean() * 1e4,
                "expectancy_LB5_bps": _boot_lb(r) * 1e4,
                "avg_bars_held": float(trades["bars"].mean()),
            }
        )
    return out


def report(df: pd.DataFrame, res: Result, split: float) -> pd.DataFrame:
    ppy = _periods_per_year(df.index)
    k = int(len(df) * split)
    cut = df.index[k]
    t = res.trades
    parts = {
        "FULL": (slice(None), t),
        "IS": (slice(0, k), t[t["entry_time"] < cut]),
        "OOS": (slice(k, None), t[t["entry_time"] >= cut]),
    }
    cols = {}
    for name, (sl, tt) in parts.items():
        cols[name] = perf(res.bar_ret.iloc[sl], tt, res.pos.iloc[sl], ppy)
    return pd.DataFrame(cols)


# ----------------------------------------------------------------------------- data
def load_ohlcv(path: str) -> pd.DataFrame:
    df = pd.read_parquet(path) if path.lower().endswith((".parquet", ".pq")) else pd.read_csv(path)
    df.columns = [str(c).strip().lower() for c in df.columns]
    tcol = next((c for c in ("timestamp", "open_time", "time", "datetime", "date") if c in df.columns), None)
    if tcol is not None:
        t = df[tcol]
        if pd.api.types.is_numeric_dtype(t):
            t = pd.to_datetime(t, unit="ms" if t.max() > 1e11 else "s")
        else:
            t = pd.to_datetime(t)
        df = df.set_index(t).drop(columns=[tcol])
    elif not isinstance(df.index, pd.DatetimeIndex):
        raise ValueError("no timestamp column found (timestamp/open_time/time/datetime/date)")
    need = ["open", "high", "low", "close", "volume"]
    miss = [c for c in need if c not in df.columns]
    if miss:
        raise ValueError(f"missing columns: {miss}")
    df = df[~df.index.duplicated()].sort_index()
    keep = need + (["funding"] if "funding" in df.columns else [])
    return df[keep].astype(float).dropna(subset=need)


# ----------------------------------------------------------------------------- selftest
def synth(n: int = 24000, seed: int = 7) -> pd.DataFrame:
    """Regime-switching random walk with volume tied to |ret|. For mechanics checks only."""
    rng = np.random.default_rng(seed)
    state = np.zeros(n)
    s = 0
    for i in range(n):
        if rng.random() > 0.995:
            s = rng.choice([-1, 0, 1])
        state[i] = s
    ret = state * 0.0003 + 0.006 * rng.standard_normal(n)
    close = 100.0 * np.exp(np.cumsum(ret))
    open_ = np.r_[100.0, close[:-1]]
    high = np.maximum(open_, close) * (1 + np.abs(rng.standard_normal(n)) * 0.002)
    low = np.minimum(open_, close) * (1 - np.abs(rng.standard_normal(n)) * 0.002)
    vol = 1000.0 * np.exp(0.3 * rng.standard_normal(n)) * (1 + 25 * np.abs(ret))
    idx = pd.date_range("2022-01-01", periods=n, freq="1h")
    return pd.DataFrame({"open": open_, "high": high, "low": low, "close": close, "volume": vol}, index=idx)


def selftest() -> pd.DataFrame:
    df = synth()
    p = Params()

    # 1) KVO vs independent recursion
    m = 600
    ko, sg = klinger(df.iloc[:m], p)
    hlc3 = ((df["high"] + df["low"] + df["close"]) / 3).iloc[:m].to_numpy()
    v = df["volume"].iloc[:m].to_numpy()
    sv = np.where(np.r_[False, np.diff(hlc3) >= 0], v, -v)

    def rec(x: np.ndarray, k: int) -> np.ndarray:
        a, o = 2.0 / (k + 1), np.empty_like(x)
        o[0] = x[0]
        for j in range(1, len(x)):
            o[j] = a * x[j] + (1 - a) * o[j - 1]
        return o

    ref = rec(sv, 34) - rec(sv, 55)
    assert np.allclose(ko.to_numpy(), ref), "KVO mismatch"
    assert np.allclose(sg.to_numpy(), rec(ref, 13)), "KVO signal mismatch"
    print("ok  KVO matches independent recursion")

    # 2) no lookahead + signals actually fire
    full = generate_signals(df, p)
    cut = generate_signals(df.iloc[:15000], p)
    pd.testing.assert_frame_equal(full.iloc[:15000], cut)
    assert full["enter_long"].sum() > 20 and full["enter_short"].sum() > 20
    print(f"ok  no lookahead; entries long={int(full['enter_long'].sum())} short={int(full['enter_short'].sum())}")

    # 3) accounting identity: prod(1+trade_ret) == final equity (costs, stops, shorts, modes)
    for kw in (
        {},
        {"sl_atr": 1.5},
        {"allow_short": False},
        {"confirm_window": 0},
        {"exit_mode": "all"},
        {"kvo_mode": "classic"},
    ):
        q = Params(**kw)
        s = generate_signals(df, q)
        r = backtest(df, s, q)
        assert len(r.trades) > 10, f"too few trades for {kw}"
        got = float(np.prod(1.0 + r.trades["ret"].to_numpy()))
        assert np.isclose(got, r.equity.iloc[-1], rtol=1e-9), f"identity failed for {kw}: {got} vs {r.equity.iloc[-1]}"
    print("ok  equity == prod(1 + trade returns) across configs")

    # 4) hand-built stop + timing scenario
    idx = pd.date_range("2024-01-01", periods=6, freq="1h")
    px = np.full(6, 100.0)
    d = pd.DataFrame({"open": px, "high": px, "low": px, "close": px, "volume": 1.0}, index=idx)
    d.loc[idx[3], ["low", "close"]] = [95.0, 96.0]
    s = pd.DataFrame(False, index=idx, columns=["enter_long", "enter_short", "exit_long", "exit_short"])
    s["atr"] = 2.0
    s.loc[idx[0], "enter_long"] = True
    q = Params(sl_atr=1.5, fee_bps=0, slip_bps=0, warmup=0)
    r = backtest(d, s, q)
    t = r.trades.iloc[0]
    assert len(r.trades) == 1 and t["reason"] == "stop"
    assert t["entry_time"] == idx[1], "entry must fill at the NEXT bar open"
    assert np.isclose(t["exit_px"], 97.0) and np.isclose(t["ret"], -0.03)
    print("ok  next-open fill and ATR stop fill exact")

    return report(df, backtest(df, full, p), 0.7)


# ----------------------------------------------------------------------------- cli
def _build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(description="Klinger + Double EMA strategy backtest")
    ap.add_argument("--data", help="CSV/parquet with timestamp,open,high,low,close,volume[,funding]")
    ap.add_argument("--split", type=float, default=0.7, help="IS fraction for the IS/OOS report")
    ap.add_argument("--out", help="write trades CSV here")
    ap.add_argument("--selftest", action="store_true")
    defaults = Params()
    for f in fields(Params):
        flag, d = "--" + f.name.replace("_", "-"), getattr(defaults, f.name)
        if isinstance(d, bool):
            ap.add_argument(flag, action=argparse.BooleanOptionalAction, default=d)
        elif d is None:
            ap.add_argument(flag, type=float, default=None)
        else:
            ap.add_argument(flag, type=type(d), default=d)
    return ap


def _show(tbl: pd.DataFrame) -> None:
    print(tbl.to_string(float_format=lambda x: f"{x:,.2f}"))


def main(argv=None) -> int:
    ap = _build_parser()
    a = ap.parse_args(argv)
    if a.selftest:
        tbl = selftest()
        print("\nselftest passed. Demo on SYNTHETIC data (mechanics only, not evidence of edge):")
        _show(tbl)
        return 0
    if not a.data:
        ap.print_help()
        return 1

    p = Params(**{f.name: getattr(a, f.name) for f in fields(Params)})
    df = load_ohlcv(a.data)
    sig = generate_signals(df, p)
    res = backtest(df, sig, p)
    print(f"{a.data}: {len(df):,} bars  {df.index[0]} -> {df.index[-1]}")
    print(f"params: {p}")
    print(f"buy&hold: {(df['close'].iloc[-1] / df['close'].iloc[0] - 1) * 100:,.1f}%\n")
    _show(report(df, res, a.split))
    if a.out:
        res.trades.to_csv(a.out, index=False)
        print(f"\ntrades -> {a.out}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
