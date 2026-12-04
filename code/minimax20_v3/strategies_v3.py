
"""
MP-STRAT-21 .. MP-STRAT-40 - 20 additional multi-pair strategies.

Distinct from MP-STRAT-01..20. All iteration is over ordered LISTS (never sets)
so results are bit-reproducible across processes.
"""
from __future__ import annotations

import math
from typing import Dict, List, Tuple

import numpy as np

from engine import Portfolio
from strategies_v2 import _open, _open_short, _trail_or_stop, _close_all


# ----------------------------------------------------------------------------- #
# Helpers                                                                       #
# ----------------------------------------------------------------------------- #

def rolling_ols(y: np.ndarray, x: np.ndarray, n: int):
    """Rolling OLS of y on x. Returns (beta, residual) arrays."""
    m = len(y)
    beta = np.full(m, np.nan)
    resid = np.full(m, np.nan)
    cy = np.cumsum(np.insert(y, 0, 0.0))
    cx = np.cumsum(np.insert(x, 0, 0.0))
    cyy = np.cumsum(np.insert(y * y, 0, 0.0))
    cxx = np.cumsum(np.insert(x * x, 0, 0.0))
    cxy = np.cumsum(np.insert(x * y, 0, 0.0))
    for i in range(n - 1, m):
        sy = cy[i + 1] - cy[i + 1 - n]
        sx = cx[i + 1] - cx[i + 1 - n]
        syy = cyy[i + 1] - cyy[i + 1 - n]
        sxx = cxx[i + 1] - cxx[i + 1 - n]
        sxy = cxy[i + 1] - cxy[i + 1 - n]
        den = n * sxx - sx * sx
        if den == 0:
            continue
        b = (n * sxy - sx * sy) / den
        a = (sy - b * sx) / n
        beta[i] = b
        resid[i] = y[i] - (a + b * x[i])
    return beta, resid


def _nan_rolling_mean_std(x, n):
    """Rolling mean and sample std that SKIP NaN values (NaN-aware)."""
    valid = np.isfinite(x)
    xv = np.where(valid, x, 0.0)
    x2v = np.where(valid, x * x, 0.0)
    cs = np.cumsum(np.insert(xv, 0, 0.0))
    cs2 = np.cumsum(np.insert(x2v, 0, 0.0))
    cnt = np.cumsum(np.insert(valid.astype(float), 0, 0.0))
    m = np.full(len(x), np.nan)
    s = np.full(len(x), np.nan)
    if len(x) >= n:
        sw = cs[n:] - cs[:-n]
        sw2 = cs2[n:] - cs2[:-n]
        c = cnt[n:] - cnt[:-n]
        with np.errstate(invalid="ignore", divide="ignore"):
            mean = np.where(c > 0, sw / np.where(c == 0, 1, c), np.nan)
            var = np.where(c > 1, sw2 / np.where(c == 0, 1, c) - mean * mean, np.nan)
        m[n - 1:] = mean
        s[n - 1:] = np.sqrt(np.maximum(var, 0.0))
    return m, s


def rolling_z(resid: np.ndarray, n: int) -> np.ndarray:
    """Z-score of the residual against its own rolling mean/std (NaN-aware)."""
    m, s = _nan_rolling_mean_std(resid, n)
    out = np.full(len(resid), np.nan)
    good = np.isfinite(m) & np.isfinite(s) & (s > 0) & np.isfinite(resid)
    out[good] = (resid[good] - m[good]) / s[good]
    return out


def _rotate(port, pc, i, eq, order: List[str], ts, marks, max_pos: int):
    """Deterministically rotate the portfolio to hold the first max_pos symbols
    of order (ranked best-first)."""
    keep = order[:max_pos]
    for s in list(port.positions):
        if s not in keep:
            port.close_position(s, marks[s], ts, "rotation")
    for s in keep:
        if s not in port.positions:
            _open(port, s, pc, i, eq)


# ----------------------------------------------------------------------------- #
# 21 Supertrend Flip                                                             #
# ----------------------------------------------------------------------------- #

def strat_21(pc, params=None):
    """Long while Supertrend(10, 3xATR) direction is up; exit on a flip down."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(30, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            d = pc[s]["st_dir"][i]
            if np.isnan(d):
                continue
            in_pos = s in port.positions
            if d > 0 and not in_pos:
                _open(port, s, pc, i, eq)
            elif d < 0 and in_pos:
                port.close_position(s, marks[s], ts, "supertrend-flip")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 22 Chande Momentum Oscillator Cross                                            #
# ----------------------------------------------------------------------------- #

def strat_22(pc, params=None):
    """Long on CMO(14) crossing above zero; exit when it crosses below zero."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(30, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            c0 = pc[s]["cmo14"][i]
            cp = pc[s]["cmo14"][i - 1]
            if np.isnan(c0) or np.isnan(cp):
                continue
            in_pos = s in port.positions
            if cp <= 0 and c0 > 0 and not in_pos:
                _open(port, s, pc, i, eq)
            elif cp >= 0 and c0 < 0 and in_pos:
                port.close_position(s, marks[s], ts, "cmo-cross-dn")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 23 Aroon Trend-Strength Crossover                                              #
# ----------------------------------------------------------------------------- #

def strat_23(pc, params=None):
    """Long when Aroon(25) Up > 80 and dominates Down; exit when Down > 70."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(40, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            au = pc[s]["aroon_up"][i]
            ad = pc[s]["aroon_dn"][i]
            if np.isnan(au) or np.isnan(ad):
                continue
            in_pos = s in port.positions
            if au > 80 and au > ad and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos and (ad > 70 or au < 50):
                port.close_position(s, marks[s], ts, "aroon-exit")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 24 Linear Regression Slope Cross-Sectional Ranking                             #
# ----------------------------------------------------------------------------- #

def strat_24(pc, params=None):
    """Rank by normalised 48-bar regression slope (slope / price); hold top 3."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=3)
    rebal = 168
    last = -rebal
    for i in range(60, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            scores = {}
            for s in syms:
                sl = pc[s]["slope48"][i]
                if np.isnan(sl) or marks[s] <= 0:
                    continue
                scores[s] = sl / marks[s]
            order = [s for s, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))]
            _rotate(port, pc, i, eq, order, ts, marks, 3)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 25 Volume-Weighted MA(20) vs EMA(50) Trend                                     #
# ----------------------------------------------------------------------------- #

def strat_25(pc, params=None):
    """Long when VWMA(20) > EMA(50) AND volume confirms; exit on VWMA cross-down."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(60, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            vw = pc[s]["vwma20"][i]
            e50 = pc[s]["ema50"][i]
            vs = pc[s]["vol_sma20"][i]
            if np.isnan(vw) or np.isnan(e50) or np.isnan(vs) or vs <= 0:
                continue
            vol_ok = pc[s]["volume"][i] > 1.2 * vs
            in_pos = s in port.positions
            if vw > e50 and vol_ok and not in_pos:
                _open(port, s, pc, i, eq)
            elif vw < e50 and in_pos:
                port.close_position(s, marks[s], ts, "vwma-cross-dn")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 26 Triangular Residual Reversion (ETH-hedged alt basket)                       #
# ----------------------------------------------------------------------------- #

def strat_26(pc, params=None):
    """Regress an alt basket (SOL/AVAX/LINK) on ETH; long the basket when the
    residual is oversold, short ETH as the hedge."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    if "ETH/USDC" not in pc:
        return Portfolio()
    alts = [s for s in ("SOL/USDC", "AVAX/USDC", "LINK/USDC") if s in pc]
    if not alts:
        return Portfolio()
    basket = np.mean([pc[s]["close"] for s in alts], axis=0)
    eth = pc["ETH/USDC"]["close"]
    port = Portfolio(max_positions=2, max_total_exposure=2.0)
    _, resid = rolling_ols(basket, eth, 168)
    z = rolling_z(resid, 50)
    for i in range(200, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        zi = z[i]
        if np.isnan(zi):
            continue
        have_basket = any(s in port.positions for s in alts)
        have_eth = "ETH/USDC" in port.positions
        if zi < -2.0 and not have_basket:
            _open(port, alts[0], pc, i, eq)
            if not have_eth:
                _open_short(port, "ETH/USDC", pc, i, eq)
        elif zi > -0.3:
            for s in list(port.positions):
                if s in alts or s == "ETH/USDC":
                    port.close_position(s, marks[s], ts, "z-flat")
        _trail_or_stop(port, "ETH/USDC", pc, i)
        for s in alts:
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 27 Percentile-Rank Decile Reversal                                            #
# ----------------------------------------------------------------------------- #

def strat_27(pc, params=None):
    """Buy when the 24-bar return percentile is in the bottom quintile; exit
    when it recovers past the 60th percentile."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(40, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            p = pc[s]["pct24"][i]
            if np.isnan(p):
                continue
            in_pos = s in port.positions
            if p < 20 and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos and p > 60:
                port.close_position(s, marks[s], ts, "pct-recovered")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 28 RSI(14) Classic 30/70 - Reference Baseline                                  #
# ----------------------------------------------------------------------------- #

def strat_28(pc, params=None):
    """The reference baseline applied across the multi-pair universe:
    enter RSI(14) < 30, exit RSI(14) > 70, ATR(14) x 2 stop."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(30, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            r = pc[s]["rsi14"][i]
            if np.isnan(r):
                continue
            in_pos = s in port.positions
            if r < 30 and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos and r > 70:
                port.close_position(s, marks[s], ts, "rsi-oversold-exit")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 29 Basket-Residual Long-Only Reversion                                        #
# ----------------------------------------------------------------------------- #

def strat_29(pc, params=None):
    """Rolling OLS residual of each pair against the equal-weight basket; long
    the most oversold residual, exit on normalisation."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    closes = np.column_stack([pc[s]["close"] for s in syms])
    basket = closes.mean(axis=1)
    port = Portfolio(max_positions=2)
    z_by_sym = {}
    for s in syms:
        _, resid = rolling_ols(pc[s]["close"], basket, 168)
        z_by_sym[s] = rolling_z(resid, 50)
    for i in range(200, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        scores = []
        for s in syms:
            zi = z_by_sym[s][i]
            if np.isnan(zi):
                continue
            scores.append((zi, s))
        if not scores:
            continue
        scores.sort(key=lambda t: (t[0], t[1]))
        worst_z, worst_s = scores[0]
        if worst_z < -2.0 and worst_s not in port.positions:
            _open(port, worst_s, pc, i, eq)
        elif worst_s in port.positions:
            zs = {sym: z for z, sym in scores}
            myz = zs.get(worst_s, np.nan)
            if np.isnan(myz) or myz > -0.5:
                port.close_position(worst_s, marks[worst_s], ts, "residual-normalised")
            else:
                _trail_or_stop(port, worst_s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 30 Correlation-Hedged Spread (SOL vs AVAX)                                     #
# ----------------------------------------------------------------------------- #

def strat_30(pc, params=None):
    """Rolling-beta residual of SOL on AVAX; long the spread when oversold,
    short the hedge when rich."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    if "SOL/USDC" not in pc or "AVAX/USDC" not in pc:
        return Portfolio()
    sol = pc["SOL/USDC"]["close"]
    ava = pc["AVAX/USDC"]["close"]
    port = Portfolio(max_positions=2, max_total_exposure=2.0)
    _, resid = rolling_ols(sol, ava, 168)
    z = rolling_z(resid, 50)
    for i in range(200, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        zi = z[i]
        if np.isnan(zi):
            continue
        have_sol = "SOL/USDC" in port.positions
        have_ava = "AVAX/USDC" in port.positions
        if zi < -1.8 and not have_sol:
            _open(port, "SOL/USDC", pc, i, eq)
            if not have_ava:
                _open_short(port, "AVAX/USDC", pc, i, eq)
        elif zi > -0.2:
            for s in ("SOL/USDC", "AVAX/USDC"):
                if s in port.positions:
                    port.close_position(s, marks[s], ts, "spread-flat")
        _trail_or_stop(port, "SOL/USDC", pc, i)
        _trail_or_stop(port, "AVAX/USDC", pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 31 Chandelier Exit (22-bar high - 3xATR)                                      #
# ----------------------------------------------------------------------------- #

def strat_31(pc, params=None):
    """Enter on a new 22-bar closing high; trail the stop at the close minus
    3xATR (Chandelier)."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(40, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            hh = pc[s]["close_high22"][i]
            atr_v = pc[s]["atr14"][i]
            if np.isnan(hh) or np.isnan(atr_v):
                continue
            in_pos = s in port.positions
            if marks[s] >= hh and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                pos = port.positions[s]
                chandelier = marks[s] - 3 * atr_v
                if chandelier > pos.stop_price:
                    pos.stop_price = chandelier
                if float(pc[s]["low"][i]) <= pos.stop_price:
                    port.close_position(s, pos.stop_price, ts, "chandelier-stop")
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 32 Historical Volatility Ratio Expansion                                       #
# ----------------------------------------------------------------------------- #

def strat_32(pc, params=None):
    """Enter when HV(30)/HV(50) expands above 1.15 and price is above EMA(20);
    exit when the ratio contracts below 1.0."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(60, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            hv30 = pc[s]["hv30"][i]
            hv50 = pc[s]["hv50"][i]
            e20 = pc[s]["ema20"][i]
            if np.isnan(hv30) or np.isnan(hv50) or np.isnan(e20) or hv50 <= 0:
                continue
            ratio = hv30 / hv50
            in_pos = s in port.positions
            if ratio > 1.15 and marks[s] > e20 and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos and ratio < 1.0:
                port.close_position(s, marks[s], ts, "vol-contract")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 33 Narrow Range 7 (NR7) Breakout                                              #
# ----------------------------------------------------------------------------- #

def strat_33(pc, params=None):
    """Enter when the current bar is the narrowest range of the last 7 bars and
    the close breaks the prior bar's high."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(20, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            h = pc[s]["high"]
            l = pc[s]["low"]
            rng = h[i - 6:i + 1] - l[i - 6:i + 1]
            is_nr7 = rng[-1] <= rng.min() + 1e-12
            prev_high = h[i - 1]
            in_pos = s in port.positions
            if is_nr7 and marks[s] > prev_high and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 34 Volume-Surge Momentum Breakout                                              #
# ----------------------------------------------------------------------------- #

def strat_34(pc, params=None):
    """Enter when volume exceeds 2x its 20-bar average AND the close takes out
    the prior bar's high."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(30, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            vs = pc[s]["vol_sma20"][i]
            if np.isnan(vs) or vs <= 0:
                continue
            surge = pc[s]["volume"][i] > 2.0 * vs
            prev_high = pc[s]["high"][i - 1]
            in_pos = s in port.positions
            if surge and marks[s] > prev_high and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 35 Linear Regression Channel Breakout                                           #
# ----------------------------------------------------------------------------- #

def strat_35(pc, params=None):
    """Enter when the close breaks above the upper 2-sigma regression channel;
    exit when it closes back below the channel mid."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(60, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            up = pc[s]["lr_up"][i]
            mid = pc[s]["lr_mid"][i]
            if np.isnan(up) or np.isnan(mid):
                continue
            in_pos = s in port.positions
            if marks[s] > up and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos and marks[s] < mid:
                port.close_position(s, marks[s], ts, "below-channel")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 36 Inverse-Vol Weighting with 48h Momentum Gate                                #
# ----------------------------------------------------------------------------- #

def strat_36(pc, params=None):
    """Risk-parity weights (1/vol), but only for pairs with positive 48h
    momentum; rebalance weekly and drop names that fail the gate."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    rebal = 168
    last = -rebal
    total_budget = 0.02
    for i in range(60, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            keep = [s for s in syms if pc[s]["ret48"][i] > 0]
            if not keep:
                keep = sorted(syms, key=lambda s: (-pc[s]["ret48"][i], s))[:2]
            inv = {}
            for s in keep:
                v = pc[s]["hv50"][i]
                if np.isnan(v) or v <= 0:
                    v = 0.5
                inv[s] = 1.0 / v
            tot = sum(inv.values())
            if tot <= 0:
                continue
            for s in list(port.positions):
                if s not in inv:
                    port.close_position(s, marks[s], ts, "gate-off")
            for s in keep:
                if s not in port.positions:
                    _open(port, s, pc, i, eq, risk_pct=total_budget * (inv[s] / tot))
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 37 Rolling-Sharpe Ranking Rotation                                             #
# ----------------------------------------------------------------------------- #

def strat_37(pc, params=None):
    """Rank pairs by 168-bar rolling Sharpe (mean return / std); hold top 2."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=2)
    rebal = 168
    last = -rebal
    for i in range(200, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            scores = {}
            for s in syms:
                mu = pc[s]["ret_mean168"][i]
                sd = pc[s]["ret_std168"][i]
                if np.isnan(mu) or np.isnan(sd) or sd <= 0:
                    continue
                scores[s] = mu / sd
            order = [s for s, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))]
            _rotate(port, pc, i, eq, order, ts, marks, 2)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 38 Inverse-Drawdown Defensive Rotation                                         #
# ----------------------------------------------------------------------------- #

def strat_38(pc, params=None):
    """Rank pairs by trailing 720-bar drawdown (least negative first) and hold
    the top 3 - a purely defensive rotation."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=3)
    rebal = 168
    last = -rebal
    for i in range(760, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            scores = {}
            for s in syms:
                mx = pc[s]["max720"][i]
                if np.isnan(mx) or mx <= 0:
                    continue
                scores[s] = marks[s] / mx - 1.0
            order = [s for s, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))]
            _rotate(port, pc, i, eq, order, ts, marks, 3)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 39 Correlation-Avoidance Momentum Rotation                                     #
# ----------------------------------------------------------------------------- #

def strat_39(pc, params=None):
    """From the top momentum candidates, hold the pair least correlated with
    what is already in the book (correlation-aware diversification)."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=2)
    rebal = 168
    last = -rebal
    from indicators import rolling_corr
    for i in range(200, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            scores = {s: pc[s]["ret48"][i] for s in syms}
            cands = [s for s, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))][:4]
            picked = []
            for s in cands:
                if len(picked) >= 2:
                    break
                if not picked:
                    picked.append(s)
                    continue
                best_c = None
                best_r = None
                for c in cands:
                    if c in picked:
                        continue
                    r = rolling_corr(pc[s]["close"], pc[c]["close"], 168)[i]
                    if np.isnan(r):
                        r = 0.0
                    if best_r is None or r < best_r:
                        best_r = r
                        best_c = c
                if best_c is not None:
                    picked.append(best_c)
            _rotate(port, pc, i, eq, picked, ts, marks, 2)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# 40 Portfolio Volatility Targeting (Exposure Scaling)                           #
# ----------------------------------------------------------------------------- #

def strat_40(pc, params=None):
    """Hold top-3 momentum names, but scale per-trade risk inversely to the
    realised basket volatility so the portfolio targets a constant vol."""
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=3)
    rebal = 168
    last = -rebal
    closes = np.column_stack([pc[s]["close"] for s in syms])
    basket = closes.mean(axis=1)
    basket_r = np.zeros_like(basket)
    basket_r[1:] = basket[1:] / basket[:-1] - 1
    for i in range(200, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            win = basket_r[max(0, i - 167):i + 1]
            sd = float(np.std(win, ddof=1)) if len(win) > 2 else 0.0
            realised = sd * math.sqrt(24 * 365)
            target = 0.45
            scale = 1.0
            if realised > 0:
                scale = min(2.0, max(0.25, target / realised))
            port.risk_per_trade = 0.01 * scale
            scores = {s: pc[s]["ret48"][i] for s in syms}
            order = [s for s, _ in sorted(scores.items(), key=lambda kv: (-kv[1], kv[0]))]
            _rotate(port, pc, i, eq, order, ts, marks, 3)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ----------------------------------------------------------------------------- #
# Registry                                                                       #
# ----------------------------------------------------------------------------- #

STRATEGIES_V3 = [
    ("MP-STRAT-21", "Supertrend Flip (ATR-Based Trend Flip)",
     "Trend / Momentum", strat_21),
    ("MP-STRAT-22", "Chande Momentum Oscillator (CMO-14) Cross",
     "Trend / Momentum", strat_22),
    ("MP-STRAT-23", "Aroon(25) Trend-Strength Crossover",
     "Trend / Momentum", strat_23),
    ("MP-STRAT-24", "Linear-Regression-Slope Cross-Sectional Ranking",
     "Trend / Momentum", strat_24),
    ("MP-STRAT-25", "Volume-Weighted MA(20) vs EMA(50) Trend",
     "Trend / Momentum", strat_25),
    ("MP-STRAT-26", "Triangular Residual Reversion (ETH-Hedged Alt Basket)",
     "Stat-Arb / Mean Reversion", strat_26),
    ("MP-STRAT-27", "Percentile-Rank Decile Reversal (24h)",
     "Stat-Arb / Mean Reversion", strat_27),
    ("MP-STRAT-28", "RSI(14) Classic 30/70 Reference Baseline",
     "Stat-Arb / Mean Reversion", strat_28),
    ("MP-STRAT-29", "Basket-Residual Long-Only Reversion (OLS)",
     "Stat-Arb / Mean Reversion", strat_29),
    ("MP-STRAT-30", "Correlation-Hedged Spread (SOL vs AVAX Residual)",
     "Stat-Arb / Mean Reversion", strat_30),
    ("MP-STRAT-31", "Chandelier Exit (22-Bar High - 3xATR)",
     "Volatility / Breakout", strat_31),
    ("MP-STRAT-32", "Historical-Volatility Ratio Expansion (HV30/HV50)",
     "Volatility / Breakout", strat_32),
    ("MP-STRAT-33", "Narrow Range 7 (NR7) Breakout",
     "Volatility / Breakout", strat_33),
    ("MP-STRAT-34", "Volume-Surge Momentum Breakout (2x Avg)",
     "Volatility / Breakout", strat_34),
    ("MP-STRAT-35", "Linear Regression Channel Breakout (48, +/-2 sigma)",
     "Volatility / Breakout", strat_35),
    ("MP-STRAT-36", "Inverse-Vol Weighting with 48h Momentum Gate",
     "Risk Parity / Rotation", strat_36),
    ("MP-STRAT-37", "Rolling-Sharpe(168) Ranking Rotation",
     "Risk Parity / Rotation", strat_37),
    ("MP-STRAT-38", "Inverse-Drawdown Defensive Rotation",
     "Risk Parity / Rotation", strat_38),
    ("MP-STRAT-39", "Correlation-Avoidance Momentum Rotation",
     "Risk Parity / Rotation", strat_39),
    ("MP-STRAT-40", "Portfolio Volatility Targeting (Exposure Scaling)",
     "Risk Parity / Rotation", strat_40),
]
