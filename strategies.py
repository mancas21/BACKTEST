"""strategies.py -- every strategy is one small function.

A strategy receives the bars `b` and its own parameters, and returns a dict:

    pos           (required) the position wanted at the close of each bar: +1, -1 or 0
    stop_dist     distance from the entry price to the stop: a number, or one value
                  per bar (e.g. 3 * b.atr(14)); it is frozen at entry
    target_dist   the same for the target
    stop, target  a price level per bar, for trailing stops; NaN = no level
    max_bars      time stop: leave at the open after this many bars

Indicators on the bars: b.sma(n) b.ema(n) b.rsi(n) b.atr(n) b.stdev(n) b.highest(n) b.lowest(n).
Helpers: b.prev(x) shifts one bar back (no look-ahead); b.ffill(x) carries the last value on.

To add a strategy, add a function here. Nothing else to register.
"""
import numpy as np
import pandas as pd

STRATEGIES = {}


def strategy(fn):
    STRATEGIES[fn.__name__] = fn
    return fn


def position(up, down=None):
    """+1 where `up`, -1 where `down`, 0 elsewhere. NaN compares False, so warm-up bars stay flat."""
    if down is None:
        return np.where(up, 1.0, 0.0)
    return np.where(up, 1.0, np.where(down, -1.0, 0.0))


# -- baseline and control -------------------------------------------------------
@strategy
def hold_perp(b):
    """Buy at the first bar and never sell: a long PERP, so it pays funding. Held for years on an alt it bleeds to zero."""
    return {"pos": np.ones(len(b))}


@strategy
def never(b):
    """Never trades. The zero every other number is measured against."""
    return {"pos": np.zeros(len(b))}


@strategy
def random(b, seed=1, flip_every=500):
    """A control, not a strategy: a random position that changes every ~N bars. It must FAIL."""
    rng = np.random.default_rng(seed)
    change = rng.random(len(b)) < 1.0 / flip_every
    want = np.where(rng.integers(0, 2, len(b)) == 1, 1.0, -1.0)
    return {"pos": np.nan_to_num(b.ffill(np.where(change, want, np.nan)), nan=0.0)}


# -- trend ------------------------------------------------------------------------
@strategy
def ema_cross(b, fast=21, slow=100, short=False):
    """Long when the fast EMA is above the slow one (and short below it, if `short`)."""
    f, s = b.ema(fast), b.ema(slow)
    return {"pos": position(f > s, (f < s) if short else None)}


@strategy
def macd_cross(b, fast=12, slow=26, signal=9, short=False):
    """Long when the MACD line is above its signal line (and short below, if `short`)."""
    macd = b.ema(fast) - b.ema(slow)
    sig = pd.Series(macd).ewm(span=signal, adjust=False).mean().to_numpy()
    return {"pos": position(macd > sig, (macd < sig) if short else None)}


@strategy
def momentum(b, lookback=90, short=False):
    """Long when the close is above where it was `lookback` bars ago (short below, if `short`)."""
    past = np.full(len(b), np.nan)                  # the close `lookback` bars ago
    past[lookback:] = b.close[:-lookback]
    return {"pos": position(b.close > past, (b.close < past) if short else None)}


@strategy
def donchian(b, entry=55, exit=20, atr_n=14, atr_mult=3.0):
    """Buy the break of the N-bar high; leave on the break of the M-bar low or at an ATR stop."""
    enter = b.close > b.prev(b.highest(entry))
    leave = b.close < b.prev(b.lowest(exit))
    pos = np.nan_to_num(b.ffill(np.where(leave, 0.0, np.where(enter, 1.0, np.nan))), nan=0.0)
    return {"pos": pos, "stop_dist": atr_mult * b.atr(atr_n)}


@strategy
def supertrend(b, atr_n=10, mult=3.0, short=False):
    """Follow the Supertrend line: long while the close stays above it (short while below, if `short`)."""
    atr = b.atr(atr_n)
    n = len(b)
    upper = ((b.high + b.low) / 2.0 + mult * atr).tolist()
    lower = ((b.high + b.low) / 2.0 - mult * atr).tolist()
    close = b.close.tolist()
    fu, fl, direction = [upper[0]], [lower[0]], [1]
    for i in range(1, n):
        u = upper[i] if (upper[i] < fu[-1] or close[i - 1] > fu[-1]) else fu[-1]
        lo = lower[i] if (lower[i] > fl[-1] or close[i - 1] < fl[-1]) else fl[-1]
        if direction[-1] == 1:                        # was below the line: flip up when the close clears it
            d = -1 if close[i] > u else 1
        else:                                         # was above it: flip down when the close loses it
            d = 1 if close[i] < lo else -1
        fu.append(u)
        fl.append(lo)
        direction.append(d)
    return {"pos": position(np.array(direction) == -1, np.array(direction) == 1 if short else None)}


# -- mean reversion ------------------------------------------------------------------
@strategy
def rsi_reversion(b, n=2, buy=10, sell=60, atr_n=14, atr_mult=3.0):
    """Buy after a short-term oversold reading; leave when the RSI is above `sell` or at an ATR stop."""
    r = b.rsi(n)
    pos = np.nan_to_num(b.ffill(np.where(r > sell, 0.0, np.where(r < buy, 1.0, np.nan))), nan=0.0)
    return {"pos": pos, "stop_dist": atr_mult * b.atr(atr_n)}


@strategy
def bb_reversion(b, n=20, k=2.0, short=False):
    """Buy a close below the lower Bollinger band, leave at the moving average (mirror for shorts)."""
    mid, sd = b.sma(n), b.stdev(n)
    long_pos = np.nan_to_num(b.ffill(np.where(b.close >= mid, 0.0,
                                              np.where(b.close < mid - k * sd, 1.0, np.nan))), nan=0.0)
    if not short:
        return {"pos": long_pos}
    short_pos = np.nan_to_num(b.ffill(np.where(b.close <= mid, 0.0,
                                               np.where(b.close > mid + k * sd, 1.0, np.nan))), nan=0.0)
    return {"pos": long_pos - short_pos}


@strategy
def dip_buy(b, drop=0.05, atr_n=14, atr_mult=3.0, max_bars=72):
    """Buy a fall of `drop` from the close 24 bars ago; leave when half of it is recovered, at the time stop or at an ATR stop."""
    past = np.full(len(b), np.nan)
    past[24:] = b.close[:-24]
    pos = np.nan_to_num(b.ffill(np.where(b.close / past - 1.0 > -drop / 2.0, 0.0,
                                         np.where(b.close / past - 1.0 < -drop, 1.0, np.nan))), nan=0.0)
    return {"pos": pos, "stop_dist": atr_mult * b.atr(atr_n), "max_bars": max_bars}
