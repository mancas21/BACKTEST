"""
indicators.py - DECLARED RECONSTRUCTION (not from the attachment).

The attachment `minimax.20 strategies-2-v3/` contains only strategies_v3.py
plus an HTML/PDF of AUTHOR-REPORTED numbers (not evidence). strategies_v3.py
imports `rolling_corr` from `indicators` and consumes ~15 precomputed arrays
that were never shipped. No indicators.py exists anywhere on disk.

This file supplies CANONICAL implementations of those indicators. They are a
declared reconstruction, NOT a byte-identical copy of the author's (lost) code.
Formulas follow the repo's audited canonical math (code/emaadx_engine.py,
trading-engines/backtest_prompts100/btlib.py) with standard definitions for the
rest. All functions are causal (value at t uses bars <= t) and NaN until warmup.

Every number in a backtest report comes from a vrun artifact, never from the
HTML/PDF. See code/minimax20_v3/RECONSTRUCTION.md.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from numpy.lib.stride_tricks import sliding_window_view as swv

EPS = 1e-12


def ema(x, n):
    return pd.Series(np.asarray(x, float)).ewm(span=n, adjust=False).mean().to_numpy()


def sma(x, n):
    return pd.Series(np.asarray(x, float)).rolling(n, min_periods=n).mean().to_numpy()


def rma(x, n):
    return pd.Series(np.asarray(x, float)).ewm(alpha=1.0 / n, adjust=False, min_periods=n).mean().to_numpy()


def rsi(x, n=14):
    x = np.asarray(x, float)
    d = np.diff(x, prepend=np.nan)
    up = np.where(d > 0, d, 0.0); dn = np.where(d < 0, -d, 0.0)
    up[np.isnan(d)] = np.nan; dn[np.isnan(d)] = np.nan
    au, ad = rma(up, n), rma(dn, n)
    with np.errstate(invalid="ignore", divide="ignore"):
        rs = au / np.where(ad > EPS, ad, np.nan)
        out = 100.0 - 100.0 / (1.0 + rs)
    out = np.where((ad <= EPS) & ~np.isnan(au), 100.0, out)
    return out


def true_range(h, l, c):
    h, l, c = np.asarray(h, float), np.asarray(l, float), np.asarray(c, float)
    pc = np.r_[np.nan, c[:-1]]
    return np.fmax(np.fmax(h - l, np.abs(h - pc)), np.abs(l - pc))


def atr(h, l, c, n=14):
    return rma(true_range(h, l, c), n)


def vwma(c, v, n):
    c, v = np.asarray(c, float), np.asarray(v, float)
    with np.errstate(invalid="ignore", divide="ignore"):
        return sma(c * v, n) / np.where(sma(v, n) > EPS, sma(v, n), np.nan)


def bollinger(c, n=20, k=2.0):
    c = np.asarray(c, float)
    mid = sma(c, n)
    sd = pd.Series(c).rolling(n, min_periods=n).std(ddof=0).to_numpy()
    return mid, mid + k * sd, mid - k * sd


def donchian(h, l, n):
    h, l = np.asarray(h, float), np.asarray(l, float)
    up = pd.Series(h).rolling(n, min_periods=n).max().to_numpy()
    dn = pd.Series(l).rolling(n, min_periods=n).min().to_numpy()
    return np.r_[np.nan, up[:-1]], np.r_[np.nan, dn[:-1]]  # prior n bars (excl current)


def adx(h, l, c, n=14):
    h, l, c = np.asarray(h, float), np.asarray(l, float), np.asarray(c, float)
    up, dn = np.diff(h, prepend=np.nan), -np.diff(l, prepend=np.nan)
    pdm = np.where((up > dn) & (up > 0), up, 0.0)
    mdm = np.where((dn > up) & (dn > 0), dn, 0.0)
    tr = true_range(h, l, c)
    a = rma(tr, n)
    pdi = 100.0 * rma(pdm, n) / np.where(a > EPS, a, np.nan)
    mdi = 100.0 * rma(mdm, n) / np.where(a > EPS, a, np.nan)
    dx = 100.0 * np.abs(pdi - mdi) / np.where((pdi + mdi) > EPS, pdi + mdi, np.nan)
    return rma(dx, n)


def zscore(x, n):
    x = np.asarray(x, float)
    m, s = sma(x, n), pd.Series(x).rolling(n, min_periods=n).std(ddof=0).to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        return (x - m) / np.where(s > EPS, s, np.nan)


def supertrend(h, l, c, n=10, m=3.0):
    """Canonical supertrend; returns (line, direction in {-1,+1}).
    Mirrors the repo's audited btlib.supertrend (trading-engines/backtest_prompts100/btlib.py)."""
    h, l, c = np.asarray(h, float), np.asarray(l, float), np.asarray(c, float)
    a = atr(h, l, c, n)
    hl2 = (h + l) / 2.0
    ub, lb = hl2 + m * a, hl2 - m * a
    N = len(c)
    st = np.zeros(N); d = np.ones(N)
    fub, flb = ub.copy(), lb.copy()
    for i in range(1, N):
        fub[i] = ub[i] if (ub[i] < fub[i - 1] or c[i - 1] > fub[i - 1]) else fub[i - 1]
        flb[i] = lb[i] if (lb[i] > flb[i - 1] or c[i - 1] < flb[i - 1]) else flb[i - 1]
        if d[i - 1] == 1:
            d[i] = -1 if c[i] < flb[i] else 1
        else:
            d[i] = 1 if c[i] > fub[i] else -1
        st[i] = flb[i] if d[i] == 1 else fub[i]
    st[:n] = np.nan
    return st, d


def cmo(x, n=14):
    """Chande Momentum Oscillator in [-100,100]."""
    x = np.asarray(x, float)
    d = np.diff(x, prepend=np.nan)
    up = np.where(d > 0, d, 0.0); dn = np.where(d < 0, -d, 0.0)
    up[np.isnan(d)] = np.nan; dn[np.isnan(d)] = np.nan
    su = pd.Series(up).rolling(n, min_periods=n).sum().to_numpy()
    sd = pd.Series(dn).rolling(n, min_periods=n).sum().to_numpy()
    with np.errstate(invalid="ignore", divide="ignore"):
        return 100.0 * (su - sd) / np.where((su + sd) > EPS, su + sd, np.nan)


def aroon(h, l, n=25):
    """Aroon up/down in [0,100]; canonical rolling argmax over prior n bars."""
    h, l = np.asarray(h, float), np.asarray(l, float)
    N = len(h); au = np.full(N, np.nan); ad = np.full(N, np.nan)
    if N >= n + 1:
        wh = swv(h, n + 1)[:, ::-1]
        wl = swv(l, n + 1)[:, ::-1]
        au[n:] = 100.0 * (n - np.argmax(wh, axis=1)) / n
        ad[n:] = 100.0 * (n - np.argmin(wl, axis=1)) / n
    return au, ad


def rolling_corr(a, b, n):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return pd.Series(a).rolling(n, min_periods=n).corr(pd.Series(b)).to_numpy()


def rolling_slope(y, n):
    """OLS slope of y on time over trailing n bars."""
    y = np.asarray(y, float)
    N = len(y); out = np.full(N, np.nan)
    if N < n:
        return out
    x = np.arange(n) - (n - 1) / 2.0
    sxx = float((x ** 2).sum())
    W = swv(y, n)
    out[n - 1:] = (W @ x) / sxx
    return out


def rolling_channel(c, n=48, k=2.0):
    """Linear-regression channel: (upper, mid) where mid = fitted value at t,
    upper = mid + k * residual std over the window."""
    c = np.asarray(c, float)
    N = len(c); up = np.full(N, np.nan); mid = np.full(N, np.nan)
    if N < n:
        return up, mid
    x = np.arange(n, dtype=float)
    xm = x.mean(); sxx = float(((x - xm) ** 2).sum())
    W = swv(c, n)
    slopes = (W @ (x - xm)) / sxx
    intercepts = W.mean(axis=1) - slopes * xm
    fit_last = intercepts + slopes * x[-1]
    resid = W - (intercepts[:, None] + slopes[:, None] * x[None, :])
    sd = np.sqrt((resid ** 2).mean(axis=1))
    up[n - 1:] = fit_last + k * sd
    mid[n - 1:] = fit_last
    return up, mid


def historical_vol(c, n):
    """Annualised realised volatility (fraction) from log returns over n bars."""
    c = np.asarray(c, float)
    r = np.diff(np.log(c), prepend=np.nan)
    out = np.full(len(c), np.nan)
    s = pd.Series(r).rolling(n, min_periods=n).std(ddof=1).to_numpy()
    out[n:] = s[n:] * np.sqrt(24 * 365)
    return out


def rolling_ret_stats(c, n):
    """(mean, std) of per-bar simple returns over trailing n bars."""
    c = np.asarray(c, float)
    r = c / np.r_[np.nan, c[:-1]] - 1.0
    m = pd.Series(r).rolling(n, min_periods=n).mean().to_numpy()
    s = pd.Series(r).rolling(n, min_periods=n).std(ddof=1).to_numpy()
    return m, s


def rolling_max(x, n):
    x = np.asarray(x, float)
    out = pd.Series(x).rolling(n, min_periods=n).max().to_numpy()
    lead = min(n - 1, len(x))   # clamp warmup when n > series length
    return np.r_[np.full(lead, np.nan), out[lead:]] if n > 1 else out
