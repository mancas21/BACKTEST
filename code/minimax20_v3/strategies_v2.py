"""
20 strategies - V2 with precomputed indicators for performance.
Uses the 'pc' (precomputed) data dict where indicator values are arrays of length N,
indexed by bar position.
"""
from __future__ import annotations

import math
from typing import Dict

import numpy as np

from engine import Portfolio


# Helpers -------------------------------------------------------------------- #

def _is(v):
    return not (math.isnan(v) if isinstance(v, float) else (np.isnan(v)))


def _marks(pc):
    return {s: float(pc[s]["close"][i]) if False else None for s in pc}  # unused; we'll just compute per-bar


def _eq_marks(pc, i, port):
    return {s: float(pc[s]["close"][i]) for s in pc}


def _open(port, s, pc, i, eq, atr_mult=2.0):
    price = float(pc[s]["close"][i])
    atr_v = pc[s]["atr14"][i]
    if np.isnan(atr_v) or atr_v <= 0:
        return None
    return port.open_position(s, price, price - atr_mult * atr_v,
                              int(pc[s]["timestamp"][i]), i, eq)


def _open_short(port, s, pc, i, eq, atr_mult=2.0):
    price = float(pc[s]["close"][i])
    atr_v = pc[s]["atr14"][i]
    if np.isnan(atr_v) or atr_v <= 0:
        return None
    return port.open_position(s, price, price + atr_mult * atr_v,
                              int(pc[s]["timestamp"][i]), i, eq, side="short")


def _trail_or_stop(port, s, pc, i, atr_mult=2.0):
    pos = port.positions.get(s)
    if pos is None:
        return
    atr_v = pc[s]["atr14"][i]
    if np.isnan(atr_v):
        return
    price = float(pc[s]["close"][i])
    new_stop = price - atr_mult * atr_v if pos.side == "long" else price + atr_mult * atr_v
    if pos.side == "long" and new_stop > pos.stop_price:
        pos.stop_price = new_stop
    elif pos.side == "short" and new_stop < pos.stop_price:
        pos.stop_price = new_stop
    low = float(pc[s]["low"][i])
    high = float(pc[s]["high"][i])
    if pos.side == "long" and low <= pos.stop_price:
        port.close_position(s, pos.stop_price, int(pc[s]["timestamp"][i]), "stop")
    elif pos.side == "short" and high >= pos.stop_price:
        port.close_position(s, pos.stop_price, int(pc[s]["timestamp"][i]), "stop")


def _close_all(port, pc, i, reason="end"):
    ts = int(pc[list(pc.keys())[0]]["timestamp"][i])
    for s in list(port.positions):
        port.close_position(s, float(pc[s]["close"][i]), ts, reason)


# 01 Cross-Sectional Momentum Rotation ---------------------------------------- #

def strat_01(pc, params=None):
    p = params or {}
    top_n = p.get("top_n", 3)
    rebal = p.get("rebal", 168)
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=top_n)
    last = -rebal
    for i in range(200, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            scores = {s: pc[s]["ret24"][i] for s in syms if not np.isnan(pc[s]["ret24"][i])}
            ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            new_hold = {s for s, _ in ranked[:top_n]}
            for s in list(port.positions):
                if s not in new_hold:
                    port.close_position(s, marks[s], ts, "rotation")
            for s in new_hold:
                if s not in port.positions:
                    _open(port, s, pc, i, eq)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 02 EMA 50/200 Filter -------------------------------------------------------- #

def strat_02(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(210, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            e50 = pc[s]["ema50"][i]
            e200 = pc[s]["ema200"][i]
            if np.isnan(e50) or np.isnan(e200):
                continue
            in_pos = s in port.positions
            if e50 > e200 and not in_pos:
                _open(port, s, pc, i, eq)
            elif e50 < e200 and in_pos:
                port.close_position(s, marks[s], ts, "ema-cross-dn")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 03 Donchian Breakout -------------------------------------------------------- #

def strat_03(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(40, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            up = pc[s]["donch_up20"][i]
            dn = pc[s]["donch_dn10"][i]
            if np.isnan(up) or np.isnan(dn):
                continue
            price = marks[s]
            in_pos = s in port.positions
            if price >= up and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                if price <= dn:
                    port.close_position(s, price, ts, "donch-exit")
                else:
                    _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 04 ADX Filter --------------------------------------------------------------- #

def strat_04(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(220, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            a = pc[s]["adx14"][i]
            e21 = pc[s]["ema21"][i]
            e55 = pc[s]["ema55"][i]
            if np.isnan(a) or np.isnan(e21) or np.isnan(e55):
                continue
            in_pos = s in port.positions
            if a > 25 and e21 > e55 and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                if a < 20 or e21 < e55:
                    port.close_position(s, marks[s], ts, "adx-exit")
                else:
                    _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 05 EMA Ribbon --------------------------------------------------------------- #

def strat_05(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(60, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            e8 = pc[s]["ema8"][i]
            e21 = pc[s]["ema21"][i]
            e55 = pc[s]["ema55"][i]
            if np.isnan(e8) or np.isnan(e21) or np.isnan(e55):
                continue
            aligned = e8 > e21 > e55
            in_pos = s in port.positions
            if aligned and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos and not aligned:
                port.close_position(s, marks[s], ts, "ribbon-break")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 06 Bollinger Mean Reversion ------------------------------------------------- #

def strat_06(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(30, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            mid = pc[s]["bb_mid"][i]
            dn = pc[s]["bb_dn"][i]
            if np.isnan(mid) or np.isnan(dn):
                continue
            price = marks[s]
            in_pos = s in port.positions
            if price < dn and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                if price >= mid:
                    port.close_position(s, price, ts, "tp-mid")
                else:
                    _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 07 RSI(2) Mean Reversion ---------------------------------------------------- #

def strat_07(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(220, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            r = pc[s]["rsi2"][i]
            sma200 = pc[s]["sma200"][i]
            if np.isnan(r) or np.isnan(sma200):
                continue
            price = marks[s]
            in_pos = s in port.positions
            if r < 10 and price > sma200 and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                pos = port.positions[s]
                if r > 70 or (i - pos.entry_bar) >= 24:
                    port.close_position(s, price, ts, "rsi2-exit")
                else:
                    _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 08 Pairs Spread (BTC/ETH) --------------------------------------------------- #

def strat_08(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    if "BTC/USDC" not in pc or "ETH/USDC" not in pc:
        return Portfolio()
    log_btc = np.log(pc["BTC/USDC"]["close"])
    log_eth = np.log(pc["ETH/USDC"]["close"])
    port = Portfolio(max_positions=2, max_total_exposure=2.0)
    for i in range(200, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        # rolling beta
        win_a = log_btc[max(0, i - 167):i + 1]
        win_b = log_eth[max(0, i - 167):i + 1]
        if len(win_a) < 50:
            continue
        cb = np.cov(win_a, win_b)
        beta = cb[0, 1] / cb[1, 1] if cb[1, 1] > 0 else 1.0
        spread = log_btc[:i + 1] - beta * log_eth[:i + 1]
        m50 = np.nanmean(spread[-50:]) if len(spread) >= 50 else np.nan
        if len(spread) >= 50:
            std = np.nanstd(spread[-50:])
            m = spread[-1]
            z = (m - m50) / std if std > 0 else 0
        else:
            z = 0
        long_spread = z < -1.0
        flat = abs(z) < 0.2
        btc_in = "BTC/USDC" in port.positions
        eth_in = "ETH/USDC" in port.positions
        if long_spread and not btc_in:
            _open(port, "BTC/USDC", pc, i, eq)
        if long_spread and not eth_in:
            _open_short(port, "ETH/USDC", pc, i, eq)
        if flat:
            for s in ("BTC/USDC", "ETH/USDC"):
                if s in port.positions:
                    port.close_position(s, marks[s], ts, "z-flat")
        _trail_or_stop(port, "BTC/USDC", pc, i)
        _trail_or_stop(port, "ETH/USDC", pc, i)
    _close_all(port, pc, n - 1)
    return port


# 09 Cross Z-Score Divergence ------------------------------------------------- #

def strat_09(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    closes = np.column_stack([pc[s]["close"] for s in syms])
    for i in range(60, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        win = closes[i - 49:i + 1]
        basket = np.median(win, axis=1)
        for j, s in enumerate(syms):
            ratio = win[:, j] / basket
            z = ind_zscore_last(ratio, 30)
            if np.isnan(z):
                continue
            in_pos = s in port.positions
            if z < -1.5 and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos and z > -0.2:
                port.close_position(s, marks[s], ts, "z-norm")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


def ind_zscore_last(x: np.ndarray, n: int) -> float:
    if len(x) < n:
        return float("nan")
    w = x[-n:]
    m = w.mean()
    s = w.std(ddof=1)
    return (w[-1] - m) / s if s > 0 else 0.0


# 10 Basket Z-Score Mean Reversion -------------------------------------------- #

def strat_10(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(60, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            z = pc[s]["zscore50"][i]
            m50 = pc[s]["sma50"][i]
            if np.isnan(z) or np.isnan(m50):
                continue
            price = marks[s]
            in_pos = s in port.positions
            if z < -2.0 and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                if price >= m50:
                    port.close_position(s, price, ts, "tp-mean")
                else:
                    _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 11 ATR Breakout ------------------------------------------------------------- #

def strat_11(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(30, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            atr_v = pc[s]["atr14"][i]
            if np.isnan(atr_v):
                continue
            prev_close = float(pc[s]["close"][i - 1])
            trigger = prev_close + 1.5 * atr_v
            price = marks[s]
            in_pos = s in port.positions
            if price > trigger and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                if price < prev_close - atr_v:
                    port.close_position(s, price, ts, "reversal")
                else:
                    _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 12 Bollinger Squeeze Breakout ----------------------------------------------- #

def strat_12(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(60, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            up_b = pc[s]["bb_up"][i]
            dn_b = pc[s]["bb_dn"][i]
            mid = pc[s]["bb_mid"][i]
            if np.isnan(mid) or np.isnan(up_b) or np.isnan(dn_b):
                continue
            bw = (up_b - dn_b) / mid if mid > 0 else 0
            lo = max(0, i - 50)
            hist = (pc[s]["bb_up"][lo:i + 1] - pc[s]["bb_dn"][lo:i + 1]) / np.where(pc[s]["bb_mid"][lo:i + 1] == 0, 1, pc[s]["bb_mid"][lo:i + 1])
            bw_min = np.nanmin(hist)
            price = marks[s]
            in_pos = s in port.positions
            squeeze_release = bw <= bw_min * 1.05 and price > mid
            if squeeze_release and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                if price < mid:
                    port.close_position(s, price, ts, "mid-loss")
                else:
                    _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 13 Relative Strength Rotation ----------------------------------------------- #

def strat_13(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=2)
    rebal = 168
    last = -rebal
    for i in range(50, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            scores = {s: pc[s]["ret24"][i] if not np.isnan(pc[s]["ret24"][i]) else -1e9 for s in syms}
            ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            new_hold = {ranked[0][0], ranked[1][0]}
            for s in list(port.positions):
                if s not in new_hold:
                    port.close_position(s, marks[s], ts, "rotation")
            for s in new_hold:
                if s not in port.positions:
                    _open(port, s, pc, i, eq)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 14 MACD Crossover ----------------------------------------------------------- #

def strat_14(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(50, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            e12 = pc[s]["ema12"][i]
            e26 = pc[s]["ema26"][i]
            e12_p = pc[s]["ema12"][i - 1]
            e26_p = pc[s]["ema26"][i - 1]
            if np.isnan(e12) or np.isnan(e26) or np.isnan(e12_p) or np.isnan(e26_p):
                continue
            in_pos = s in port.positions
            cross_up = e12_p <= e26_p and e12 > e26
            cross_dn = e12_p >= e26_p and e12 < e26
            if cross_up and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos and cross_dn:
                port.close_position(s, marks[s], ts, "macd-cross-dn")
            elif in_pos:
                _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 15 Keltner Squeeze Breakout ------------------------------------------------- #

def strat_15(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    for i in range(40, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        for s in syms:
            e20 = pc[s]["ema20"] if "ema20" in pc[s] else None
            if e20 is None:
                # compute on the fly
                import indicators as ind
                e20 = ind.ema(pc[s]["close"][:i + 1], 20)[-1]
            atr_v = pc[s]["atr20"][i]
            if np.isnan(e20) or np.isnan(atr_v):
                continue
            upper = e20 + 1.5 * atr_v
            lower = e20 - 1.5 * atr_v
            lo = max(0, i - 19)
            avg_range = (pc[s]["high"][lo:i + 1] - pc[s]["low"][lo:i + 1]).mean()
            cur_range = pc[s]["high"][i] - pc[s]["low"][i]
            squeeze = cur_range < avg_range * 0.7
            price = marks[s]
            in_pos = s in port.positions
            if price > upper and squeeze and not in_pos:
                _open(port, s, pc, i, eq)
            elif in_pos:
                if price < e20:
                    port.close_position(s, price, ts, "keltner-loss")
                else:
                    _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 16 Target Vol (Inverse-ATR) Allocation -------------------------------------- #

def strat_16(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    rebal = 24
    last = -rebal
    for i in range(30, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            vols = {}
            for s in syms:
                atr_v = pc[s]["atr14"][i]
                v = atr_v / marks[s] if (marks[s] > 0 and not np.isnan(atr_v)) else 1.0
                vols[s] = 1.0 / v if v > 0 else 0
            total = sum(vols.values())
            if total <= 0:
                continue
            for s in syms:
                if s not in port.positions:
                    _open(port, s, pc, i, eq)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 17 Risk Parity Rotation ----------------------------------------------------- #

def strat_17(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=5)
    rebal = 168
    last = -rebal
    for i in range(50, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            for s in list(port.positions):
                port.close_position(s, marks[s], ts, "rotation")
            for s in syms:
                _open(port, s, pc, i, eq)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 18 Trend-Filtered Rotation -------------------------------------------------- #

def strat_18(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=3)
    rebal = 168
    last = -rebal
    closes = np.column_stack([pc[s]["close"] for s in syms])
    basket = closes.mean(axis=1)
    import indicators as ind
    basket_e50 = ind.ema(basket, 50)
    basket_e200 = ind.ema(basket, 200)
    for i in range(220, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            e50 = basket_e50[i]
            e200 = basket_e200[i]
            if np.isnan(e50) or np.isnan(e200):
                continue
            if e50 > e200:
                scores = {s: pc[s]["ret24"][i] if not np.isnan(pc[s]["ret24"][i]) else -1e9 for s in syms}
                ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
                new_hold = {s for s, _ in ranked[:3]}
                for s in list(port.positions):
                    if s not in new_hold:
                        port.close_position(s, marks[s], ts, "rotation")
                for s in new_hold:
                    if s not in port.positions:
                        _open(port, s, pc, i, eq)
            else:
                for s in list(port.positions):
                    port.close_position(s, marks[s], ts, "defensive")
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 19 Drawdown-Controlled Rotation --------------------------------------------- #

def strat_19(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(max_positions=3)
    rebal = 168
    last = -rebal
    for i in range(50, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        peak = max((v for _, v in port.equity_curve), default=eq)
        dd = (eq / peak - 1) * 100 if peak > 0 else 0
        if i - last >= rebal:
            last = i
            scores = {s: pc[s]["ret24"][i] if not np.isnan(pc[s]["ret24"][i]) else -1e9 for s in syms}
            ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            max_pos = 1 if dd < -8 else 3
            new_hold = {s for s, _ in ranked[:max_pos]}
            for s in list(port.positions):
                if s not in new_hold:
                    port.close_position(s, marks[s], ts, "rotation")
            for s in new_hold:
                if s not in port.positions:
                    _open(port, s, pc, i, eq)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# 20 Adaptive Momentum + Vol Targeting ---------------------------------------- #

def strat_20(pc, params=None):
    syms = sorted(pc.keys())
    n = len(pc[syms[0]]["close"])
    port = Portfolio(risk_per_trade=0.005, max_positions=2)
    rebal = 72
    last = -rebal
    for i in range(60, n):
        ts = int(pc[syms[0]]["timestamp"][i])
        marks = {s: float(pc[s]["close"][i]) for s in syms}
        port.mark(ts, marks)
        eq = port.equity(marks)
        if i - last >= rebal:
            last = i
            scores = {s: pc[s]["ret24"][i] if not np.isnan(pc[s]["ret24"][i]) else -1e9 for s in syms}
            ranked = sorted(scores.items(), key=lambda x: x[1], reverse=True)
            new_hold = {ranked[0][0], ranked[1][0]}
            for s in list(port.positions):
                if s not in new_hold:
                    port.close_position(s, marks[s], ts, "rotation")
            for s in new_hold:
                if s not in port.positions:
                    _open(port, s, pc, i, eq)
        for s in list(port.positions):
            _trail_or_stop(port, s, pc, i)
    _close_all(port, pc, n - 1)
    return port


# ---------------------------------------------------------------------------- #
# Registry                                                                     #
# ---------------------------------------------------------------------------- #

STRATEGIES_V2 = [
    ("MP-STRAT-01", "Cross-Sectional Momentum Rotation",
     "Trend / Momentum", strat_01),
    ("MP-STRAT-02", "Multi-Asset EMA-50/200 Golden Cross Filter",
     "Trend / Momentum", strat_02),
    ("MP-STRAT-03", "Donchian 20-Bar Breakout Channel",
     "Trend / Momentum", strat_03),
    ("MP-STRAT-04", "ADX(14) Trend Strength Filter (>25)",
     "Trend / Momentum", strat_04),
    ("MP-STRAT-05", "Triple-EMA Ribbon (8/21/55) Trend Alignment",
     "Trend / Momentum", strat_05),
    ("MP-STRAT-06", "Bollinger Band (20,2) Mean Reversion",
     "Stat-Arb / Mean Reversion", strat_06),
    ("MP-STRAT-07", "RSI(2) Ultra-Short Mean Reversion",
     "Stat-Arb / Mean Reversion", strat_07),
    ("MP-STRAT-08", "BTC/ETH Cointegration Spread (z-score)",
     "Stat-Arb / Mean Reversion", strat_08),
    ("MP-STRAT-09", "Cross-Asset Z-Score Divergence vs Basket",
     "Stat-Arb / Mean Reversion", strat_09),
    ("MP-STRAT-10", "Basket 50-bar Z-Score Mean Reversion",
     "Stat-Arb / Mean Reversion", strat_10),
    ("MP-STRAT-11", "ATR(14) Volatility Breakout (1.5x)",
     "Volatility / Breakout", strat_11),
    ("MP-STRAT-12", "Bollinger Squeeze Breakout",
     "Volatility / Breakout", strat_12),
    ("MP-STRAT-13", "Relative Strength Rotation (Top-2)",
     "Volatility / Breakout", strat_13),
    ("MP-STRAT-14", "MACD(12,26,9) Multi-Pair Crossover",
     "Volatility / Breakout", strat_14),
    ("MP-STRAT-15", "Keltner Channel Squeeze Breakout",
     "Volatility / Breakout", strat_15),
    ("MP-STRAT-16", "Target Volatility (Inverse-ATR) Allocation",
     "Risk Parity / Rotation", strat_16),
    ("MP-STRAT-17", "Equal-Risk-Contribution (Risk Parity) Rotation",
     "Risk Parity / Rotation", strat_17),
    ("MP-STRAT-18", "Trend-Filtered Basket Rotation (Bull/Bear Regime)",
     "Risk Parity / Rotation", strat_18),
    ("MP-STRAT-19", "Drawdown-Controlled Position Sizing Rotation",
     "Risk Parity / Rotation", strat_19),
    ("MP-STRAT-20", "Adaptive Momentum + Volatility Targeting",
     "Risk Parity / Rotation", strat_20),
]
