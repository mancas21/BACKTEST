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


# -- JUP regime engine (ported from the MISTRAL derivation) --------------------
def _funding_gate_long(b, threshold=4e-5, median_n=3):
    """Causal funding gate: median of last `median_n` settlements < threshold.
    Only settlements known at the bar are used (merge_asof backward).

    A missing or unreadable funding file is an ERROR, not an open gate: the
    gate used to pass silently, so a JUP result could be produced with no
    funding filter at all. Bars before the first settlement stay open."""
    import json
    from pathlib import Path
    p = Path(__file__).parent / "data" / "binance_funding" / f"{b.symbol}_funding.json"
    if not p.is_file():
        raise FileNotFoundError(f"jup_regime needs the funding file {p}; without it the gate would be open")
    raw = json.loads(p.read_text())
    f = pd.Series({int(x["t"]): float(x["r"]) for x in raw}).sort_index()
    f3 = f.rolling(median_n, min_periods=1).median()
    frm = pd.DataFrame({"ts": f3.index.values.astype("int64"), "v": f3.values})
    al = pd.merge_asof(pd.DataFrame({"ts": b.ts.astype("int64")}), frm,
                       on="ts", direction="backward")
    v = al["v"].to_numpy()
    return np.where(np.isnan(v), True, v < threshold)


@strategy
def jup_regime(b, hh_n=30, cvd_n=96, vwap_n=48, fund_max=4e-5,
               stop_atr=3.0, trail_atr=3.0):
    """JUP long-only regime engine: Donchian(N) breakout OR EMA20/50 bull cross
    in the 14-17 UTC session, gated by close>VWAP(48), CVD z(96)>0 and real
    funding median-3 < 4e-5. Stop 3 ATR, chandelier trail 3 ATR.
    Ported from 'Estrategia JUP regime engine, deriv-MISTRAL.txt' (cards 901/902)."""
    close, high, low, vol = b.close, b.high, b.low, b.volume
    a = b.atr(14)
    # rolling VWAP of typical price (causal, includes the current bar)
    tp = (high + low + close) / 3.0
    pv = pd.Series(tp * vol).rolling(int(vwap_n), min_periods=int(vwap_n)).sum().to_numpy()
    vv = pd.Series(vol).rolling(int(vwap_n), min_periods=int(vwap_n)).sum().to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        vwap = pv / np.where(vv > 0, vv, np.nan)
    rng = np.where(high - low > 0, high - low, np.nan)
    clv = ((close - low) - (high - close)) / rng
    cvd = pd.Series(clv * vol).rolling(int(cvd_n), min_periods=int(cvd_n)).sum().to_numpy()
    cmean = pd.Series(cvd).rolling(int(cvd_n), min_periods=int(cvd_n)).mean().to_numpy()
    csd = pd.Series(cvd).rolling(int(cvd_n), min_periods=int(cvd_n)).std(ddof=0).to_numpy()
    with np.errstate(divide="ignore", invalid="ignore"):
        cvd_z = (cvd - cmean) / np.where(csd > 0, csd, np.nan)
    f_long = _funding_gate_long(b, fund_max)
    e20, e50 = b.ema(20), b.ema(50)
    ts = pd.to_datetime(b.ts, unit="ms", utc=True)
    win = np.isin(ts.hour, [14, 15, 16, 17])

    base = (close > vwap) & (cvd_z > 0) & f_long & (a > 0)
    donch = (close > b.prev(b.highest(int(hh_n)))) & base
    ema = (e20 > e50) & (b.prev(e20) <= b.prev(e50)) & base & win
    entry = donch | ema

    # Causal chandelier trailing stop. The engine has no trail_dist; it accepts
    # a per-bar `stop` price level and checks intrabar touches, so we keep the
    # position flat on the bar the trail is hit (letting the engine fill the
    # stop) and allow a fresh entry on the next signal -- the source's behavior.
    n = len(b)
    pos = np.zeros(n, dtype=float)
    stop_levels = np.full(n, np.nan)
    in_pos = False
    sl = np.nan
    # Causal order within a bar: the stop in force on bar i is the one set by
    # bars < i. Bar i's low is checked against that stop FIRST; only then does
    # bar i's close ratchet the trail for the next bar. (The entry bar's close
    # sets the initial stop; the position is first exposed to a stop check on
    # the following bar.)
    for i in range(n):
        if in_pos:
            if low[i] <= sl:                    # stop from bars < i was hit
                in_pos = False
                stop_levels[i] = sl
                continue
            pos[i] = 1.0
            cand = close[i] - trail_atr * a[i]  # ratchet with this bar's close
            if cand > sl:
                sl = cand
            stop_levels[i] = sl
        elif entry[i] and np.isfinite(a[i]):
            in_pos = True
            sl = close[i] - stop_atr * a[i]
            stop_levels[i] = sl
            pos[i] = 1.0
    return {"pos": pos, "stop": stop_levels, "stop_dist": stop_atr * a}


# -- Keltner channel breakout (SPY daily, long-only), ported from keltner_spy_strategy.py --
@strategy
def keltner_spy(b, period=30, mult=1.1):
    """Enter long when close > upper band (mid + mult*ATR); exit when close < midline
    (SMA of typical price over `period`). ATR is Wilder with `period`. Decisions use the
    bar's own close; the engine fills at the next open (the source filled at the signal
    close). Reference point of the source: period=30, mult=1.1."""
    high, low, close = b.high, b.low, b.close
    tp = (high + low + close) / 3.0
    mid = pd.Series(tp).rolling(int(period)).mean().to_numpy()
    pc = np.concatenate(([np.nan], close[:-1]))
    tr = np.fmax(high - low, np.fmax(np.abs(high - pc), np.abs(low - pc)))   # fmax ignores the NaN
    atr = pd.Series(tr).ewm(alpha=1.0 / int(period), adjust=False, min_periods=int(period)).mean().to_numpy()
    upper = mid + float(mult) * atr
    state = np.where(close > upper, 1.0, np.where(close < mid, 0.0, np.nan))   # exit wins ties
    return {"pos": np.nan_to_num(b.ffill(state), nan=0.0)}
