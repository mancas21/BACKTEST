#!/usr/bin/env python
"""backtest.py -- bars in, verdict out. One file, no harness.

    python backtest.py run ema_cross BTCUSDT 1h --params fast=20,slow=100
    python backtest.py screen --strategies all --symbols BTCUSDT,ETHUSDT --tfs 1h,4h
    python backtest.py list
    python backtest.py history

WHAT IT DOES
  * loads one kline file from data/ and, for a perp, its funding file;
  * runs ONE strategy function (see strategies.py) through ONE simulator;
  * judges it with ONE fixed battery, the same for every strategy;
  * saves everything (metrics + every trade) to runs/<name>_<key>.json.
  The key is a hash of the code, the parameters and the data file, so the
  same command a second time returns the saved file instead of recomputing.

THE RULES OF THE SIMULATOR (declared once, identical for every strategy)
  signal on the close of bar s  ->  fill at the OPEN of bar s+1
  one position at a time, one trade per signal episode (after a stop the
      strategy must go flat before it can enter again)
  stop and target are intrabar; if one bar touches both, the STOP fills first
  a bar that opens beyond the stop fills at the open (a bad gap is a bad fill)
  a position still open at the end of the data is closed at the last close
  costs: fee + slippage per side on the traded notional (11 bps round trip)
  funding: every settlement while the position is open, at that instant's price
  size: a fraction of the current equity; never levered
  ruin: an account that would go below zero is closed at zero (no leverage, no
      debt) and nothing is traded after it

WHAT IT DOES NOT DO
  limit orders, market making, grids, several positions at once, pairs,
  portfolios, leverage, or the price path inside a bar. A strategy that needs
  one of those cannot be judged here: say so, do not fake it.
"""
from __future__ import annotations

import argparse
import hashlib
import inspect
import json
import os
import sys
import time
from datetime import datetime, timezone
from importlib.util import find_spec
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
RUNS = ROOT / "runs"
# results live in runs/<engine tag>/; editing this file starts a new folder, so
# old results never mix with new ones (`python backtest.py prune` drops the old)
ENGINE_TAG = hashlib.sha256(Path(__file__).read_bytes()).hexdigest()[:8]

# ---- the rules, in one place ------------------------------------------------
FEE_BPS = 5.0        # taker fee per side (repo standard, measured 2026-10-25)
SLIP_BPS = 0.5       # slippage per side
CASH0 = 10_000.0
MIN_TRADES = 30
MIN_PF = 1.2
MIN_GREEN_THIRDS = 2
OOS_SHARE = 0.30     # the last 30% of the data window is the out-of-sample part
MIN_OOS_TRADES = 5
BOOT_REPS = 2000
BOOT_BLOCK = 10
SEED = 7
_CHUNK = 64          # the exit search looks this many bars ahead first, then four times more each time


# =============================================================================
# 1. DATA
# =============================================================================
def tf_minutes(tf: str) -> int:
    tf = str(tf).lower()
    if tf.endswith("m"):
        return int(tf[:-1])
    if tf.endswith("h"):
        return int(tf[:-1]) * 60
    if tf.endswith("d"):
        return int(tf[:-1]) * 1440
    if tf.endswith("w"):
        return int(tf[:-1]) * 10080
    raise ValueError(f"unknown timeframe {tf!r} (use 1m 5m 1h 1d ...)")


def find_file(symbol: str, tf: str) -> Path | None:
    """Where the bars of (symbol, tf) live, in order of preference."""
    for rel in (f"binance_klines_{tf}/{symbol}_{tf}.csv",
                f"binance_klines_{tf}_taker/{symbol}_{tf}.csv",
                f"binance_klines/{symbol}_{tf}.csv",
                f"binance_klines_{tf}_ccxt/{symbol}_{tf}.csv",   # fetch_ccxt.py, only if no REST file
                f"alpaca_1d/{symbol}_1d.csv",
                f"alp_tf/{symbol}_{tf}.csv",
                f"alp_5m/{symbol}_5m.csv"):
        p = DATA / rel
        if p.is_file():
            return p
    return None


def _roll(x: np.ndarray, n: int, how: str) -> np.ndarray:
    r = pd.Series(x).rolling(int(n))
    return getattr(r, how)().to_numpy()


class Bars:
    """One kline file as numpy arrays. Bar i OPENS at ts[i] (ms, UTC)."""

    def __init__(self, symbol, tf, path, ts, o, h, l, c, v, gaps):
        self.symbol, self.tf, self.path, self.gaps = symbol, tf, path, gaps
        self.ts, self.open, self.high, self.low, self.close, self.volume = ts, o, h, l, c, v

    def __len__(self) -> int:
        return int(self.ts.size)

    # -- indicators: NaN until there is enough history ------------------------
    def sma(self, n):
        """Simple moving average of the close."""
        return _roll(self.close, n, "mean")

    def ema(self, n):
        """Exponential moving average of the close, seeded with the first close."""
        return pd.Series(self.close).ewm(span=int(n), adjust=False).mean().to_numpy()

    def stdev(self, n):
        """Rolling standard deviation of the close."""
        return _roll(self.close, n, "std")

    def rsi(self, n=14):
        """Wilder's RSI of the close."""
        d = np.diff(self.close, prepend=self.close[:1])
        up = pd.Series(np.maximum(d, 0.0)).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()
        dn = pd.Series(np.maximum(-d, 0.0)).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()
        with np.errstate(divide="ignore", invalid="ignore"):
            return 100.0 - 100.0 / (1.0 + up / dn)

    def atr(self, n=14):
        """Wilder's average true range."""
        pc = np.concatenate(([self.close[0]], self.close[:-1]))
        tr = np.maximum(self.high - self.low, np.maximum(abs(self.high - pc), abs(self.low - pc)))
        return pd.Series(tr).ewm(alpha=1.0 / n, adjust=False).mean().to_numpy()

    def highest(self, n):
        """Rolling maximum of the high over the last n bars, this one included."""
        return _roll(self.high, n, "max")

    def lowest(self, n):
        """Rolling minimum of the low over the last n bars, this one included."""
        return _roll(self.low, n, "min")

    # -- helpers ---------------------------------------------------------------
    @staticmethod
    def prev(x):
        """Yesterday's value (first bar NaN). Use it to avoid look-ahead."""
        y = np.empty(len(x), dtype=np.float64)
        y[0] = np.nan
        y[1:] = x[:-1]
        return y

    @staticmethod
    def ffill(x):
        """Carry the last valid value forward (turns events into a position)."""
        return pd.Series(x).ffill().to_numpy()


_BARS_CACHE: dict = {}


def load_bars(symbol: str, tf: str, path: Path | None = None) -> Bars:
    key = (symbol, tf, str(path))
    if key in _BARS_CACHE:
        return _BARS_CACHE[key]
    path = path or find_file(symbol, tf)
    if path is None:
        raise FileNotFoundError(
            f"no kline file for {symbol} {tf} under data/ (`python backtest.py list` shows what there is)")
    df = None
    if find_spec("pyarrow") is not None:              # about five times faster than the C parser
        df = pd.read_csv(path, usecols=["open_ts", "open", "high", "low", "close", "volume"], engine="pyarrow")
    if df is None:
        df = pd.read_csv(path, usecols=["open_ts", "open", "high", "low", "close", "volume"])
    ts = df["open_ts"].to_numpy(np.int64)
    cols = [df[k].to_numpy(np.float64) for k in ("open", "high", "low", "close", "volume")]
    if ts.size > 1 and not np.all(np.diff(ts) > 0):          # sort, keep the first of duplicates
        order = np.argsort(ts, kind="stable")
        ts = ts[order]
        cols = [x[order] for x in cols]
        keep = np.concatenate(([True], ts[1:] != ts[:-1]))
        ts, cols = ts[keep], [x[keep] for x in cols]
    o, h, l, c, v = cols
    bad = (~np.isfinite(o + h + l + c + v)) | (h < np.maximum(o, c)) | (l > np.minimum(o, c)) | (l <= 0) | (v < 0)
    if bad.any():
        raise ValueError(f"{path}: {int(bad.sum())} invalid bars (NaN, non-positive price, negative volume, or high/low not around open/close)")
    step_ms = tf_minutes(tf) * 60_000
    jump = step_ms if (tf_minutes(tf) < 1440 or is_perp(symbol, path)) else 3 * 86_400_000   # stocks: weekends are not gaps
    gaps = int(np.count_nonzero(np.diff(ts) > jump)) if ts.size > 1 else 0
    b = Bars(symbol, tf, path, ts, o, h, l, c, v, gaps)
    _BARS_CACHE[key] = b
    return b


_FUND_CACHE: dict = {}


def load_funding(symbol: str):
    """(settlement times in ms, cumulative funding rate). None = no funding file."""
    if symbol in _FUND_CACHE:
        return _FUND_CACHE[symbol]
    p = DATA / "binance_funding" / f"{symbol}_funding.json"
    out = None
    if p.is_file():
        recs = json.loads(p.read_text(encoding="utf-8"))
        ft = np.array([int(r["t"]) for r in recs], dtype=np.int64)
        fr = np.array([float(r["r"]) for r in recs], dtype=np.float64)
        order = np.argsort(ft, kind="stable")
        out = (ft[order], np.concatenate(([0.0], np.cumsum(fr[order]))))
    _FUND_CACHE[symbol] = out
    return out


def is_perp(symbol: str, path: Path) -> bool:
    return "binance" in str(path).lower()


def funding_ok(symbol: str, path: Path, fund) -> bool:
    """A perp run needs its funding file. Without it the costs are incomplete,
    so the run cannot PASS, whatever the eight checks say."""
    return not (is_perp(symbol, path) and fund is None)


# =============================================================================
# 2. SIMULATOR
# =============================================================================
def trades(b: Bars, plan: dict, risk=None) -> dict:
    """WHICH trades a plan produces: bars, side, prices and exit reason.

    None of that depends on the equity or on the costs, so it is computed once
    and reused for every cost scenario (`book` does the money).

    plan keys: pos (required), stop_dist, target_dist, stop, target, max_bars.
    """
    o, h, l, c, ts = b.open, b.high, b.low, b.close, b.ts
    n = int(ts.size)
    pos = np.asarray(plan["pos"], dtype=np.float64)
    if pos.shape != (n,):
        raise ValueError(f"pos has {pos.size} values but the data has {n} bars")
    want = np.where(pos > 0, 1, np.where(pos < 0, -1, 0)).astype(np.int64)

    # every bar where the target changes; the non-zero ones start an episode
    chg = np.flatnonzero(want[1:] != want[:-1]) + 1
    starts = chg[want[chg] != 0]
    if n and want[0] != 0:
        starts = np.concatenate(([0], starts))
    starts = starts[starts + 1 < n]
    if chg.size:
        nxt = np.searchsorted(chg, starts, side="right")
        jsig = np.where(nxt < chg.size, chg[np.minimum(nxt, chg.size - 1)], n)
    else:
        jsig = np.full(starts.size, n)

    stop, tgt = plan.get("stop"), plan.get("target")
    sd, td = plan.get("stop_dist"), plan.get("target_dist")
    mb = int(plan["max_bars"]) if plan.get("max_bars") else 0
    if mb < 0:
        raise ValueError("max_bars must be positive")
    stop_arr, tgt_arr = isinstance(stop, np.ndarray), isinstance(tgt, np.ndarray)
    sd_arr, td_arr = isinstance(sd, np.ndarray), isinstance(td, np.ndarray)
    starts_l, jsig_l, want_l = starts.tolist(), jsig.tolist(), want.tolist()

    S, E, XB, SIDE, PX, REASON = [], [], [], [], [], []
    for k in range(len(starts_l)):
        s = int(starts_l[k])
        e = s + 1                                   # the fill bar
        d = int(want_l[s])
        fill = o[e]
        dist = abs(float(sd[s] if sd_arr else sd)) if sd is not None else float("nan")
        if risk is not None and not dist > 0.0:     # sized by risk, but nothing to size against
            continue

        if stop is not None:
            sl = stop[e] if stop_arr else stop
        elif sd is not None:
            sl = fill - d * float(sd[s] if sd_arr else sd)
        else:
            sl = None
        if tgt is not None:
            tg = tgt[e] if tgt_arr else tgt
        elif td is not None:
            tg = fill + d * float(td[s] if td_arr else td)
        else:
            tg = None
        has_sl = stop is not None or (sl is not None and sl == sl)
        has_tg = tgt is not None or (tg is not None and tg == tg)

        j_cap = int(jsig_l[k])                       # first bar whose close says "leave"
        if j_cap > n - 1:
            j_cap = n - 1
        j_end = min(j_cap, e + mb - 1) if mb else j_cap   # last bar checked for a level
        long = d > 0
        s_ref, t_ref = (l, h) if long else (h, l)    # a long's stop lives at the low, a short's at the high

        jx = -1
        if has_sl or has_tg:
            j, step = e, _CHUNK                      # look nearby first, then in growing blocks
            while j <= j_end:
                z = min(j + step, j_end + 1)
                if has_sl:
                    lv = stop[j:z] if stop_arr else sl
                    m = s_ref[j:z] <= lv if long else s_ref[j:z] >= lv
                if has_tg:
                    lv = tgt[j:z] if tgt_arr else tg
                    t_ = t_ref[j:z] >= lv if long else t_ref[j:z] <= lv
                    m = (m | t_) if has_sl else t_
                w = int(m.argmax())
                if m[w]:
                    jx = j + w
                    break
                j = z
                step *= 4

        if jx >= 0:                                 # a level was touched inside bar jx
            lv = stop[jx] if stop_arr else sl
            stop_hit = bool(s_ref[jx] <= lv if long else s_ref[jx] >= lv) if has_sl else False
            if stop_hit:
                px = min(o[jx], lv) if long else max(o[jx], lv)
                reason, xb = "stop", jx
            else:
                lv = tgt[jx] if tgt_arr else tg
                px = max(o[jx], lv) if long else min(o[jx], lv)
                reason, xb = "target", jx
        elif mb and e + mb - 1 < j_cap and e + mb < n:
            xb = e + mb                             # time stop, at the open
            px, reason = o[xb], "time"
        elif j_cap < n - 1:
            xb = j_cap + 1                          # the signal said leave: out at the next open
            px, reason = o[xb], "signal"
        else:
            xb = n - 1                              # end of the data
            px, reason = c[n - 1], "eod"

        S.append(s)
        E.append(e)
        XB.append(xb)
        SIDE.append(d)
        PX.append(px)
        REASON.append(reason)

    out = {"s": np.array(S, dtype=np.int64), "eb": np.array(E, dtype=np.int64),
           "xb": np.array(XB, dtype=np.int64), "side": np.array(SIDE, dtype=np.int64),
           "exit": np.array(PX, dtype=np.float64), "reason": np.array(REASON, dtype=object),
           "n_bars": n}
    if sd is None:
        out["dist"] = np.full(len(S), np.nan)
    elif sd_arr:
        out["dist"] = np.abs(np.asarray(sd, dtype=np.float64)[out["s"]])
    else:
        out["dist"] = np.full(len(S), abs(float(sd)))
    return out


def book(b: Bars, tr: dict, fee_bps: float = FEE_BPS, slip_bps: float = SLIP_BPS, funding=None,
         cash0: float = CASH0, size: float = 1.0, risk=None) -> dict:
    """The MONEY of a trade list, one cost scenario at a time.

    size = fraction of the equity traded; risk = fraction of the equity put at
    risk between the entry and the stop (needs stop_dist). Never both.
    """
    if not 0.0 < size <= 1.0:
        raise ValueError("size must be in (0, 1]: no leverage")
    if risk is not None and not 0.0 < risk <= 1.0:
        raise ValueError("risk must be in (0, 1]")
    E, XB, d, px, dist = tr["eb"], tr["xb"], tr["side"], tr["exit"], tr["dist"]
    T = int(E.size)
    fill = b.open[E]
    with np.errstate(divide="ignore", invalid="ignore"):
        q = (size / fill) if risk is None else np.where(dist > 0.0, np.minimum(risk / dist, 1.0 / fill),
                                                         size / fill)   # traded, per unit of equity
    F = np.zeros(T)                                  # funding per unit of position, before the side
    if funding is not None and T:
        ft, fcum = funding
        t1 = np.where(np.isin(tr["reason"], ("stop", "target", "eod")), b.ts[XB], b.ts[XB] - 1)
        # each settlement is charged on the price of its own instant, never on the entry price
        ib = np.searchsorted(b.ts, ft, side="right") - 1       # the bar each settlement falls in
        each = np.where(ib >= 0, b.open[np.clip(ib, 0, b.ts.size - 1)] * np.diff(fcum), 0.0)
        cum_px = np.concatenate(([0.0], np.cumsum(each)))
        F = cum_px[ft.searchsorted(t1, side="right")] - cum_px[ft.searchsorted(b.ts[E], side="right")]
    rate = (fee_bps + slip_bps) / 1e4

    eq_before, pnl = np.empty(T), np.empty(T)        # every size depends on the equity before it
    ql, dl, fl, pl, Fl = q.tolist(), d.tolist(), fill.tolist(), px.tolist(), F.tolist()
    eq, ruined_at = cash0, -1
    for i in range(T):
        eq_before[i] = eq
        qty = eq * ql[i]
        p = dl[i] * qty * (pl[i] - fl[i]) - qty * fl[i] * rate - qty * pl[i] * rate - dl[i] * qty * Fl[i]
        if eq + p <= 0.0:                            # liquidation: the account cannot go below zero,
            p = -eq                                  # so the loss stops at the equity, and nothing
            ruined_at = i                            # is traded after it
        pnl[i] = p
        eq += p
        if ruined_at >= 0:
            break
    T = ruined_at + 1 if ruined_at >= 0 else T
    if T != E.size:
        E, XB, d, px, dist = (x[:T] for x in (E, XB, d, px, dist))
        tr = {**tr, "reason": tr["reason"][:T]}
        eq_before, pnl, q, F = (x[:T] for x in (eq_before, pnl, q, F))
    eq_after = eq_before + pnl
    ruined = ruined_at >= 0
    fill = b.open[E]
    qty = eq_before * q

    last = np.where(np.isin(tr["reason"], ("stop", "target", "eod")), XB, XB - 1)
    lengths = last - E + 1                           # bars whose CLOSE the position is marked at
    total = int(lengths.sum())
    mdd, held = 0.0, 0
    if total:                                        # the equity at every close, in one array:
        tid = np.repeat(np.arange(T), lengths)       # each trade's marked bars, then its result
        st = np.cumsum(lengths + 1) - (lengths + 1)  # where each trade's block starts in the series
        bars = np.repeat(E - (np.cumsum(lengths) - lengths), lengths) + np.arange(total)
        marks = eq_before[tid] + d[tid] * qty[tid] * (b.close[bars] - fill[tid])
        series = np.empty(total + T + 1)
        series[0] = cash0
        series[1 + np.repeat(st - (np.cumsum(lengths) - lengths), lengths) + np.arange(total)] = np.maximum(marks, 0.0)
        series[1 + st + lengths] = eq_after
        mdd = float(np.min(series / np.maximum.accumulate(series) - 1.0))
        held = total
    return {"eb": E, "xb": XB, "side": d, "entry": fill, "exit": px, "qty": qty, "pnl": pnl,
            "eq_before": eq_before, "eq_after": eq_after, "cost": qty * (fill + px) * rate,
            "funding": -d * qty * F, "reason": tr["reason"], "n_trades": T,
            "eq_final": float(eq_after[-1]) if T else cash0, "max_dd": mdd, "bars_in_pos": held,
            "ruined": ruined, "cash0": cash0, "n_bars": tr["n_bars"]}


def simulate(b: Bars, plan: dict, fee_bps: float = FEE_BPS, slip_bps: float = SLIP_BPS,
             funding=None, cash0: float = CASH0, size: float = 1.0, risk=None) -> dict:
    """One plan under one cost setting, following the rules of the module docstring."""
    return book(b, trades(b, plan, risk), fee_bps, slip_bps, funding, cash0, size, risk)


# =============================================================================
# 3. METRICS AND VERDICT
# =============================================================================
def block_bootstrap(r: np.ndarray, reps: int = BOOT_REPS, block: int = BOOT_BLOCK, seed: int = SEED):
    """Confidence interval of the MEAN return per trade, circular block bootstrap.

    Fewer resamples for long books: past a few thousand trades the interval is
    already narrow, and the resampling is the one thing here that grows with n.
    """
    n = int(r.size)
    if n == 0:
        return None
    reps = max(200, min(reps, 4_000_000 // n))
    rng = np.random.default_rng(seed)
    nb = int(np.ceil(n / block))
    out = np.empty(reps)
    step = max(1, int(2e7 // max(nb * block, 1)))     # bounds the memory of one batch
    done = 0
    while done < reps:
        m = min(step, reps - done)
        idx = (rng.integers(0, n, size=(m, nb, 1)) + np.arange(block)) % n
        out[done:done + m] = r[idx].mean(axis=(1, 2))
        done += m
    return {"mean_r": float(r.mean()), "ci_low": float(np.quantile(out[:reps], 0.025)),
            "ci_high": float(np.quantile(out[:reps], 0.975)), "p_le_0": float(np.mean(out[:reps] <= 0.0)),
            "reps": int(reps)}


def _pf(pnl: np.ndarray) -> float:
    loss = float(-pnl[pnl < 0].sum())
    if loss > 0.0:
        return float(pnl[pnl > 0].sum()) / loss
    return float("inf") if float(pnl[pnl > 0].sum()) > 0.0 else float("nan")


def summarize(sim: dict, b: Bars) -> dict:
    """Every number the verdict needs, all from the same trade list."""
    ts = b.ts
    t0, t1 = int(ts[0]), int(ts[-1])
    span = t1 - t0
    pnl, eb, xb = sim["pnl"], sim["eb"], sim["xb"]
    r = pnl / sim["eq_before"]                        # return of each trade on the equity before it
    te, tx = ts[eb], ts[xb]

    def comp(mask) -> float:
        return float(np.prod(1.0 + r[mask]) - 1.0) if mask.any() else 0.0

    third = [(te < t0 + span * (i + 1) / 3.0) & (te >= t0 + span * i / 3.0) for i in range(3)]
    cut = t0 + span * (1.0 - OOS_SHARE)
    straddle = (te < cut) & (tx >= cut)               # a trade crossing the cut is in neither part
    oos = te >= cut
    ins = (te < cut) & ~straddle
    top5 = np.argsort(pnl)[-5:] if pnl.size >= 5 else np.arange(pnl.size)
    best5 = float(pnl[top5].sum())
    total = float(pnl.sum())
    c = b.close
    pk = np.maximum.accumulate(c)
    dd_bh = float(np.min(c / pk - 1.0)) if c.size else 0.0
    mdd = sim["max_dd"]
    yrs = ts[xb].astype("datetime64[ms]").astype("datetime64[Y]").astype(int) + 1970
    return {
        "n": int(pnl.size),
        "win_rate": float(np.mean(pnl > 0.0)) if pnl.size else 0.0,
        "pf": _pf(pnl),
        "pf_no_losers": _pf(pnl) == float("inf"),
        "net": sim["eq_final"] / sim["cash0"] - 1.0,
        "gross_pnl": float(np.sum(sim["side"] * sim["qty"] * (sim["exit"] - sim["entry"]))),
        "cost_paid": float(sim["cost"].sum()),
        "funding_paid": float(-sim["funding"].sum()),
        "max_dd": mdd,
        "exposure": sim["bars_in_pos"] / max(sim["n_bars"], 1),
        "avg_bars": sim["bars_in_pos"] / max(pnl.size, 1),
        "n_long": int(np.sum(sim["side"] > 0)),
        "n_short": int(np.sum(sim["side"] < 0)),
        "ruined": bool(sim["ruined"]),
        "thirds": [comp(x) for x in third],
        "oos": {"n": int(np.count_nonzero(oos)), "pf": _pf(pnl[oos]), "net": comp(oos),
                "purged": int(np.count_nonzero(straddle)), "pf_no_losers": _pf(pnl[oos]) == float("inf")},
        "is": {"n": int(np.count_nonzero(ins)), "pf": _pf(pnl[ins]), "net": comp(ins)},
        "top5_share": (best5 / total) if total > 0.0 else None,
        "net_wo_top5": comp(~np.isin(np.arange(pnl.size), top5)),
        "bootstrap": block_bootstrap(r),
        "bh": {"net": float(c[-1] / b.open[0] - 1.0) if c.size else 0.0, "max_dd": dd_bh},
        "by_year": {int(y): comp(yrs == y) for y in np.unique(yrs)},
    }


def verdict(m: dict, m_double: dict) -> list:
    """The battery. Same eight checks for every strategy; all must pass."""
    pf, pf2 = m["pf"], m_double["pf"]
    checks = [
        ("trades", m["n"], f">= {MIN_TRADES}", m["n"] >= MIN_TRADES),
        ("profit factor", pf, f"> {MIN_PF} after costs", pf == pf and pf > MIN_PF),
        ("net return", m["net"], "> 0 after costs", m["net"] > 0.0),
        ("out of sample", m["oos"]["pf"],
         f"PF > 1 and net > 0 on the last {int(OOS_SHARE * 100)}% of the data, >= {MIN_OOS_TRADES} trades",
         m["oos"]["n"] >= MIN_OOS_TRADES and m["oos"]["pf"] == m["oos"]["pf"]
         and m["oos"]["pf"] > 1.0 and m["oos"]["net"] > 0.0),
        ("time thirds", sum(x > 0.0 for x in m["thirds"]),
         f"green in >= {MIN_GREEN_THIRDS} of 3 thirds of the data window",
         sum(x > 0.0 for x in m["thirds"]) >= MIN_GREEN_THIRDS),
        ("concentration", m["top5_share"], "best 5 trades <= 100% of the profit",
         m["top5_share"] is not None and m["top5_share"] <= 1.0),
        ("significance", None if m["bootstrap"] is None else m["bootstrap"]["ci_low"],
         "bootstrap CI of the mean return per trade above 0",
         m["bootstrap"] is not None and m["bootstrap"]["ci_low"] > 0.0),
        ("double costs", pf2, "PF > 1 with twice the fees", pf2 == pf2 and pf2 > 1.0),
    ]
    return [{"name": a, "value": v, "rule": t, "pass": bool(ok)} for a, v, t, ok in checks]


# =============================================================================
# 4. ONE RUN = ONE SAVED FILE
# =============================================================================
def _jsonable(x):
    if isinstance(x, dict):
        return {str(k): _jsonable(v) for k, v in x.items()}
    if isinstance(x, (list, tuple)):
        return [_jsonable(v) for v in x]
    if isinstance(x, np.ndarray):
        return [_jsonable(v) for v in x.tolist()]
    if isinstance(x, np.bool_):
        return bool(x)
    if isinstance(x, np.integer):
        return int(x)
    if isinstance(x, (np.floating, float)):
        v = float(x)
        return v if np.isfinite(v) else None
    return x


_SRC_SHA: dict = {}


def _sha_file(p: Path) -> str:
    k = str(p)
    if k not in _SRC_SHA:
        _SRC_SHA[k] = hashlib.sha256(p.read_bytes()).hexdigest()
    return _SRC_SHA[k]


def _sha_fn(fn, seen=None) -> str:
    """Hash of a strategy's code, defaults and the repo functions it calls."""
    seen = seen if seen is not None else set()
    if fn in seen:
        return ""
    seen.add(fn)
    code = getattr(fn, "__code__", None)
    if code is None:
        return str(fn)
    h = hashlib.sha256(code.co_code)
    h.update(repr(getattr(fn, "__defaults__", ())).encode())
    h.update(repr(getattr(fn, "__kwdefaults__", ())).encode())
    for name in code.co_names:                      # helpers defined next to it in strategies.py
        obj = fn.__globals__.get(name)
        if callable(obj) and getattr(obj, "__module__", "") == fn.__module__:
            h.update(_sha_fn(obj, seen).encode())
    return h.hexdigest()


def cache_key(fn, symbol, tf, params, size, risk, fee_bps, slip_bps, b: Bars, flip=False) -> str:
    """What makes a run the same run: the code, the parameters, the costs, the data file."""
    try:
        where = str(b.path.relative_to(ROOT))
    except ValueError:
        where = str(b.path)
    st = b.path.stat()
    parts = (fn.__name__, _sha_fn(fn), json.dumps(params, sort_keys=True, default=str), symbol, tf,
             repr(size), repr(risk), repr(float(fee_bps)), repr(float(slip_bps)), bool(flip),
             _sha_file(Path(__file__).resolve()), where, str(st.st_size), str(st.st_mtime_ns))
    return hashlib.sha256("|".join(str(p) for p in parts).encode()).hexdigest()[:16]


def result_path(strategy: str, symbol: str, tf: str, key: str) -> Path:
    return RUNS / ENGINE_TAG / f"{strategy}_{symbol}_{tf}_{key}.json"


def _save_json(path: Path, obj) -> None:
    """Atomic write, inside runs/ only."""
    p = path.resolve()
    if RUNS.resolve() not in p.parents:
        raise ValueError(f"refusing to write outside {RUNS}")
    p.parent.mkdir(parents=True, exist_ok=True)
    tmp = p.with_name(p.name + ".tmp")
    tmp.write_text(json.dumps(_jsonable(obj), separators=(",", ":"), allow_nan=False), encoding="utf-8")
    os.replace(tmp, p)


def _utc(ms: int) -> str:
    return datetime.fromtimestamp(int(ms) / 1000.0, tz=timezone.utc).strftime("%Y-%m-%dT%H:%MZ")


def _flip(plan: dict) -> dict:
    """The short mirror of a long-only strategy (positions and distances only)."""
    if plan.get("stop") is not None or plan.get("target") is not None:
        raise ValueError("--flip needs stop_dist / target_dist; it does not mirror price levels")
    out = dict(plan)
    out["pos"] = -np.asarray(plan["pos"], dtype=np.float64)
    return out


def run_cell(strategy: str, symbol: str, tf: str, params: dict | None = None, size: float = 1.0,
             risk=None, fee_bps: float = FEE_BPS, slip_bps: float = SLIP_BPS, fresh: bool = False,
             data: Path | None = None, flip: bool = False) -> tuple[dict, bool]:
    """Run one cell (or load it). Returns (result, was_cached)."""
    from strategies import STRATEGIES
    if strategy not in STRATEGIES:
        raise KeyError(f"unknown strategy {strategy!r}; `python backtest.py list` shows the {len(STRATEGIES)} there are")
    fn = STRATEGIES[strategy]
    b = load_bars(symbol, tf, data)
    key = cache_key(fn, symbol, tf, params or {}, size, risk, fee_bps, slip_bps, b, flip)
    path = result_path(strategy, symbol, tf, key)
    if not fresh and path.is_file():
        return json.loads(path.read_text(encoding="utf-8")), True
    t0 = time.perf_counter()
    plan = fn(b, **(params or {}))
    if flip:
        plan = _flip(plan)
    fund = load_funding(symbol) if is_perp(symbol, b.path) else None
    tr = trades(b, plan, risk)                      # the trades do not depend on the costs:
    money = dict(funding=fund, size=size, risk=risk)  # they are found once, priced three ways
    sims = {"base": book(b, tr, fee_bps=fee_bps, slip_bps=slip_bps, **money),
            "nofee": book(b, tr, fee_bps=0.0, slip_bps=0.0, **money),
            "double": book(b, tr, fee_bps=2 * fee_bps, slip_bps=2 * slip_bps, **money)}
    m = summarize(sims["base"], b)
    checks = verdict(m, summarize(sims["double"], b))
    fund_ok = funding_ok(symbol, b.path, fund)
    s = sims["base"]
    res = {
        "key": key, "created_utc": _utc(time.time() * 1000), "seconds": round(time.perf_counter() - t0, 3),
        "strategy": strategy, "symbol": symbol, "tf": tf, "params": params or {}, "flip": flip,
        "sizing": {"size": size, "risk": risk},
        "costs": {"fee_bps_per_side": fee_bps, "slippage_bps_per_side": slip_bps,
                  "roundtrip_bps": 2 * (fee_bps + slip_bps)},
        "data": {"file": str(b.path.relative_to(ROOT)).replace(os.sep, "/"), "bars": len(b),
                 "first": _utc(b.ts[0]), "last": _utc(b.ts[-1]), "gaps": b.gaps,
                 "funding": ("charged: %d settlements" % len(fund[0])) if fund is not None
                 else ("NO FUNDING FILE - not charged" if is_perp(symbol, b.path) else "not a perp")},
        "m": m,
        "nofee": {"net": sims["nofee"]["eq_final"] / CASH0 - 1.0, "pf": _pf(sims["nofee"]["pnl"])},
        "double": {"net": sims["double"]["eq_final"] / CASH0 - 1.0, "pf": _pf(sims["double"]["pnl"])},
        "verdict": {"pass": all(x["pass"] for x in checks) and fund_ok, "checks": checks,
                    "funding_ok": fund_ok},
        "trades": {"entry_ts": [_utc(x) for x in b.ts[s["eb"]]], "exit_ts": [_utc(x) for x in b.ts[s["xb"]]],
                   "side": s["side"], "entry": s["entry"], "exit": s["exit"], "qty": s["qty"],
                   "pnl": s["pnl"], "equity_after": s["eq_after"], "reason": s["reason"]},
    }
    _save_json(path, res)
    (RUNS / "history.jsonl").parent.mkdir(parents=True, exist_ok=True)
    with (RUNS / "history.jsonl").open("a", encoding="utf-8") as f:
        f.write(json.dumps({"key": key, "file": str(path.relative_to(RUNS)).replace(os.sep, "/"), "created_utc": res["created_utc"],
                            "strategy": strategy, "symbol": symbol, "tf": tf, "params": params or {},
                            "n": m["n"], "pf": _jsonable(m["pf"]), "net": m["net"],
                            "oos_pf": _jsonable(m["oos"]["pf"]), "max_dd": m["max_dd"],
                            "pass": res["verdict"]["pass"]}, allow_nan=False) + "\n")
    return _jsonable(res), False


# =============================================================================
# 5. COMMAND LINE
# =============================================================================
def _typed(value: str, default):
    if isinstance(default, bool):
        low = value.lower()
        if low in ("1", "true", "yes", "y", "on"):
            return True
        if low in ("0", "false", "no", "n", "off"):
            return False
        raise ValueError(f"{value!r} is not true/false")
    if isinstance(default, int):
        return int(value)
    if isinstance(default, float):
        return float(value)
    return value


def parse_params(fn, text: str) -> dict:
    sig = inspect.signature(fn)
    out = {}
    for item in filter(None, (s.strip() for s in (text or "").split(","))):
        if "=" not in item:
            raise ValueError(f"parameter {item!r} must be written name=value")
        k, v = (x.strip() for x in item.split("=", 1))
        if k not in sig.parameters:
            raise ValueError(f"{fn.__name__} has no parameter {k!r}. It has: {signature_text(fn)}")
        out[k] = _typed(v, sig.parameters[k].default)
    return out


def signature_text(fn) -> str:
    return ", ".join(f"{k}={v.default!r}" for k, v in inspect.signature(fn).parameters.items()
                     if k != "b" and v.default is not inspect.Parameter.empty)


def pc(x) -> str:
    return "  n/a" if x is None else f"{100.0 * x:+.2f}%"


def nu(x, nd=2) -> str:
    if x is None or x != x:
        return "n/a"
    return "inf" if x == float("inf") else f"{x:.{nd}f}"


def pfs(m: dict) -> str:
    """Profit factor for display: a book with no losing trades shows 'inf', also after a file round trip."""
    return "inf" if m.get("pf_no_losers") else nu(m["pf"])


def print_result(res: dict, cached: bool, path: Path) -> None:
    m, d = res["m"], res["data"]
    print(f"{res['strategy']}{'  (short mirror)' if res.get('flip') else ''}  {res['symbol']} {res['tf']}   "
          f"params {res['params'] or '{}'}")
    print(f"data    {d['file']}")
    print(f"        {d['bars']:,} bars  {d['first'][:10]} .. {d['last'][:10]}  gaps {d['gaps']}  funding {d['funding']}")
    c = res["costs"]
    sz = (f"{100 * res['sizing']['risk']:.2f}% of the equity at risk per trade" if res["sizing"]["risk"]
          else f"{100 * res['sizing']['size']:.0f}% of the equity per trade")
    print(f"costs   {c['roundtrip_bps']:.1f} bps round trip (fee {c['fee_bps_per_side']} + slip "
          f"{c['slippage_bps_per_side']} per side)   size: {sz}, no leverage")
    print("-" * 78)
    print(f"result       net {pc(m['net'])}   PF {pfs(m)}   {m['n']} trades   win {100 * m['win_rate']:.1f}%   "
          f"max drawdown {pc(m['max_dd'])}   in market {100 * m['exposure']:.0f}%")
    print(f"same run     no fees: net {pc(res['nofee']['net'])} PF {nu(res['nofee']['pf'])}   |   "
          f"double fees: net {pc(res['double']['net'])} PF {nu(res['double']['pf'])}")
    print(f"money        fees+slippage paid {m['cost_paid']:,.2f}   funding paid {m['funding_paid']:,.2f}   "
          f"final equity {CASH0 * (1 + m['net']):,.2f} (started {CASH0:,.0f})")
    thirds = "  ".join(pc(x) for x in m["thirds"])
    bs = m["bootstrap"] or {}
    print(f"by thirds    {thirds}")
    print(f"out of sample (last {int(OOS_SHARE * 100)}%)  {m['oos']['n']} trades   net {pc(m['oos']['net'])}   PF {pfs(m['oos'])}")
    print(f"best 5 trades {100 * m['top5_share']:.0f}% of the profit; without them net {pc(m['net_wo_top5'])}"
          if m["top5_share"] is not None else f"best 5 trades n/a (no profit); without them net {pc(m['net_wo_top5'])}")
    if bs:
        print(f"per trade    mean {bs['mean_r'] * 100:+.4f}%   95% CI [{bs['ci_low'] * 100:+.4f}%, {bs['ci_high'] * 100:+.4f}%]   "
              f"P(mean <= 0) = {bs['p_le_0']:.3f}")
    print(f"buy & hold   {pc(m['bh']['net'])} over the same window (max drawdown {pc(m['bh']['max_dd'])})")
    if m["ruined"]:
        print("RUINED: the equity hit zero; later signals were not traded.")
    print("-" * 78)
    for x in res["verdict"]["checks"]:
        v, name = x["value"], x["name"]
        if v is None:
            shown = "n/a"
        elif name == "concentration":
            shown = f"{100 * v:.0f}%"
        elif name == "time thirds":
            shown = f"{v} of 3"
        elif name in ("significance", "net return"):
            shown = f"{100 * v:+.4f}%" if name == "significance" else f"{100 * v:+.2f}%"
        elif name == "trades":
            shown = f"{v}"
        else:
            shown = pfs(m["oos"]) if name == "out of sample" else nu(v)
        print(f"  [{'PASS' if x['pass'] else 'FAIL'}] {name:<15} {shown:>12}   {x['rule']}")
    nb = sum(1 for x in res["verdict"]["checks"] if not x["pass"])
    if not res["verdict"].get("funding_ok", True):
        print("  [FAIL] funding file      perp run without binance_funding/<SYMBOL>_funding.json")
    print(f"VERDICT: {'PASS' if res['verdict']['pass'] else 'FAIL'}"
          + (f"  ({nb} of 8 checks failed)" if nb else ""))
    how = "loaded from file" if cached else f"computed in {res['seconds']} s"
    print(f"file: {path.relative_to(ROOT)}  ({how}, {res['created_utc']})")


def cmd_run(a) -> int:
    from strategies import STRATEGIES
    if a.strategy not in STRATEGIES:
        raise KeyError(f"unknown strategy {a.strategy!r}; `python backtest.py list` shows the {len(STRATEGIES)} there are")
    params = parse_params(STRATEGIES[a.strategy], a.params)
    data = Path(a.data).resolve() if a.data else None
    res, cached = run_cell(a.strategy, a.symbol, a.tf, params, a.size, a.risk, a.fee_bps, a.slip_bps,
                           a.fresh, data, a.flip)
    path = result_path(a.strategy, a.symbol, a.tf, res["key"])
    print_result(res, cached, path)
    return 0 if res["verdict"]["pass"] else 1


def cmd_prune(a) -> int:
    """Drop the results of older versions of this file (runs/<other tag>/)."""
    import shutil
    old = [d for d in RUNS.iterdir() if d.is_dir() and d.name != ENGINE_TAG] if RUNS.is_dir() else []
    for d in old:
        shutil.rmtree(d)
    print(f"removed {len(old)} folder(s) of results from earlier versions of backtest.py;"
          f" current results are in runs/{ENGINE_TAG}/")
    return 0


def _screen_group(job):
    strategies, symbol, tf, size, risk, fee_bps, slip_bps, params_text, data, flip = job
    out = []
    for name in strategies:
        try:
            from strategies import STRATEGIES
            params = parse_params(STRATEGIES[name], params_text)
            res, cached = run_cell(name, symbol, tf, params, size, risk, fee_bps, slip_bps, False,
                                   Path(data).resolve() if data else None, flip)
            out.append((res, cached))
        except Exception as e:                      # one broken cell must not sink the screen
            out.append(({"strategy": name, "symbol": symbol, "tf": tf, "error": f"{type(e).__name__}: {e}"}, False))
    return out


def cmd_screen(a) -> int:
    from strategies import STRATEGIES
    names = list(STRATEGIES) if a.strategies == "all" else [s.strip() for s in a.strategies.split(",") if s.strip()]
    for nme in names:
        if nme not in STRATEGIES:
            raise KeyError(f"unknown strategy {nme!r}")
    symbols = [s.strip() for s in a.symbols.split(",") if s.strip()]
    tfs = [s.strip() for s in (a.tfs or "1h").split(",") if s.strip()]
    jobs = [(names, sym, tf, a.size, a.risk, a.fee_bps, a.slip_bps, a.params, a.data, a.flip)
            for sym in symbols for tf in tfs]
    t0 = time.perf_counter()
    if a.workers > 1:
        from concurrent.futures import ProcessPoolExecutor
        with ProcessPoolExecutor(max_workers=a.workers) as ex:
            groups = list(ex.map(_screen_group, jobs))
    else:
        groups = [_screen_group(j) for j in jobs]
    all_rows = [r for g in groups for r in g]
    bad = [r for r, _ in all_rows if "error" in r]
    rows = sorted((r for r, _ in all_rows if "error" not in r), key=lambda r: -r["m"]["net"])
    print(f"{'strategy':<22}{'symbol':<14}{'tf':<5}{'net':>10}{'PF':>7}{'trades':>8}{'oos PF':>8}{'maxDD':>9}"
          f"{'checks':>8}  verdict")
    for r in rows:
        m = r["m"]
        ok = sum(1 for x in r["verdict"]["checks"] if x["pass"])
        print(f"{r['strategy']:<22}{r['symbol']:<14}{r['tf']:<5}{pc(m['net']):>10}{pfs(m):>7}{m['n']:>8}"
              f"{pfs(m['oos']):>8}{pc(m['max_dd']):>9}{ok:>6}/8  {'PASS' if r['verdict']['pass'] else 'fail'}")
    n_new = sum(1 for r, c in all_rows if not c and "error" not in r)
    n_pass = sum(1 for r in rows if r["verdict"]["pass"])
    print(f"\n{len(rows)} cells ({n_new} computed, {len(rows) - n_new} loaded from file) in {time.perf_counter() - t0:.1f} s;"
          f" costs {2 * (a.fee_bps + a.slip_bps):.1f} bps round trip; {n_pass} pass")
    if n_pass:
        print(f"READ THIS: {n_pass} pass out of {len(rows)} cells tried. With this many tries some passes come"
              f" from chance alone.\nA pass here is a candidate to look at, not a result: rerun it alone"
              f" (`python backtest.py run ...`) and compare it with buy & hold.")
    for r in bad:
        print(f"ERROR {r['strategy']} {r['symbol']} {r['tf']}: {r['error']}")
    return 0


def cmd_list(a) -> int:
    from strategies import STRATEGIES
    print("STRATEGIES (strategies.py)")
    for name, fn in STRATEGIES.items():
        doc = (inspect.getdoc(fn) or "").strip().splitlines()
        print(f"  {name:<20} {doc[0] if doc else ''}")
        s = signature_text(fn)
        if s:
            print(f"  {'':<20} params: {s}")
    print("\nDATA (data/)  symbols per timeframe. Binance perps: binance_klines_<tf>/<SYMBOL>_<tf>.csv or its _taker twin;"
          "\n              stocks: alpaca_1d / alp_tf / alp_5m. Funding: binance_funding/<SYMBOL>_funding.json")
    seen: dict = {}
    for p in sorted(DATA.rglob("*.csv")):
        name = p.stem
        if "_" not in name:
            continue
        sym, tf = name.rsplit("_", 1)
        if not any(ch.isdigit() for ch in tf):
            continue
        if find_file(sym, tf) == p:
            seen.setdefault(tf, []).append(sym)
    for tf in sorted(seen, key=lambda t: tf_minutes(t)):
        print(f"  {tf:<5} {len(seen[tf]):>3} symbols: {' '.join(sorted(seen[tf]))}")
    return 0


def cmd_history(a) -> int:
    p = RUNS / "history.jsonl"
    if not p.is_file():
        print("nothing has been run yet")
        return 0
    rows = [json.loads(x) for x in p.read_text(encoding="utf-8").splitlines() if x.strip()]
    rows.sort(key=lambda r: r["created_utc"])
    for r in rows[-a.last:]:
        pf = r["pf"]
        print(f"{r['created_utc']}  {r['strategy']:<20}{r['symbol']:<14}{r['tf']:<5}{pc(r['net']):>10}"
              f"  PF {nu(pf):>6}  n {r['n']:>6}  {'PASS' if r['pass'] else 'fail'}  {r['file']}")
    return 0


def main(argv=None) -> int:
    ap = argparse.ArgumentParser(prog="backtest.py", description="bars in, verdict out")
    sub = ap.add_subparsers(dest="cmd", required=True)
    r = sub.add_parser("run", help="one strategy on one symbol and timeframe")
    r.add_argument("strategy")
    r.add_argument("symbol")
    r.add_argument("tf")
    r.add_argument("--params", default="", help="strategy parameters, e.g. fast=20,slow=100")
    r.add_argument("--size", type=float, default=1.0, help="fraction of the equity per trade (<= 1)")
    r.add_argument("--risk", type=float, default=None, help="fraction of the equity risked to the stop (needs stop_dist)")
    r.add_argument("--fee-bps", type=float, default=FEE_BPS)
    r.add_argument("--slip-bps", type=float, default=SLIP_BPS)
    r.add_argument("--data", default=None, help="use this kline file instead of the one found in data/")
    r.add_argument("--flip", action="store_true", help="run the short mirror of a long-only strategy")
    r.add_argument("--fresh", action="store_true", help="recompute even if the saved file exists")
    r.set_defaults(fn=cmd_run)
    s = sub.add_parser("screen", help="many strategies on many symbols and timeframes")
    s.add_argument("--strategies", required=True, help="comma list, or all")
    s.add_argument("--symbols", required=True, help="comma list")
    s.add_argument("--tfs", default="1h", help="comma list")
    s.add_argument("--params", default="", help="strategy parameters, e.g. fast=20,slow=100")
    s.add_argument("--size", type=float, default=1.0)
    s.add_argument("--risk", type=float, default=None)
    s.add_argument("--fee-bps", type=float, default=FEE_BPS)
    s.add_argument("--slip-bps", type=float, default=SLIP_BPS)
    s.add_argument("--data", default=None)
    s.add_argument("--flip", action="store_true")
    s.add_argument("--workers", type=int, default=1, help="parallel processes; keep this low on this machine")
    s.set_defaults(fn=cmd_screen)
    l = sub.add_parser("list", help="strategies and data available")
    l.set_defaults(fn=cmd_list)
    hs = sub.add_parser("history", help="what has been run so far")
    hs.add_argument("--last", type=int, default=50)
    hs.set_defaults(fn=cmd_history)
    pr = sub.add_parser("prune", help="drop the results saved by earlier versions of backtest.py")
    pr.set_defaults(fn=cmd_prune)
    a = ap.parse_args(argv)
    try:
        return a.fn(a)
    except (KeyError, ValueError, FileNotFoundError) as e:
        print(f"ERROR: {e.args[0] if isinstance(e, KeyError) and e.args else e}")
        return 2


if __name__ == "__main__":
    sys.exit(main())
