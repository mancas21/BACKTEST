"""core.py - causal indicator library + data model for QUANTPACK v3.

Causality contract: every array returned here satisfies
    f(data[:T+1])[:T+1] == f(data[:T+k])[:T+1]  for all k
i.e. the value at index t uses bars <= t only. HTF values use the last FULLY CLOSED HTF bar
(lag = 1 HTF bar, conservative). selftest.py enforces this for every strategy.

Conventions: arrays are float64 numpy, NaN until a lookback is satisfied. Timestamps are ms UTC.
"""
from __future__ import annotations
import json, os
from dataclasses import dataclass, field
import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv

TF_MIN = {"1m": 1, "5m": 5, "15m": 15, "1h": 60, "4h": 240, "1d": 1440}
EPS = 1e-12


def bars_per_year(tf_min: int) -> float:
    return 525600.0 / tf_min


# ----------------------------------------------------------------------------- basics
def _s(x):
    return pd.Series(np.asarray(x, dtype=float))


def shift(x, k=1):
    x = np.asarray(x, dtype=float)
    out = np.full_like(x, np.nan)
    if k == 0:
        return x.copy()
    if k < len(x):
        out[k:] = x[:-k]
    return out


def sma(x, n):
    return _s(x).rolling(n, min_periods=n).mean().to_numpy()


def ema(x, n):
    return _s(x).ewm(span=n, adjust=False, min_periods=n).mean().to_numpy()


def rma(x, n):
    return _s(x).ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean().to_numpy()


def rstd(x, n, ddof=1):
    return _s(x).rolling(n, min_periods=n).std(ddof=ddof).to_numpy()


def rmax(x, n):
    return _s(x).rolling(n, min_periods=n).max().to_numpy()


def rmin(x, n):
    return _s(x).rolling(n, min_periods=n).min().to_numpy()


def rsum(x, n):
    return _s(x).rolling(n, min_periods=n).sum().to_numpy()


def hh(h, n):
    """Highest high of the PRIOR n bars (excludes current bar)."""
    return shift(rmax(h, n), 1)


def ll(l, n):
    return shift(rmin(l, n), 1)


def logret(c, k=1):
    c = np.asarray(c, dtype=float)
    return np.log(c / shift(c, k))


def roc(c, n):
    c = np.asarray(c, dtype=float)
    return c / shift(c, n) - 1.0


def true_range(h, l, c):
    pc = shift(c, 1)
    return np.fmax(np.fmax(h - l, np.abs(h - pc)), np.abs(l - pc))


def atr(h, l, c, n=14):
    return rma(true_range(h, l, c), n)


def zscore(x, n):
    m = sma(x, n)
    s = rstd(x, n)
    return (np.asarray(x, float) - m) / np.where(s > EPS, s, np.nan)


def _chunks(n, size):
    for a in range(0, n, size):
        yield a, min(n, a + size)


def rank_pct(x, win, chunk=4000):
    """Causal percentile rank of x[t] within x[t-win+1..t] (fraction of window <= x[t]); needs a full valid window."""
    x = np.asarray(x, dtype=float)
    n = len(x)
    out = np.full(n, np.nan)
    if n < win:
        return out
    W = swv(x, win)  # (n-win+1, win)
    for a, b in _chunks(W.shape[0], chunk):
        w = W[a:b]
        last = w[:, -1][:, None]
        valid = ~np.isnan(w).any(axis=1)
        r = (w <= last).mean(axis=1)
        r[~valid] = np.nan
        out[win - 1 + a: win - 1 + b] = r
    return out


def efficiency_ratio(c, n):
    c = np.asarray(c, dtype=float)
    chg = np.abs(c - shift(c, n))
    path = rsum(np.abs(np.diff(c, prepend=np.nan)), n)
    return chg / np.where(path > EPS, path, np.nan)


def rsi(c, n=14):
    c = np.asarray(c, dtype=float)
    d = np.diff(c, prepend=np.nan)
    up = np.where(d > 0, d, 0.0)
    dn = np.where(d < 0, -d, 0.0)
    up[np.isnan(d)] = np.nan
    dn[np.isnan(d)] = np.nan
    ru, rd = rma(up, n), rma(dn, n)
    rs = ru / np.where(rd > EPS, rd, np.nan)
    out = 100.0 - 100.0 / (1.0 + rs)
    out = np.where((rd <= EPS) & ~np.isnan(ru), 100.0, out)
    return out


def slope_tstat(y, n, chunk=6000):
    """t-statistic of the OLS slope of log(y) on time over the trailing n bars."""
    y = np.log(np.asarray(y, dtype=float))
    N = len(y)
    out = np.full(N, np.nan)
    if N < n:
        return out
    x = np.arange(n) - (n - 1) / 2.0
    sxx = float((x ** 2).sum())
    W = swv(y, n)
    for a, b in _chunks(W.shape[0], chunk):
        w = W[a:b]
        ybar = w.mean(axis=1)
        sxy = w @ x
        slope = sxy / sxx
        syy = ((w - ybar[:, None]) ** 2).sum(axis=1)
        sse = np.maximum(syy - slope * sxy, 0.0)
        se = np.sqrt(sse / (n - 2) / sxx)
        t = slope / np.where(se > EPS, se, np.nan)
        out[n - 1 + a: n - 1 + b] = t
    return out


def clv(h, l, c):
    """Close location value in [-1, 1]."""
    rng = h - l
    return ((c - l) - (h - c)) / np.where(rng > EPS, rng, np.nan)


def rolling_beta(r, rb, n):
    cov = _s(r).rolling(n, min_periods=n).cov(_s(rb)).to_numpy()
    var = _s(rb).rolling(n, min_periods=n).var().to_numpy()
    return cov / np.where(var > EPS, var, np.nan)


def rolling_corr(r, rb, n):
    return _s(r).rolling(n, min_periods=n).corr(_s(rb)).to_numpy()


def garman_klass(o, h, l, c, n):
    """Garman-Klass variance estimator (per-bar), rolling mean over n."""
    with np.errstate(invalid="ignore", divide="ignore"):
        v = 0.5 * np.log(h / l) ** 2 - (2 * np.log(2) - 1) * np.log(c / o) ** 2
    return sma(v, n)


def day_vwap(ts, h, l, c, v):
    """UTC-day anchored VWAP of typical price (resets at 00:00 UTC; uses bars <= t)."""
    tp = (h + l + c) / 3.0
    d = (ts // 86_400_000).astype(np.int64)
    pv = pd.Series(tp * v).groupby(d).cumsum().to_numpy()
    vv = pd.Series(v).groupby(d).cumsum().to_numpy()
    return pv / np.where(vv > EPS, vv, np.nan)


def streak(sign_arr):
    """Length of the current run of identical non-zero signs (causal)."""
    s = np.asarray(sign_arr, dtype=float)
    out = np.zeros(len(s))
    for i in range(1, len(s)):
        if s[i] != 0 and s[i] == s[i - 1]:
            out[i] = out[i - 1] + 1
        elif s[i] != 0:
            out[i] = 1
    out[0] = 1 if s[0] != 0 else 0
    return out


def count_true_run(b):
    """Consecutive-True run length ending at t (causal)."""
    b = np.asarray(b, dtype=bool)
    out = np.zeros(len(b))
    c = 0
    for i, v in enumerate(b):
        c = c + 1 if v else 0
        out[i] = c
    return out


def cross_up(x, level):
    lv = np.asarray(level, dtype=float) if np.ndim(level) else level
    a = np.asarray(x, float) > lv
    pa = shift(np.asarray(x, float), 1) <= (shift(lv, 1) if np.ndim(level) else lv)
    return a & pa & ~np.isnan(shift(np.asarray(x, float), 1))


def cross_dn(x, level):
    lv = np.asarray(level, dtype=float) if np.ndim(level) else level
    a = np.asarray(x, float) < lv
    pa = shift(np.asarray(x, float), 1) >= (shift(lv, 1) if np.ndim(level) else lv)
    return a & pa & ~np.isnan(shift(np.asarray(x, float), 1))


# ----------------------------------------------------------------------------- swings (confirmed with lag k)
def swing_levels(h, l, k):
    """Confirmed pivots. A pivot high at i needs bars i-k..i+k; it is REVEALED at bar i+k.
    Returns dict of arrays as of close t: sh, sh_prev, sh_idx (pivot bar index), sl, sl_prev, sl_idx."""
    h = np.asarray(h, float)
    l = np.asarray(l, float)
    n = len(h)
    hmax_c = _s(h).rolling(2 * k + 1, center=True, min_periods=2 * k + 1).max().to_numpy()
    lmin_c = _s(l).rolling(2 * k + 1, center=True, min_periods=2 * k + 1).min().to_numpy()
    left_h = shift(rmax(h, k), 1)  # strict dominance over left window
    left_l = shift(rmin(l, k), 1)
    piv_h = (h == hmax_c) & (h > left_h)
    piv_l = (l == lmin_c) & (l < left_l)
    out = {}
    for name, piv, arr in (("sh", piv_h, h), ("sl", piv_l, l)):
        last = np.full(n, np.nan)
        prev = np.full(n, np.nan)
        idx = np.full(n, np.nan)
        cur = pv = ci = np.nan
        pidx = np.flatnonzero(piv)
        j = 0
        for t in range(n):
            while j < len(pidx) and pidx[j] + k <= t:
                pv, cur, ci = cur, arr[pidx[j]], float(pidx[j])
                j += 1
            last[t], prev[t], idx[t] = cur, pv, ci
        out[name], out[name + "_prev"], out[name + "_idx"] = last, prev, idx
    return out


# ----------------------------------------------------------------------------- HTF
def htf_resample(ts, o, h, l, c, v, tf_min):
    ms = tf_min * 60_000
    g = (ts // ms).astype(np.int64)
    uniq, start, counts = np.unique(g, return_index=True, return_counts=True)
    last = start + counts - 1
    return dict(id=uniq, o=o[start], h=np.fmax.reduceat(h, start), l=np.fmin.reduceat(l, start),
                c=c[last], v=np.add.reduceat(np.nan_to_num(v), start))


def htf_map(ts, htf_id, values, tf_min, lag=1):
    """Map an HTF-indexed array onto base bars using the last FULLY CLOSED HTF bar (id < id(t))."""
    ms = tf_min * 60_000
    bid = (ts // ms).astype(np.int64) - lag
    idx = np.searchsorted(htf_id, bid, side="right") - 1
    out = np.where(idx >= 0, np.asarray(values, float)[np.clip(idx, 0, None)], np.nan)
    return out


# ----------------------------------------------------------------------------- funding
def fund_arrays(ts, f_ts, f_rate, z_win=90):
    """fund_open[k]  = sum of settlement rates s with ts[k-1] < s <= ts[k]   (charged to positions held across k)
       fund_last[t]  = last settlement rate with s <= ts[t]                 (known at bar t)
       fund_z[t]     = z-score of that rate over the last z_win settlements (causal)"""
    n = len(ts)
    if f_ts is None or len(f_ts) == 0:
        return np.zeros(n), np.full(n, np.nan), np.full(n, np.nan), False
    f_ts = np.asarray(f_ts, dtype=np.int64)
    f_rate = np.asarray(f_rate, dtype=float)
    o = np.argsort(f_ts)
    f_ts, f_rate = f_ts[o], f_rate[o]
    cs = np.concatenate([[0.0], np.cumsum(f_rate)])
    idx = np.searchsorted(f_ts, ts, side="right")  # count of settlements <= ts[k]
    cum = cs[idx]
    fund_open = np.diff(cum, prepend=cum[0])
    fund_open[0] = 0.0
    last = np.where(idx > 0, f_rate[np.clip(idx - 1, 0, None)], np.nan)
    zs = zscore(f_rate, z_win)
    zl = np.where(idx > 0, zs[np.clip(idx - 1, 0, None)], np.nan)
    return fund_open, last, zl, True


# ----------------------------------------------------------------------------- data model
@dataclass
class Asset:
    sym: str
    ts: np.ndarray
    o: np.ndarray
    h: np.ndarray
    l: np.ndarray
    c: np.ndarray
    v: np.ndarray
    tb: np.ndarray | None
    fund_open: np.ndarray
    fund_last: np.ndarray
    fund_z: np.ndarray
    has_fund: bool
    tf_min: int
    cache: dict = field(default_factory=dict)

    def memo(self, key, fn):
        if key not in self.cache:
            self.cache[key] = fn()
        return self.cache[key]

    def atr(self, n=14):
        return self.memo(("atr", n), lambda: atr(self.h, self.l, self.c, n))

    def imb(self):
        """Taker imbalance per bar in [-1, 1] (NaN when no taker data)."""
        def f():
            if self.tb is None:
                return np.full(len(self.c), np.nan)
            return 2.0 * self.tb / np.where(self.v > EPS, self.v, np.nan) - 1.0
        return self.memo(("imb",), f)

    def vol_z(self, n=50):
        return self.memo(("vz", n), lambda: zscore(self.v, n))

    def htf(self, tf_min, key, fn):
        """fn(htf_dict)->array indexed on HTF bars; returned mapped to base bars (last fully closed HTF bar)."""
        def f():
            hb = self.memo(("hb", tf_min), lambda: htf_resample(self.ts, self.o, self.h, self.l, self.c, self.v, tf_min))
            return htf_map(self.ts, hb["id"], fn(hb), tf_min)
        return self.memo(("htf", tf_min, key), f)


class Panel:
    def __init__(self, ts, tf, assets, order=None):
        self.ts = ts
        self.tf = tf
        self.tf_min = TF_MIN[tf]
        self.assets = assets
        self.order = order or list(assets)
        self.n = len(ts)

    def __getitem__(self, s):
        return self.assets[s]

    def syms(self):
        return list(self.order)

    def subset(self, syms):
        syms = [s for s in syms if s in self.assets]
        return Panel(self.ts, self.tf, {s: self.assets[s] for s in syms}, syms)

    def cut(self, T):
        """Prefix panel [0:T) - used by the truncation-invariance test."""
        A = {}
        for s, a in self.assets.items():
            A[s] = Asset(s, a.ts[:T], a.o[:T], a.h[:T], a.l[:T], a.c[:T], a.v[:T],
                         None if a.tb is None else a.tb[:T], a.fund_open[:T], a.fund_last[:T], a.fund_z[:T],
                         a.has_fund, a.tf_min)
        return Panel(self.ts[:T], self.tf, A, list(self.order))

    def resample(self, tf):
        tfm = TF_MIN[tf]
        if tfm == self.tf_min:
            return self
        assert tfm % self.tf_min == 0
        ratio = tfm // self.tf_min
        ms = tfm * 60_000
        g = (self.ts // ms).astype(np.int64)
        uniq, start, counts = np.unique(g, return_index=True, return_counts=True)
        ok = counts == ratio
        st, cnt = start[ok], counts[ok]
        last = st + cnt - 1
        A = {}
        for s, a in self.assets.items():
            st_all = start
            nanc = np.add.reduceat(np.isnan(a.c).astype(float), st_all)[ok]  # any NaN inside group -> NaN
            c_ = a.c[last]
            h_ = np.fmax.reduceat(a.h, st_all)[ok]
            l_ = np.fmin.reduceat(a.l, st_all)[ok]
            o_ = a.o[st]
            v_ = np.add.reduceat(np.nan_to_num(a.v), st_all)[ok]
            tb_ = None if a.tb is None else np.add.reduceat(np.nan_to_num(a.tb), st_all)[ok]
            bad = nanc > 0
            for arr in (c_, h_, l_, o_):
                arr[bad] = np.nan
            A[s] = Asset(s, uniq[ok] * ms, o_, h_, l_, c_, v_, tb_,
                         np.add.reduceat(a.fund_open, st_all)[ok], a.fund_last[last], a.fund_z[last], a.has_fund, tfm)
        ts_new = uniq[ok] * ms
        return Panel(ts_new, tf, A, list(self.order))


def build_asset(sym, df, tf_min, f_ts=None, f_rate=None, ts_index=None):
    """df: columns ts(ms) o h l c v [tb]. Reindexed to ts_index (NaN before listing)."""
    d = df.set_index("ts")
    d = d[~d.index.duplicated(keep="last")].sort_index()
    if ts_index is not None:
        d = d.reindex(ts_index)
    ts = (ts_index if ts_index is not None else d.index.to_numpy()).astype(np.int64)
    tb = d["tb"].to_numpy(float) if "tb" in d.columns else None
    fo, fl, fz, hf = fund_arrays(ts, f_ts, f_rate)
    return Asset(sym, ts, d["o"].to_numpy(float), d["h"].to_numpy(float), d["l"].to_numpy(float),
                 d["c"].to_numpy(float), d["v"].to_numpy(float), tb, fo, fl, fz, hf, tf_min)


# ----------------------------------------------------------------------------- loaders for the real repo data
def read_klines(path):
    df = pd.read_csv(path)
    ren = {"open_ts": "ts", "open": "o", "high": "h", "low": "l", "close": "c", "volume": "v",
           "taker_buy_base_vol": "tb"}
    df = df.rename(columns=ren)
    keep = [c for c in ["ts", "o", "h", "l", "c", "v", "tb"] if c in df.columns]
    return df[keep].astype({"ts": "int64"})


def read_funding(path):
    with open(path) as f:
        j = json.load(f)
    return np.array([x["t"] for x in j], dtype=np.int64), np.array([x["r"] for x in j], dtype=float)


def load_panel(data_dir, tf, symbols, need_taker=False):
    """Load panel from the repo layout. 4h/1d are resampled from 1h; taker data is aggregated from 5m taker files."""
    tfm = TF_MIN[tf]
    base = tf if tf in ("1m", "5m", "15m", "1h") else "1h"
    frames, f = {}, {}
    for s in symbols:
        p = os.path.join(data_dir, f"binance_klines_{base}", f"{s}_{base}.csv")
        if not os.path.exists(p):
            continue
        df = read_klines(p)
        if need_taker:
            pt = os.path.join(data_dir, "binance_klines_5m_taker", f"{s}_5m.csv")
            if os.path.exists(pt):
                t5 = read_klines(pt)
                g = (t5["ts"] // (TF_MIN[base] * 60_000)) * (TF_MIN[base] * 60_000)
                tb = t5.groupby(g)["tb"].sum()
                df = df.merge(tb.rename("tb"), left_on="ts", right_index=True, how="left")
        frames[s] = df
        pf = os.path.join(data_dir, "binance_funding", f"{s}_funding.json")
        f[s] = read_funding(pf) if os.path.exists(pf) else (None, None)
    if not frames:
        raise FileNotFoundError(f"no klines under {data_dir} for {symbols}")
    t0 = min(d["ts"].min() for d in frames.values())
    t1 = max(d["ts"].max() for d in frames.values())
    step = TF_MIN[base] * 60_000
    idx = np.arange(t0, t1 + step, step, dtype=np.int64)
    assets = {s: build_asset(s, frames[s], TF_MIN[base], f[s][0], f[s][1], idx) for s in frames}
    P = Panel(idx, base, assets, [s for s in symbols if s in assets])
    return P.resample(tf) if tf != base else P
