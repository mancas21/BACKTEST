"""
precompute_v3.py - DECLARED RECONSTRUCTION of the missing v3 indicator panel.

strategies_v3.py (byte-identical source of record) consumes these arrays from
its `pc` dict; the original precompute was never shipped. This module builds
them from OHLCV using canonical formulas in indicators.py (declared). Input
symbol keys follow the author's convention "SOL/USDC" etc.; the adapter maps
the repo's real 1h klines onto those keys.
"""
from __future__ import annotations

import numpy as np

import indicators as ind


def precompute_all(data):
    """data: {sym: {'open','high','low','close','volume','timestamp'}} -> pc with
    all arrays strategies_v3 needs. Causal; NaN until warmup."""
    out = {}
    for s, d in data.items():
        o, h, l, c, v, ts = (np.asarray(d[k], float) for k in
                             ("open", "high", "low", "close", "volume", "timestamp"))
        pc = dict(d)
        pc["atr14"] = ind.atr(h, l, c, 14)
        st, stdir = ind.supertrend(h, l, c, 10, 3.0)
        pc["st_dir"] = stdir
        pc["cmo14"] = ind.cmo(c, 14)
        pc["aroon_up"], pc["aroon_dn"] = ind.aroon(h, l, 25)
        pc["slope48"] = ind.rolling_slope(c, 48)
        pc["vwma20"] = ind.vwma(c, v, 20)
        pc["ema20"] = ind.ema(c, 20)
        pc["ema50"] = ind.ema(c, 50)
        pc["vol_sma20"] = ind.sma(v, 20)
        pc["pct24"] = _pct_rank(c, 24)
        pc["rsi14"] = ind.rsi(c, 14)
        pc["close_high22"] = ind.rolling_max(c, 22)
        pc["hv30"] = ind.historical_vol(c, 30)
        pc["hv50"] = ind.historical_vol(c, 50)
        pc["lr_up"], pc["lr_mid"] = ind.rolling_channel(c, 48, 2.0)
        pc["ret48"] = np.r_[np.full(48, np.nan), c[48:] / c[:-48] - 1.0]
        pc["ret_mean168"], pc["ret_std168"] = ind.rolling_ret_stats(c, 168)
        pc["max720"] = ind.rolling_max(c, 720)
        out[s] = pc
    return out


def _pct_rank(c, n):
    """Causal percentile rank of the last close within its trailing n-bar window
    (fraction of prior n closes <= current close, *100). Standard percentile
    rank used by the strategy's 'bottom quintile / recover past 60th' rule."""
    c = np.asarray(c, float)
    N = len(c); out = np.full(N, np.nan)
    if N < n:
        return out
    W = np.lib.stride_tricks.sliding_window_view(c, n)
    last = W[:, -1][:, None]
    out[n - 1:] = (W <= last).mean(axis=1) * 100.0
    return out
