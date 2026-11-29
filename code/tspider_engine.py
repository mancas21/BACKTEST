"""tspider_engine.py -- TrendSpider Marketplace Strategies-100 campaign.

Source of record: code/tspider100_specs/ (specs.json = the store's own
condition-DSL text and exit tables for all 97 strategies, fetched
2026-11-27; matrix.json = the declared portability/symbol/timeframe triage;
CORPUS.txt = the human-readable rendering of the same texts).  80
strategies are declared PORTABLE / PORTABLE_DECL; 13 rely on
TrendSpider-custom indicators whose internals are not published (CHATS
x13 family, Weinstein, WVF-strat, Breakout&Fakeout, Pullback, MAVP, and
the five paid black boxes) -> NOT PORTABLE, never estimated; 2 need an
earnings calendar -> NO DATA; 2 are forex/futures with no source here.

Execution core: the audited `Book` of code/p100_screen_engine.py
(next-open entry fills, stop-first intrabar, gap fills at the open, funding
at real settlements, end-of-data force close) + `book_metrics` (the screen
battery fields, accounting invariant asserted inside).  This module adds
the indicator library, the DSL condition-tree parser (raises loudly on any
unrecognised leaf -- no silent fallbacks) and the TrendSpider-declared
execution loop.

DECLARED TRENDSPIDER CONVENTIONS (uniform across all 80 books, stated in
every artifact):
  * TF GRID: equities intraday bars are RTH-only, session-anchored at the
    9:30 open (5m base; every campaign tf is a multiple of 5 minutes from
    the open: 5/15/30/60/65/120/240).  Crypto books run on the repo's own
    24/7 klines.  Weekly/monthly derived from daily (Monday labels /
    month-start labels).
  * ENTRY: signal evaluated on bar close, fill at the NEXT bar's open
    (repo convention).  An opposite-side signal REVERSES at that open.
    No pyramiding: one position at a time; a repeat entry signal while in
    a position is ignored.
  * CLOSE-BASED EXITS: every exit marked "(after candle closes)" in the
    store, plus DSL exit conditions, plus "# Candles Passed" timeouts, are
    evaluated on bar close and fill AT THAT BAR'S CLOSE (declared).
  * LEVEL-BASED EXITS: TP/SL stated WITHOUT the suffix are intrabar LEVEL
    orders: fill at the level, stop-first on ambiguous bars (the stop
    binds first), gap-through fills at the open (repo convention).  For a
    long the binding intrabar stop is max(sl_level, trail_level); for a
    short min(sl_level, trail_level).
  * TRAILING STOP: close-anchored trail (declared): best_close since entry
    tracks each bar's close; level = best_close*(1-trail) long, inverse
    for shorts.  The anchor updates AFTER bar j's intrabar check (the
    level used DURING bar j is the one set at close j-1).  Close-based
    trailing (suffix) exits at close when close violates the level set
    from closes up to j-1.
  * "% gained/lost" = side-aware position return vs the entry FILL price
    (with slippage).
  * TIMEOUTS: "Exit after N candles" fires when j - entry_idx >= N (exit
    at that bar's close); the conditional form ("only if PnL < -3%")
    additionally requires position return <= -3%.
  * SESSION EXIT: the ORB-3R pair declares "all positions exit at the end
    of the session" -- force close at the last bar of each RTH day at its
    close.  Plain ORB's "Candle Time > 1500" is a DSL close-exit.
  * SIZING (uniform, declared): notional = 1x equity per position, no
    leverage, no invented stops; TrendSpider publishes no sizing.  Books
    without a % stop can draw down unboundedly -- that IS the book.
  * COSTS: crypto books (BTCUSDT/ETHUSDT) pay the repo regime 5 bps fee +
    0.5 bps slip per side (11 bps RT) AND funding at real settlements from
    data/binance_funding (funding_covers_bars recorded); equities pay the
    eqpack-declared equities regime 0.1 bps fee + 0.5 bps slip per side
    (1.2 bps RT, Alpaca zero-commission + SEC/TAF amortised + liquid-ETF
    spread).  The repo 11 bps RT and the zero-cost control are MEASURED
    inside every artifact as sensitivities (never as the verdict); the
    gates run on the primary regime only.
  * MULTI-TF: the one cross-timeframe book (SHOP 60m chart on D MACD)
    uses the daily indicator of the PREVIOUS COMPLETED day, forward-filled
    onto the intraday grid (causal; no forming-candle leakage).  Declared.
  * OPERATOR SEMANTICS (declared; TrendSpider publishes no arithmetic):
    Crosses up  : a[j] >  b[j] and a[j-1] <= b[j-1]   (close basis)
    Crosses down: a[j] <  b[j] and a[j-1] >= b[j-1]
    Break Through Up   : open[j] <= ref[j] and close[j] > ref[j]
    Break Through Down : open[j] >= ref[j] and close[j] < ref[j]
        (ref = the level series shifted by the stated "(N candles ago)")
    Touch X     : low[j] <= ref[j] <= high[j]
    Bounce Off X: touched and closed back on the origin side
    within range +-X%  : |close - ref| <= X/100 * ref
    "A >= B by at least X%": a >= b * (1 + X/100)   (<= for the inverse)
    Increased/Decreased: series rising/falling vs the previous bar,
        applied at the stated offset.
    "emerged" = active[j] and not active[j-1];  "active" = value[j].
  * CANDLE PATTERNS (declared geometry, no trend context): range=h-l,
    body=|c-o|, upper=h-max(o,c), lower=min(o,c)-l; Doji body<=0.1*range;
    Hammer lower>=2*body and upper<=body; InvertedHammer upper>=2*body
    and lower<=body; EngulfingBull prev-bearish + cur-bullish + cur body
    engulfs prev body; EngulfingBear mirror; HaramiBearish prev bullish
    body contains cur bearish body; HangingMan hammer geometry (shape
    only); GravestoneDoji body<=0.1r and lower<=0.1r; DragonflyDoji
    body<=0.1r and upper<=0.1r; KickerBull prev-bearish, open[j]>=open[j-1],
    cur bullish; KickerBear mirror; TweezerTop/Bottom equal highs/lows
    within 0.1% with the right bodies; InsideBar high<=prev high and
    low>=prev low.
  * INDICATOR DECLARATIONS: Smoothed MA = Wilder RMA; Zero-Lag EMA =
    ema(2c-c[lag], len), lag=(len-1)/2; HMA/DEMA/TEMA/ALMA/LSMA standard;
    MESA = Ehlers MAMA(0.5, 0.05) standard port; Hilbert Transform =
    TA-Lib HT_TRENDLINE (talib 0.7.1, declared); SAR = TA-Lib SAR;
    ATR Wilder (Keltner's atr_n uses the SMA style per its own params);
    RSI Wilder; Momentum(n) = close - close[n]; Stochastic (14,3,14,3) =
    K=SMA(raw14,3), D=SMA(K,3); Keltner = basis SMA(len) +-
    mult*ATR_SMA(atr_len); rolling VWAP (n, src) = sum(src*v,n)/sum(v,n);
    VWMA(n) = same on close; session TWAP = expanding mean of ohlc4 within
    each session, "Previous day" = previous session's final TWAP
    broadcast; Anchored OBV (week to date) = OBV reset at each ISO week;
    SuperTrend (iST "Ladder TR, sma") = declared standard SuperTrend with
    SMA-smoothed TR and the flip-reset; SUPERTREND(a,b) uses Wilder-
    smoothed TR (declared); TDI (21,34,1.618,1.618,2,7) = declared: Base
    SMA(RSI21,34) = "Slow MA", Mid SMA(RSI21,7) = "BB/Mid", BB/Up =
    Mid+1.618*stdev(RSI21,2); Ichimoku (9,26,26,52) with the +26 projected
    cloud; Vortex(20) standard; GMMA uses the spec's stated MA type;
    Volume (20, SMA) = the 20-SMA of volume; "VOLUME(20,SMA,bars),
    volume/sma" = raw volume vs its 20-SMA.
"""
import json
import os
import re
import sys

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)

from p100_screen_engine import (  # noqa: E402
    Book, book_metrics, funding_events)

ENGINE_VERSION = "tspider-1"
INIT = 10_000.0
FEE_EQ, SLIP_EQ = 0.00001, 0.00005     # 0.1 bps fee + 0.5 bps slip / side
FEE_REPO, SLIP_REPO = 0.0005, 0.0005   # 5 bps + 0.5 bps / side = 11 bps RT


# ─────────────────────────── indicators ──────────────────────────────────
def _rma(x, n):
    return pd.Series(np.asarray(x, float)).ewm(
        alpha=1.0 / float(n), adjust=False).mean().to_numpy()


def sma(x, n):
    return pd.Series(np.asarray(x, float)).rolling(int(n)).mean().to_numpy()


def ema(x, n):
    return pd.Series(np.asarray(x, float)).ewm(
        span=int(n), adjust=False).mean().to_numpy()


def smma(x, n):
    return _rma(x, n)


def dema(x, n):
    s = pd.Series(np.asarray(x, float)).ewm(span=int(n), adjust=False).mean()
    e2 = s.ewm(span=int(n), adjust=False).mean()
    return (2 * s - e2).to_numpy()


def tema(x, n):
    e1 = pd.Series(np.asarray(x, float)).ewm(span=int(n), adjust=False).mean()
    e2 = e1.ewm(span=int(n), adjust=False).mean()
    e3 = e2.ewm(span=int(n), adjust=False).mean()
    return (3 * e1 - 3 * e2 + e3).to_numpy()


def hma(x, n):
    n = int(n)
    n2 = max(1, n // 2)
    sq = max(1, int(np.sqrt(n)))
    s = pd.Series(np.asarray(x, float))
    raw = 2 * s.rolling(n2).mean() - s.rolling(n).mean()
    return raw.rolling(sq).mean().to_numpy()


def zlema(x, n):
    n = int(n)
    lag = (n - 1) // 2
    s = pd.Series(np.asarray(x, float))
    src = s if lag == 0 else (2 * s - s.shift(lag))
    return src.ewm(span=n, adjust=False).mean().to_numpy()


def alma(x, n, offset, sigma):
    n = int(n)
    m = offset * (n - 1)
    w = np.exp(-((np.arange(n) - m) ** 2) / (2 * (n / max(sigma, 1e-9)) ** 2))
    w = w / w.sum()
    return pd.Series(np.asarray(x, float)).rolling(n).apply(
        lambda v: float(np.dot(v, w)), raw=True).to_numpy()


def lsma(x, n):
    n = int(n)
    idx = np.arange(n, dtype=float)
    den = ((idx - idx.mean()) ** 2).sum()

    def _fit(v):
        b = ((idx - idx.mean()) * (v - v.mean())).sum() / den
        return float(v[-1] + b * (n - 1 - idx.mean()))
    return pd.Series(np.asarray(x, float)).rolling(n).apply(
        _fit, raw=True).to_numpy()


def mama(x, fast=0.5, slow=0.05):
    """MESA Adaptive (MAMA/FAMA) = TA-Lib MAMA (declared)."""
    import talib
    m_, f_ = talib.MAMA(np.asarray(x, float), fastlimit=fast,
                        slowlimit=slow)
    return m_, f_


def hilbert_trendline(close):
    import talib
    return talib.HT_TRENDLINE(np.asarray(close, float))


def atr(df, n=14, style="wilder"):
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    pc = np.roll(c, 1)
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    tr[0] = h[0] - l[0]
    return _rma(tr, int(n)) if style == "wilder" else sma(tr, int(n))


def sar(df, af_step=0.02, af_max=0.2):
    import talib
    return talib.SAR(df["high"].to_numpy(float), df["low"].to_numpy(float),
                     acceleration=af_step, maximum=af_max)


def rsi(x, n=14):
    x = np.asarray(x, float)
    d = np.diff(x, prepend=x[0])
    up = np.clip(d, 0, None)
    dn = np.clip(-d, 0, None)
    au, ad = _rma(up, int(n)), _rma(dn, int(n))
    rs = au / np.where(ad == 0, np.nan, ad)
    out = 100 - 100 / (1 + rs)
    return np.where(ad == 0, 100.0, out)


def willr(df, n=14):
    h = df["high"].rolling(int(n)).max().to_numpy()
    l = df["low"].rolling(int(n)).min().to_numpy()
    c = df["close"].to_numpy(float)
    rng = h - l
    return np.where(rng > 0, -100 * (h - c) / rng, np.nan)


def macd(x, fast=12, slow=26, sig=9):
    s = pd.Series(np.asarray(x, float))
    line = (s.ewm(span=int(fast), adjust=False).mean()
            - s.ewm(span=int(slow), adjust=False).mean())
    sig_ = line.ewm(span=int(sig), adjust=False).mean()
    return line.to_numpy(), sig_.to_numpy()


def stochastic(df, k_len=14, k_smooth=3, d_smooth=3):
    hh = df["high"].rolling(int(k_len)).max().to_numpy()
    ll = df["low"].rolling(int(k_len)).min().to_numpy()
    c = df["close"].to_numpy(float)
    raw = np.where(hh - ll > 0, 100 * (c - ll) / (hh - ll), np.nan)
    k = sma(raw, k_smooth)
    d = sma(k, d_smooth)
    return k, d


def vortex(df, n=20):
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    pc = np.roll(c, 1)
    vmp = np.abs(h - np.roll(l, 1))
    vmm = np.abs(l - np.roll(h, 1))
    tr = np.maximum(h - l, np.maximum(np.abs(h - pc), np.abs(l - pc)))
    vmp[0] = vmm[0] = tr[0] = 0.0
    num_p = pd.Series(vmp).rolling(int(n)).sum().to_numpy()
    num_m = pd.Series(vmm).rolling(int(n)).sum().to_numpy()
    den = pd.Series(tr).rolling(int(n)).sum().to_numpy()
    vip = np.where(den > 0, num_p / den, np.nan)
    vim = np.where(den > 0, num_m / den, np.nan)
    return vip, vim


def bollinger(x, n=20, mult=2.0):
    s = pd.Series(np.asarray(x, float))
    mid = s.rolling(int(n)).mean().to_numpy()
    sd = s.rolling(int(n)).std(ddof=0).to_numpy()
    return mid + mult * sd, mid, mid - mult * sd


def keltner(df, n=20, atr_n=10, mult=2.0, basis="sma"):
    b = sma(df["close"].to_numpy(float), n) if basis == "sma" \
        else ema(df["close"].to_numpy(float), n)
    a = atr(df, atr_n, style="sma")
    return b + mult * a, b, b - mult * a


def donchian(df, n):
    up = df["high"].rolling(int(n)).max().to_numpy()
    lo = df["low"].rolling(int(n)).min().to_numpy()
    return up, (up + lo) / 2, lo


def ichimoku(df, t=9, k=26, sh=26, b=52):
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    tenkan = (pd.Series(h).rolling(int(t)).max()
              + pd.Series(l).rolling(int(t)).min()).to_numpy() / 2
    kijun = (pd.Series(h).rolling(int(k)).max()
             + pd.Series(l).rolling(int(k)).min()).to_numpy() / 2
    senA = pd.Series((tenkan + kijun) / 2).shift(int(sh)).to_numpy()
    senB = (pd.Series(h).rolling(int(b)).max()
            + pd.Series(l).rolling(int(b)).min()).to_numpy() / 2
    senB = pd.Series(senB).shift(int(sh)).to_numpy()
    return tenkan, kijun, senA, senB


def supertrend(df, period, mult, tr_style="sma"):
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    tr = np.maximum(h - l, np.maximum(np.abs(h - np.roll(c, 1)),
                                      np.abs(l - np.roll(c, 1))))
    tr[0] = h[0] - l[0]
    atrs = sma(tr, int(period)) if tr_style == "sma" else _rma(tr, int(period))
    hl2 = (h + l) / 2
    ub = hl2 + mult * atrs
    lb = hl2 - mult * atrs
    line = np.zeros(len(c))
    direction = np.ones(len(c))
    fub, flb = ub.copy(), lb.copy()
    for j in range(1, len(c)):
        fub[j] = ub[j] if (ub[j] < fub[j - 1] or c[j - 1] > fub[j - 1]) \
            else fub[j - 1]
        flb[j] = lb[j] if (lb[j] > flb[j - 1] or c[j - 1] < flb[j - 1]) \
            else flb[j - 1]
        direction[j] = direction[j - 1]
        if direction[j - 1] == 1 and c[j] < flb[j]:
            direction[j] = -1
            fub[j] = ub[j]
        elif direction[j - 1] == -1 and c[j] > fub[j]:
            direction[j] = 1
            flb[j] = lb[j]
        line[j] = flb[j] if direction[j] == 1 else fub[j]
    return line, direction


def session_twap(df, ohlc4):
    """Expanding mean of ohlc4 within each session.
    Returns (current, previous session's final value broadcast)."""
    c = np.asarray(ohlc4, float)
    ts = pd.to_datetime(df["timestamp"], utc=True)
    day = ts.dt.tz_convert("America/New_York").dt.normalize()
    g = day.to_numpy()
    cur = np.zeros(len(c))
    prev = np.zeros(len(c))
    last_val = np.nan
    start = 0
    new_day = g != np.roll(g, 1)
    new_day[0] = True
    for j in range(len(g)):
        if new_day[j]:
            if j > 0:
                last_val = float(np.mean(c[start:j]))
            start = j
        cur[j] = np.mean(c[start:j + 1])
        prev[j] = last_val
    return cur, prev


def obv_week_anchored(df):
    c = df["close"].to_numpy(float)
    v = df["volume"].to_numpy(float)
    sign = np.sign(np.diff(c, prepend=c[0]))
    ts = pd.to_datetime(df["timestamp"], utc=True)
    wk = ts.dt.tz_convert("America/New_York").dt.strftime("%G-%V").to_numpy()
    out = np.zeros(len(c))
    run = 0.0
    cur = None
    for j in range(len(c)):
        if wk[j] != cur:
            cur = wk[j]
            run = 0.0
        run += sign[j] * v[j]
        out[j] = run
    return out


def relvol(df, n=20, basis="sma"):
    v = df["volume"].astype(float).to_numpy()
    av = sma(v, int(n)) if basis == "sma" else _rma(v, int(n))
    return v / np.where(av > 0, av, np.nan)


def vwma(x, v, n):
    pv = pd.Series(np.asarray(x, float) * np.asarray(v, float))
    den = pd.Series(np.asarray(v, float)).rolling(int(n)).sum()
    return (pv.rolling(int(n)).sum() / den).to_numpy()


def rolling_vwap(df, n, src="hlc3"):
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    px = {"close": c, "hlc3": (h + l + c) / 3,
          "ohlc4": (df["open"].to_numpy(float) + h + l + c) / 4,
          "hl2": (h + l) / 2}[src]
    v = df["volume"].to_numpy(float)
    pv = pd.Series(px * v)
    den = pd.Series(v).rolling(int(n)).sum()
    return (pv.rolling(int(n)).sum() / den).to_numpy()


def pattern(name, df):
    o = df["open"].to_numpy(float)
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    rng = h - l
    body = np.abs(c - o)
    upper = h - np.maximum(o, c)
    lower = np.minimum(o, c) - l
    bull = c > o
    bear = c < o
    pb_bull, pb_bear = np.roll(bull, 1), np.roll(bear, 1)
    po, pc = np.roll(o, 1), np.roll(c, 1)
    ph, pl = np.roll(h, 1), np.roll(l, 1)
    sr = np.where(rng > 0, rng, np.nan)
    if name == "Doji":
        return body <= 0.1 * sr
    if name == "Hammer":
        return (lower >= 2 * body) & (upper <= body) & (rng > 0)
    if name == "Inverted Hammer":
        return (upper >= 2 * body) & (lower <= body) & (rng > 0)
    if name == "Engulfing Bullish":
        return pb_bear & bull & (c >= po) & (o <= pc)
    if name == "Engulfing Bearish":
        return pb_bull & bear & (o >= pc) & (c <= po)
    if name == "Harami Bearish":
        return pb_bull & bear & (o <= pc) & (c >= po) & \
            (body < np.abs(pc - po))
    if name == "Hanging Man":
        return (lower >= 2 * body) & (upper <= body) & (rng > 0)
    if name == "Gravestone Doji":
        return (body <= 0.1 * sr) & (lower <= 0.1 * sr)
    if name in ("Dragonfly Doji", "Dragon Fly Doji"):
        return (body <= 0.1 * sr) & (upper <= 0.1 * sr)
    if name == "Kicker Bullish":
        return pb_bear & (o >= po) & bull
    if name == "Kicker Bearish":
        return pb_bull & bear & (o <= po)
    if name == "Tweezer Top":
        return pb_bull & bear & (np.abs(h - ph) <= 0.001 * h)
    if name == "Tweezer Bottom":
        return pb_bear & bull & (np.abs(l - pl) <= 0.001 * l)
    if name == "Inside Bar (1) (thestrat)":
        return (h <= ph) & (l >= pl)
    raise ValueError("unknown pattern %r" % name)


# ─────────────────────────── DSL parser ──────────────────────────────────
class Leaf:
    __slots__ = ("kind", "raw", "args")

    def __init__(self, kind, raw, **args):
        self.kind = kind
        self.raw = raw
        self.args = args


class Group:
    __slots__ = ("op", "raw", "children")

    def __init__(self, op, children, raw=""):
        self.op = op
        self.children = children
        self.raw = raw


def parse_block(text):
    """Parse an entry/exit DSL block into a tree of Group/Leaf."""
    root = Group("all", [], raw=text)
    stack = [(-1, root)]
    for line in text.split("\n"):
        if not line.strip():
            continue
        indent = (len(line) - len(line.lstrip(" "))) // 2
        t = line.strip()
        m = None
        for op, kw in (("all", "All of the following"),
                       ("any", "Any of the following"),
                       ("none", "None of the following")):
            if t.startswith(kw):
                m = op
                break
        if m:
            g = Group(m, [], raw=t)
            while len(stack) > 1 and indent <= stack[-1][0]:
                stack.pop()
            stack[-1][1].children.append(g)
            stack.append((indent, g))
            continue
        while len(stack) > 1 and indent < stack[-1][0]:
            stack.pop()
        stack[-1][1].children.append(parse_leaf(t))
    if not root.children:
        raise ValueError("empty condition block")
    return root


def parse_leaf(t):
    off = 0
    m = re.search(r"\((\d+) candles? ago\)\s*$", t)
    if m:
        off = int(m.group(1))
        t = t[:m.start()].strip()
    if "Evolves" in t:
        return _leaf_pattern(t, off)
    if "Month of year" in t:
        m2 = re.search(r"Month of year\s*=\s*(\d+)", t)
        return Leaf("month", t, month=int(m2.group(1)), off=off)
    if "Candle Time" in t:
        m2 = re.search(r"Candle Time\s*>\s*(\d+)", t)
        return Leaf("candletime", t, hhmm=int(m2.group(1)), off=off)
    if "Earnings" in t:
        raise ValueError("earnings leaf not portable: %r" % t)
    if " within range of " in t:
        return _leaf_within_range(t, off)
    if " by at least " in t:
        return _leaf_by_at_least(t, off)
    if "Crosses" in t:
        return _leaf_cross(t, off)
    if re.search(r"\b(Increased|Decreased)\b", t):
        return _leaf_incr(t, off)
    if re.search(r"Chart\s+(Break Through|Bounce Off|Touch)\s", t):
        return _leaf_price_verb(t, off)
    return _leaf_chart_or_compare(t, off)


def _parse_entity(s):
    """Parse '<TF> <NAME> (params), <SUB> (N candles ago)' -> dict."""
    s = s.strip()
    tf = None
    m = re.match(
        r"^(5min|15min|30min|60min|65min|120min|240min|D|W|M)\s+(.*)$", s)
    if m:
        tf = m.group(1)
        s = m.group(2).strip()
    ent = {"name": None, "params": [], "sub": None, "off": 0, "tf": tf}
    m = re.search(r"\((\d+) candles? ago\)\s*$", s)
    if m:
        ent["off"] = int(m.group(1))
        s = s[:m.start()].strip()
    m = re.match(r"^(.*?),\s*(MACD|Signal|outMACD|outMACDSignal|Up|Low|Mid|"
                 r"High|K|D|Pos\.|Neg|Fast \d|Fast SMA|Slow \d|Slow SMA|"
                 r"Slow MA|MA1|MA2|MA|BB/Up|"
                 r"BB/Low|BB/Mid|Senkou A|Senkou B|Kijun-Sen|Tenkan-Sen|"
                 r"Index|Line|Current|Previous day|MAMA|FAMA|RSI|volume|"
                 r"sma)\s*$", s)
    sub = None
    if m and m.group(1).strip() and "(" in m.group(1):
        s = m.group(1).strip()
        sub = m.group(2).strip()
    m = re.search(r"\(([^()]*)\)\s*$", s)
    if m:
        ent["name"] = s[:m.start()].strip()
        ent["params"] = [p.strip() for p in m.group(1).split(",")]
    else:
        ent["name"] = s
    ent["sub"] = sub
    return ent


def _supertrend_params(name, params):
    nums = []
    for p in (params or []):
        try:
            nums.append(float(p))
        except ValueError:
            pass
    if name.startswith("iST"):
        period = int(nums[0]) if nums else 20
        mult = nums[1] if len(nums) > 1 else 3.0
        return period, mult, "sma"
    return (int(nums[0]) if nums else 7,
            nums[1] if len(nums) > 1 else 3.0, "wilder")


def _shift(S, off):
    if off == 0:
        return S
    return np.concatenate([np.full(off, np.nan), S[:-off]])


def _series_of(ent, df, cache, tf_minutes, is_crypto):
    key = json.dumps(ent, sort_keys=True)
    if key in cache:
        return cache[key]
    name, params, sub = ent["name"], ent["params"], ent["sub"]
    o = df["open"].to_numpy(float)
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    c = df["close"].to_numpy(float)
    v = df["volume"].to_numpy(float)
    P = params or []

    def pf(i, default=None):
        try:
            return float(P[i])
        except (IndexError, ValueError):
            return default

    src = "close"
    for cand in ("close", "hlc3", "ohlc4", "hl2"):
        if P and P[-1] == cand:
            src = cand
    base_px = {"close": c, "hlc3": (h + l + c) / 3,
               "ohlc4": (o + h + l + c) / 4, "hl2": (h + l) / 2}[src]
    S = None
    if name in ("Chart", "Chart(close)", "Chart(open)", "Chart(low)",
                "Chart(high)"):
        col = {"Chart": "close", "Chart(close)": "close",
               "Chart(open)": "open", "Chart(low)": "low",
               "Chart(high)": "high"}[name]
        S = df[col].to_numpy(float)
    elif ent["tf"] == "D" and tf_minutes < 1440:
        S = _daily_ffill_series(ent, df, cache)
    elif "Golden/Death Cross Painter" in name:
        # the painter IS the 50/200 SMA pair its params name
        n_fast, n_slow = int(pf(0, 50)), int(pf(1, 200))
        S = sma(c, n_fast) if (sub or "Fast SMA").startswith("Fast")             else sma(c, n_slow)
        sub = None
    elif "Simple Moving Average" in name or name == "SMA":
        S = sma(base_px, int(pf(0, 50)))
    elif "Exponential Moving Average, Double" in name:
        S = dema(base_px, int(pf(0, 25)))
    elif "Exponential Moving Average, Triple" in name:
        S = tema(base_px, int(pf(0, 25)))
    elif "Exponential Moving Average" in name or name == "EMA":
        S = ema(base_px, int(pf(0, 20)))
    elif "Zero-Lag Exponential MA" in name:
        S = zlema(base_px, int(pf(0, 14)))
    elif "Smoothed Moving Average" in name:
        S = smma(base_px, int(pf(0, 20)))
    elif "Hull Moving Average" in name:
        S = hma(base_px, int(pf(0, 9)))
    elif name.startswith("ALMA"):
        S = alma(base_px, int(pf(0, 12)), float(pf(1, 6)),
                 float(pf(2, 0.85)))
    elif "Least Squares Moving Average" in name:
        S = lsma(base_px, int(pf(0, 25)))
    elif "MESA Adaptive Moving Average" in name:
        ma_, fa_ = mama(base_px, float(pf(0, 0.5)), float(pf(1, 0.05)))
        S = {"MAMA": ma_, "FAMA": fa_}.get(sub, ma_)
        sub = None
    elif "Hilbert Transform" in name:
        S = hilbert_trendline(base_px)
    elif "MA Cloud by Ripster" in name:
        typ = params[0] if params else "EMA"
        n1, n2 = int(params[1]), int(params[2])
        f = ema if typ == "EMA" else sma
        S = f(base_px, n1) if (sub or "MA1") == "MA1" else f(base_px, n2)
        sub = None
    elif "GMMA" in name:
        lens = [int(p) for p in params if str(p).isdigit()]
        fast, slow = lens[:6], lens[6:12]
        typ = params[-3] if len(params) >= 3 else "ema"
        f = sma if typ == "sma" else ema
        which = (sub or "Fast 1").split()
        S = f(base_px, (fast if which[0] == "Fast" else slow)[
            int(which[-1]) - 1])
        sub = None
    elif "TDI" in name:
        r_ = rsi(base_px, int(pf(0, 21)))
        base = sma(r_, int(pf(1, 34)))
        mid = sma(r_, int(pf(5, 7)))
        sd = pd.Series(r_).rolling(int(pf(4, 2))).std(ddof=0).to_numpy()
        up_ = mid + float(pf(2, 1.618)) * sd
        S = {"Slow MA": base, "BB/Mid": mid, "BB/Up": up_}[sub]
        sub = None
    elif "Volume Weighted Average Price" in name or name == "VWAP":
        S = rolling_vwap(df, int(pf(0, 14)),
                         src if src != "close" else "hlc3")
    elif "Volume-Weighted Moving Average" in name:
        S = vwma(base_px, v, int(pf(0, 8)))
    elif "Time Weighted Average Price" in name:
        cur, prv = session_twap(df, (o + h + l + c) / 4)
        S = {"Current": cur, "Previous day": prv}.get(sub, cur)
        sub = None
    elif "Relative Volume" in name or name == "RVOL":
        S = relvol(df, int(pf(0, 20)), params[1] if len(params) > 1
                   and params[1] in ("SMA", "sma") else "sma")
    elif "Relative Strength Index" in name or name == "RSI":
        S = rsi(base_px, int(pf(0, 14)))
    elif "Williams %R" in name:
        S = willr(df, int(pf(0, 14)))
    elif name.startswith("MACD"):
        ln, sg = macd(base_px, int(pf(0, 12)), int(pf(1, 26)),
                      int(pf(2, 9)))
        S = sg if sub in ("Signal", "outMACDSignal") else ln
        sub = None
    elif name.startswith("Momentum"):
        n = int(pf(0, 5))
        S = c - np.roll(c, n)
    elif name.startswith("Stochastic"):
        k, d = stochastic(df, int(pf(0, 14)), int(pf(1, 3)),
                          int(pf(3, 3)))
        S = d if sub == "D" else k
        sub = None
    elif "Vortex" in name:
        vip, vim = vortex(df, int(pf(0, 20)))
        S = vim if sub == "Neg" else vip
        sub = None
    elif "Parabolic SAR" in name:
        S = sar(df, float(pf(0, 0.02)), float(pf(2, 0.2)))
    elif name.startswith("ATR") or "Average True Range" in name:
        S = atr(df, int(pf(0, 20)))
    elif "Anchored OBV" in name:
        S = obv_week_anchored(df)
    elif "Bollinger Bands" in name:
        u, mid_, lo = bollinger(base_px, int(pf(0, 20)), float(pf(1, 2)))
        S = {"Up": u, "Mid": mid_, "Low": lo}.get(sub, u)
        sub = None
    elif "RSI with Bollinger Bands" in name:
        r_ = rsi(base_px, int(pf(0, 14)))
        u, mid_, lo = bollinger(r_, int(pf(1, 20)), float(pf(2, 2)))
        S = {"RSI": r_, "BB/Up": u, "BB/Mid": mid_, "BB/Low": lo}.get(sub, r_)
        sub = None
    elif "Keltner Channel" in name:
        u, mid_, lo = keltner(df, int(pf(0, 20)), int(pf(2, 10)),
                              float(pf(3, 2)))
        S = {"Up": u, "Mid": mid_, "Low": lo}.get(sub, u)
        sub = None
    elif "Donchian Channels" in name or name == "Range":
        u, _m, lo = donchian(df, int(pf(0, 20)))
        S = {"Up": u, "High": u, "Low": lo}.get(sub, u)
        sub = None
    elif "Ichimoku Cloud" in name:
        tk, kj, sA, sB = ichimoku(df, int(pf(0, 9)), int(pf(1, 26)),
                                  int(pf(2, 26)), int(pf(3, 52)))
        S = {"Senkou A": sA, "Senkou B": sB, "Kijun-Sen": kj,
             "Tenkan-Sen": tk}.get(sub, sA)
        sub = None
    elif name.startswith("iST") or name.upper().startswith("SUPERTREND"):
        period, mult, style = _supertrend_params(name, params)
        S, _d = supertrend(df, period, mult, style)
    elif "VOLATILITY_RATIO" in name.upper() or "VOLTILITY_RATIO" in \
            name.upper():
        # declared: Historical Volatility Ratio = stdev(logret, short) /
        # stdev(logret, long), unannualized (the spec's third param is 1)
        lr = np.diff(np.log(c), prepend=np.log(c[0]))
        short_n = int(pf(0, 5))
        long_n = int(pf(1, 20))
        S = pd.Series(lr).rolling(short_n).std(ddof=0).to_numpy() / \
            pd.Series(lr).rolling(long_n).std(ddof=0).to_numpy()
    elif "VOLUME" in name.upper() and sub in ("MA", "volume", "sma"):
        n = int(pf(0, 20))
        S = v if sub == "volume" else sma(v, n)
    elif name == "Volume":
        S = v
    elif "Range/Today's opening" in name or "opening" in name.lower():
        S = _opening_range_high(df)
    else:
        raise ValueError("unknown entity %r (raw params %r)" % (name, params))
    if S is None:
        raise ValueError("entity %r produced no series" % name)
    cache[key] = S
    return S


def _opening_range_high(df):
    """High of the FIRST bar of each session (declared ORB reading)."""
    ts = pd.to_datetime(df["timestamp"], utc=True)
    day = ts.dt.tz_convert("America/New_York").dt.normalize().to_numpy()
    h = df["high"].to_numpy(float)
    out = np.full(len(h), np.nan)
    first = day != np.roll(day, 1)
    first[0] = True
    cur = np.nan
    for j in range(len(h)):
        if first[j]:
            cur = h[j]
        out[j] = cur
    return out


def _daily_ffill_series(ent, df, cache):
    """Declared multi-tf: compute the indicator on completed DAILY bars and
    apply the PREVIOUS completed day's value to every intraday bar of the
    current day (causal; the forming daily candle never leaks)."""
    ts = pd.to_datetime(df["timestamp"], utc=True)
    day = ts.dt.tz_convert("America/New_York").dt.normalize()
    day_key = day.dt.tz_localize(None)
    agg = pd.DataFrame({
        "open": df["open"].to_numpy(float),
        "high": df["high"].to_numpy(float),
        "low": df["low"].to_numpy(float),
        "close": df["close"].to_numpy(float),
        "volume": df["volume"].to_numpy(float),
    }).groupby(day_key.to_numpy()).agg(
        {"open": "first", "high": "max", "low": "min", "close": "last",
         "volume": "sum"})
    agg = agg.dropna()
    ddf = pd.DataFrame({
        "timestamp": pd.to_datetime(agg.index, utc=True),
        "open": agg["open"].to_numpy(float),
        "high": agg["high"].to_numpy(float),
        "low": agg["low"].to_numpy(float),
        "close": agg["close"].to_numpy(float),
        "volume": agg["volume"].to_numpy(float),
    })
    sub_cache = {}
    inner = _series_of(dict(ent, tf=None, off=0), ddf, sub_cache, 1440, False)
    prev_day = dict(zip(agg.index[:-1], inner[:-1]))
    out = np.full(len(df), np.nan)
    day_arr = day_key.to_numpy()
    for j in range(len(df)):
        d = day_arr[j]
        out[j] = prev_day.get(d, np.nan)
    return out


def _leaf_chart_or_compare(t, off):
    m = re.match(r"^Chart(?:\((\w+)\))?(?:\s*\((\d+) candles? ago\))?"
                 r"\s*(>=|<=|>|<|≥|≤|=)\s*(.+)$", t)
    if m:
        col = m.group(1) or "close"
        off_a = int(m.group(2) or 0)
        op = m.group(3)
        b = m.group(4).strip()
        if re.fullmatch(r"-?[\d.]+", b):
            return Leaf("px_const", t, col=col, off_a=off_a, op=op,
                        const=float(b))
        eb = _parse_entity(b)
        eb["off"] = eb.get("off", 0) + off
        return Leaf("px_vs_ent", t, col=col, off_a=off_a, op=op, ent=eb)
    return _leaf_compare(t, off)


def _leaf_price_verb(t, off):
    m = re.match(r"^(?:(?:\d+min|D|W|M)\s+)?Chart\s+"
                 r"(Break Through|Bounce Off|Touch)\s+(.*)$", t)
    if not m:
        raise ValueError("unparsed price-verb leaf %r" % t)
    ent = _parse_entity(m.group(2))
    ent["off"] = ent.get("off", 0) + off
    return Leaf("price_verb", t, verb=m.group(1), ent=ent, off=0)


def _leaf_pattern(t, off):
    m = re.match(
        r"^(?:\d+min\s+)?(.+?)\s+Evolves(?:\s+\((\d+) candles? ago\))?$", t)
    if not m:
        raise ValueError("unparsed pattern leaf %r" % t)
    return Leaf("pattern", t, pat=m.group(1).strip(),
                off=int(m.group(2) or 0))


def _leaf_within_range(t, off):
    m = re.match(r"^(?:(?:\d+min|D|W|M)\s+)?Chart(?:\((\w+)\))?"
                 r"\s+is within range of ±\s*([\d.]+)\s*%"
                 r"\s*from\s+(.*)$", t)
    if not m:
        raise ValueError("unparsed within-range leaf %r" % t)
    ent = _parse_entity(m.group(3))
    ent["off"] = ent.get("off", 0) + off
    return Leaf("within_range", t, col=m.group(1) or "close",
                pct=float(m.group(2)), ent=ent, off=0)


def _leaf_by_at_least(t, off):
    m = re.match(r"^(.*?)\s*(>=|<=|≤|≥|>|<)\s*(.*?)\s+by at least\s*"
                 r"([\d.]+)\s*%?\s*$", t)
    if not m:
        raise ValueError("unparsed by-at-least leaf %r" % t)
    ea = _parse_entity(m.group(1).strip())
    eb = _parse_entity(m.group(3).strip())
    eb["off"] = eb.get("off", 0) + off
    return Leaf("by_at_least", t, a=ea, op=m.group(2), b=eb,
                pct=float(m.group(4)), off=0)


def _leaf_cross(t, off):
    a, op, b = None, None, None
    for token in ("Crosses ↗", "Crosses ↘"):
        if token in t:
            a, b = t.split(token, 1)
            op = token
            break
    ea, eb = _parse_entity(a), _parse_entity(b)
    const = None
    if eb["name"] and re.fullmatch(r"-?[\d.]+", eb["name"]) \
            and not eb["params"] and eb["sub"] is None:
        const = float(eb["name"])
    return Leaf("cross", t, a=ea, op=op, b=eb, const=const, off=off)


def _leaf_incr(t, off):
    m = re.match(r"^(.*?)\s+(Increased|Decreased)$", t)
    if not m:
        raise ValueError("unparsed incr leaf %r" % t)
    ent = _parse_entity(m.group(1))
    ent["off"] = ent.get("off", 0) + off
    return Leaf("incr", t, ent=ent, up=(m.group(2) == "Increased"), off=0)


def _leaf_compare(t, off):
    m = re.match(r"^(.*?)\s*(>=|<=|>|<|≥|≤|=)\s*(.+)$", t)
    if not m:
        raise ValueError("unparsed comparison leaf %r" % t)
    a = _parse_entity(m.group(1).strip())
    op = m.group(2)
    b = m.group(3).strip()
    if re.fullmatch(r"-?[\d.]+", b):
        # a constant cannot shift: the trailing offset applies to A
        a["off"] = a.get("off", 0) + off
        return Leaf("cmp_const", t, a=a, op=op, const=float(b), off=0)
    eb = _parse_entity(b)
    eb["off"] = eb.get("off", 0) + off
    return Leaf("cmp_ent", t, a=a, op=op, b=eb, off=0)


# ─────────────────────────── evaluation ──────────────────────────────────
def build_evaluator(df, tf_minutes, is_crypto):
    cache = {}

    def series(ent, extra_off=0):
        S = _series_of(ent, df, cache, tf_minutes, is_crypto)
        total = ent.get("off", 0) + extra_off
        return _shift(S, total)

    def val(ent, extra_off=0):
        name = ent["name"]
        if name in ("Chart", "Chart(close)"):
            return _shift(df["close"].to_numpy(float), extra_off)
        return series(ent, extra_off)

    def num(x):
        return np.asarray(x, float)

    def cmp(x, op, y):
        if op == ">":
            return x > y
        if op == "<":
            return x < y
        if op in (">=", "≥"):
            return x >= y
        if op in ("<=", "≤"):
            return x <= y
        if op == "=":
            return x == y
        raise ValueError("op %r" % op)

    def eval_leaf(leaf):
        a = leaf.args
        k = leaf.kind
        if k == "month":
            ts = pd.to_datetime(df["timestamp"], utc=True)
            mo = ts.dt.tz_convert("America/New_York").dt.month.to_numpy()
            return mo == a["month"]
        if k == "candletime":
            ts = pd.to_datetime(df["timestamp"], utc=True)
            hm = ts.dt.tz_convert("America/New_York").dt.strftime("%H%M")
            return (hm.astype(int) >= a["hhmm"]).to_numpy()
        if k == "pattern":
            P = pattern(a["pat"], df)
            return _shift(P.astype(bool), a["off"])
        if k == "px_const":
            px = _shift(df[a["col"]].to_numpy(float), a["off_a"])
            return cmp(px, a["op"], np.full(len(px), a["const"]))
        if k == "px_vs_ent":
            px = _shift(df[a["col"]].to_numpy(float), a["off_a"])
            return cmp(px, a["op"], num(series(a["ent"])))
        if k == "within_range":
            px = df[a["col"]].to_numpy(float)
            ref = num(series(a["ent"]))
            return np.abs(px - ref) <= a["pct"] / 100.0 * np.abs(ref)
        if k == "by_at_least":
            va = num(val(a["a"]))
            vb = num(val(a["b"]))
            if a["op"] in (">", "≥", ">="):
                return va >= vb * (1 + a["pct"] / 100.0)
            return va <= vb * (1 - a["pct"] / 100.0)
        if k == "cross":
            va = num(val(a["a"]))
            vb = np.full(len(va), a["const"]) if a["const"] is not None \
                else num(val(a["b"]))
            up = a["op"] == "Crosses ↗"
            if up:
                return (va > vb) & (np.roll(va, 1) <= np.roll(vb, 1))
            return (va < vb) & (np.roll(va, 1) >= np.roll(vb, 1))
        if k == "incr":
            S = num(series(a["ent"]))
            rising = S > np.roll(S, 1)
            falling = S < np.roll(S, 1)
            return rising if a["up"] else falling
        if k == "cmp_const":
            va = num(val(a["a"]))
            return cmp(va, a["op"], np.full(len(va), a["const"]))
        if k == "cmp_ent":
            return cmp(num(val(a["a"])), a["op"], num(val(a["b"])))
        if k == "price_verb":
            ref = num(series(a["ent"]))
            o_ = df["open"].to_numpy(float)
            h_ = df["high"].to_numpy(float)
            l_ = df["low"].to_numpy(float)
            c_ = df["close"].to_numpy(float)
            verb = a["verb"]
            if verb == "Break Through":
                if "Up" in leaf.raw:
                    return (o_ <= ref) & (c_ > ref)
                return (o_ >= ref) & (c_ < ref)
            if verb == "Touch":
                return (l_ <= ref) & (ref <= h_)
            if verb == "Bounce Off":
                if "Low" in leaf.raw:
                    return (l_ <= ref) & (c_ > ref)
                return (h_ >= ref) & (c_ < ref)
            raise ValueError("verb %r" % verb)
        raise ValueError("unhandled leaf kind %r" % k)

    def eval_group(g):
        if not g.children:
            raise ValueError("empty group in %r" % g.raw)
        masks = np.vstack([np.asarray(eval_node(ch), bool)
                           for ch in g.children])
        if g.op == "all":
            return masks.all(axis=0)
        if g.op == "any":
            return masks.any(axis=0)
        return ~masks.any(axis=0)

    def eval_node(node):
        if isinstance(node, Group):
            return eval_group(node)
        return eval_leaf(node)

    return eval_node


def emerged(mask):
    m = np.asarray(mask, bool)
    prev = np.roll(m, 1)
    prev[0] = False
    return m & ~prev


# ─────────────────────── exit-table parser ───────────────────────────────
def parse_exits(rows):
    """Store exit-table rows -> structured exit specs.  Accepts BOTH the
    store-row form ({label, value}) and already-structured dicts."""
    if all(isinstance(e, dict) and "kind" in e for e in rows):
        return [dict(e) for e in rows]
    out = []
    for e in rows:
        label, value = e["label"], e["value"]
        m = re.match(r"Exit if gained more than ([\d.]+)%\s*"
                     r"(\(after candle closes\))?", value)
        if m:
            out.append({"kind": "tp", "pct": float(m.group(1)) / 100.0,
                        "after_close": bool(m.group(2))})
            continue
        m = re.match(r"Exit if lost more than ([\d.]+)%\s*"
                     r"(\(after candle closes\))?", value)
        if m:
            out.append({"kind": "sl", "pct": float(m.group(1)) / 100.0,
                        "after_close": bool(m.group(2))})
            continue
        m = re.match(r"Trailing stop at ([\d.]+)%", value)
        if m:
            out.append({"kind": "trail",
                        "pct": float(m.group(1)) / 100.0,
                        "after_close": "(after candle closes)" in value})
            continue
        m = re.match(r"Exit after (\d+) candles, (.+)$", value)
        if m:
            cond = m.group(2).strip()
            entry = {"kind": "timeout", "n": int(m.group(1))}
            if cond.startswith("for any PnL"):
                entry["pnl_cond"] = None
            elif cond.startswith("only if PnL <"):
                entry["pnl_cond"] = float(
                    re.search(r"PnL <\s*(-?[\d.]+)%", cond).group(1)) / 100.0
            else:
                raise ValueError("timeout cond %r" % value)
            out.append(entry)
            continue
        raise ValueError("unparsed exit row %r / %r" % (label, value))
    return out


def _day_last_mask(df):
    ts = pd.to_datetime(df["timestamp"], utc=True)
    day = ts.dt.tz_convert("America/New_York").dt.normalize().to_numpy()
    nxt = np.roll(day, -1)
    last = day != nxt
    last[-1] = True
    return last


# ─────────────────── declared-reconstruction specials ────────────────────
def special_masks(df, kind, params):
    """Entry/exit masks for the declared reconstructions (Turtle, ORB-3R).
    Returns dict with entry/exit condition functions."""
    ts = pd.to_datetime(df["timestamp"], utc=True)
    day = ts.dt.tz_convert("America/New_York").dt.normalize().to_numpy()
    c = df["close"].to_numpy(float)
    o = df["open"].to_numpy(float)
    h = df["high"].to_numpy(float)
    l = df["low"].to_numpy(float)
    if kind == "turtle":
        # Classic Turtle long-only, single unit (declared): S1 = break above
        # the prior 20-day high (open was below it, close above it); S2 =
        # 55-day; exits = close below the 10-day (S1) / 20-day (S2) low, or
        # the 2N ATR(20) stop (fixed at entry).
        up20, _m20, lo20 = donchian(df, 20)
        up55, _m55, lo55 = donchian(df, 55)
        lo10, _m, _l = donchian(df, 10)
        n_atr = atr(df, 20)
        s1 = emerged((o <= _shift(up20, 1)) & (c > _shift(up20, 1)))
        s2 = emerged((o <= _shift(up55, 1)) & (c > _shift(up55, 1)))
        first = np.where(s1, 1, np.where(s2, 2, 0))
        return {"entry": (s1 | s2), "first_system": first,
                "s1": s1, "s2": s2,
                "exit_s1": c < _shift(lo10, 1),
                "exit_s2": c < _shift(lo20, 1),
                "atr": n_atr, "atr_mult": 2.0}
    if kind == "orb3r":
        # Declared reconstruction of the ORB Trading Strategy Indicator:
        # opening range = the first bar of the session (5m); entry when a
        # later bar CLOSES above (long) / below (short) the OR extreme
        # within the first hour of the session (the safe-entry window,
        # declared as 12 five-minute bars); stop = the opposite OR extreme;
        # target = entry + 3R with R = entry - stop; flat by session end;
        # one entry per session (declared).
        orh = _opening_range_high(df)
        orl = np.full(len(c), np.nan)
        first = day != np.roll(day, 1)
        first[0] = True
        cur_l = np.nan
        for j in range(len(c)):
            if first[j]:
                cur_l = l[j]
            orl[j] = cur_l
        sess_start = np.maximum.accumulate(
            np.where(first, np.arange(len(c)), 0))
        pos_in_sess = np.arange(len(c)) - sess_start
        direction = int(params.get("direction", 1))
        if direction == 1:
            broke = (c > orh) & ~first
        else:
            broke = (c < orl) & ~first
        ent = emerged(broke) & (pos_in_sess <= 12)
        # one entry per session: keep the FIRST emerged bar of each day
        e = np.zeros(len(c), bool)
        seen = set()
        for j in np.where(ent)[0]:
            if day[j] not in seen:
                seen.add(day[j])
                e[j] = True
        session_end = day != np.roll(day, -1)
        session_end[-1] = True
        return {"entry": e, "or_high": orh, "or_low": orl,
                "session_end": session_end, "direction": direction}
    raise ValueError("special %r" % kind)


# ─────────────────────────── the book loop ───────────────────────────────
class TBook(Book):
    """Book subclass adding notional sizing (1x equity, no leverage)."""

    def close_at(self, idx, px, reason):
        return self.close_position(idx, px, reason)

    def open_at_notional(self, idx, side):
        if self.pos is not None:
            return False
        fill = self._fill_px(self.open[idx], side)
        qty = self.equity / fill
        fee = self._fee(qty * fill)
        if side == 1:
            self.cash -= qty * fill + fee
        else:
            self.cash += qty * fill - fee
        self.fees_paid += fee
        self.entry_fees_total += fee
        self.pos = dict(side=side, qty=qty, fill=fill, stop=None, tp=None,
                        entry_idx=idx, entry_ms=int(self.bar_ms[idx]),
                        entry_ts=str(self.ts.iloc[idx]), risk=0.0,
                        max_hold=None, fee_in=fee,
                        best_close=float(fill), best_close_c=float(fill))
        return True


def run_strategy(df, spec, *, init=INIT, fee=FEE_EQ, slip=SLIP_EQ,
                 charge_funding=False, symbol="", tf=""):
    """Run one declared TrendSpider book; returns (book, meta)."""
    tf_minutes = {"5m": 5, "15m": 15, "30m": 30, "60m": 60, "65m": 65,
                  "120m": 120, "240m": 240, "1d": 1440, "1w": 10080,
                  "1M": 43200}[tf]
    eval_node = build_evaluator(df, tf_minutes, charge_funding)
    exits = parse_exits(spec.get("exits", []))
    side = int(spec.get("side", 1))
    special = spec.get("special")
    if special:
        sm = special_masks(df, special["kind"], special)
        entry_raw = sm["entry"]
        exit_root = None
        exit_mask = None
    else:
        entry_raw = eval_node(parse_block(spec["entry_text"]))
        exit_root = parse_block(spec["exit_text"]) \
            if spec.get("exit_text") else None
        exit_mask = eval_node(exit_root) if exit_root is not None else None
    intrabar_sl = next((e for e in exits if e["kind"] == "sl"
                        and not e["after_close"]), None)
    intrabar_tp = next((e for e in exits if e["kind"] == "tp"
                        and not e["after_close"]), None)
    close_sl = next((e for e in exits if e["kind"] == "sl"
                     and e["after_close"]), None)
    close_tp = next((e for e in exits if e["kind"] == "tp"
                     and e["after_close"]), None)
    trail = next((e for e in exits if e["kind"] == "trail"), None)
    timeouts = [e for e in exits if e["kind"] == "timeout"]
    session_exit = bool(spec.get("session_exit"))
    day_last = _day_last_mask(df)

    book = TBook(symbol, tf, df, init=init, fee=fee, slip=slip,
                 charge_funding=charge_funding)
    n = len(df)
    cur_fund = 0.0
    cur_mae = 0.0
    slip = book.slip

    def patch_close_trade():
        if book.trades:
            t = book.trades[-1]
            t["funding_usd"] = cur_fund
            t["mae_frac"] = cur_mae
            t["fee_in_usd"] = _last_fee_in[0]

    _last_fee_in = [0.0]
    for j in range(n):
        p = book.pos
        # 1. funding at the settlement bar's open (N11 rule)
        if book.charge_funding and p is not None and book.is_fund[j] \
                and book.rate[j] != 0:
            cost = p["side"] * p["qty"] * book.close[j] * book.rate[j]
            book.cash -= cost
            book.funding_paid += cost
            cur_fund += cost
            _last_fee_in[0] = p["fee_in"]
        if book.pos is not None:
            # MAE against the RAW entry (before slippage), positive fraction
            p = book.pos
            raw_in = p["fill"] / (1 + p["side"] * slip)
            if p["side"] == 1:
                cur_mae = max(cur_mae, (raw_in - book.low[j]) / raw_in)
            else:
                cur_mae = max(cur_mae, (book.high[j] - raw_in) / raw_in)
        if book.pos is not None:
            p = book.pos
            s = p["side"]
            best = p["best_close"]
            lvl = best * (1 - s * trail["pct"]) if trail is not None \
                and not trail["after_close"] else None
            sl_lvl = p["fill"] * (1 - s * intrabar_sl["pct"]) \
                if intrabar_sl is not None else None
            if p.get("special_stop") is not None:
                sl_lvl = p["special_stop"]
            bind = None
            if sl_lvl is not None and lvl is not None:
                bind = max(sl_lvl, lvl) if s == 1 else min(sl_lvl, lvl)
            else:
                bind = sl_lvl if sl_lvl is not None else lvl
            tp_lvl = p["fill"] * (1 + s * intrabar_tp["pct"]) \
                if intrabar_tp is not None else None
            if p.get("special_tp") is not None:
                tp_lvl = p["special_tp"]
            had_pos = book.pos is not None
            hi, lo, op_ = book.high[j], book.low[j], book.open[j]
            if s == 1:
                if bind is not None and op_ <= bind:
                    book.close_position(j, op_, "stop_gap")
                elif bind is not None and lo <= bind:
                    book.close_position(
                        j, bind,
                        "trail" if (lvl is not None and bind == lvl)
                        else "stop")
                elif tp_lvl is not None and hi >= tp_lvl:
                    book.close_position(j, tp_lvl, "tp")
            else:
                if bind is not None and op_ >= bind:
                    book.close_position(j, op_, "stop_gap")
                elif bind is not None and hi >= bind:
                    book.close_position(
                        j, bind,
                        "trail" if (lvl is not None and bind == lvl)
                        else "stop")
                elif tp_lvl is not None and lo <= tp_lvl:
                    book.close_position(j, tp_lvl, "tp")
            if had_pos and book.pos is None:
                patch_close_trade()
                cur_fund = 0.0
                cur_mae = 0.0
        # 2. close-based exits at this bar's close
        if book.pos is not None:
            p = book.pos
            s = p["side"]
            ret = s * (book.close[j] / p["fill"] - 1.0)
            reason = None
            if close_tp is not None and ret >= close_tp["pct"]:
                reason = "tp_close"
            if reason is None and close_sl is not None \
                    and ret <= -close_sl["pct"]:
                reason = "sl_close"
            if reason is None and trail is not None \
                    and trail["after_close"]:
                lvl = p["best_close_c"] * (1 - s * trail["pct"])
                if (s == 1 and book.close[j] <= lvl) or \
                        (s == -1 and book.close[j] >= lvl):
                    reason = "trail_close"
            if reason is None and timeouts:
                held = j - p["entry_idx"]
                for e in timeouts:
                    if held >= e["n"] and (
                            e.get("pnl_cond") is None
                            or ret <= e["pnl_cond"]):
                        reason = "timeout"
                        break
            if reason is None and exit_mask is not None:
                if exit_mask[j]:
                    reason = "condition"
            if reason is None and session_exit and day_last[j]:
                reason = "session_close"
            if reason is not None:
                book.close_at(j, book.close[j], reason)
                patch_close_trade()
                cur_fund = 0.0
                cur_mae = 0.0
            else:
                p["best_close"] = max(p["best_close"], book.close[j]) \
                    if s == 1 else min(p["best_close"], book.close[j])
                p["best_close_c"] = p["best_close"]
        # 3. equity at the close
        book.equity = book.mark_to_market(j)
        book.equity_curve.append(book.equity)
        if j >= n - 1:
            break
        # 4. entry on close[j] -> fill at open[j+1]
        if entry_raw[j] and book.pos is None:
            ok = book.open_at_notional(j + 1, side)
            if ok:
                cur_fund = 0.0
                cur_mae = 0.0
                _last_fee_in[0] = book.pos["fee_in"]
            if ok and special is not None \
                    and special.get("kind") == "orb3r":
                q = book.pos
                fill = q["fill"]
                s_ = q["side"]
                stop = sm["or_low"][j + 1] if s_ == 1 else sm["or_high"][j + 1]
                risk = s_ * (fill - stop)
                if risk <= 0:
                    _last_fee_in[0] = q["fee_in"]
                    book.close_position(j + 1, fill, "degenerate_risk")
                    patch_close_trade()
                    cur_fund = 0.0
                    cur_mae = 0.0
                else:
                    q["special_stop"] = stop
                    q["special_tp"] = fill + s_ * 3.0 * risk
    if book.pos is not None:
        _last_fee_in[0] = book.pos["fee_in"]
        book.close_position(n - 1, book.close[n - 1], "end_of_data")
        patch_close_trade()
    if book.equity_curve:
        book.equity_curve[-1] = book.cash
    meta = {"exits": exits, "side": side}
    return book, meta


def build_trades_v2(book, slip):
    """Per-trade ledger in the fixed trades_v2 schema (fractions of trade
    notional on raw entry, fixed-size).  The per-trade decomposition
    invariant (gross - cost - funding == net) is asserted here."""
    rows = []
    for t in book.trades:
        side = 1 if t["side"] == "long" else -1
        raw_in = t["entry"] / (1 + side * slip)
        raw_out = t["exit"] / (1 - side * slip)
        qty = t["qty"]
        notional = qty * raw_in
        gross_ret = side * (raw_out - raw_in) / raw_in
        fee_usd = t.get("fee_in_usd", 0.0) + t["fee"]
        slip_usd = qty * abs(t["entry"] - raw_in) \
            + qty * abs(raw_out - t["exit"])
        cost_ret = (fee_usd + slip_usd) / notional
        funding_ret = t.get("funding_usd", 0.0) / notional
        net_ret = (t["pnl"] - t.get("funding_usd", 0.0)) / notional
        resid = gross_ret - cost_ret - funding_ret - net_ret
        if abs(resid) > 1e-12 * max(1.0, abs(gross_ret)):
            raise AssertionError(
                "trades_v2 decomposition broken: resid=%.3e" % resid)
        rows.append({
            "entry_time": t["entry_time"], "exit_time": t["exit_time"],
            "symbol": book.symbol, "gross_ret": float(gross_ret),
            "cost_ret": float(cost_ret),
            "funding_ret": float(funding_ret),
            "net_ret": float(net_ret),
            "mae": float(t.get("mae_frac", 0.0)), "side": side,
            "exit_reason": t["reason"],
        })
    return rows


def run_paths(paths, params):
    """vrun adapter entry: load, run, metrics + measured cost sensitivities.

    params: slug=<slug> (the reviewed cell registry drives everything else).
    symbol/tf are read from the input file basename."""
    p = dict(params)
    slug = p.pop("slug", None) or str(p.pop("id", ""))
    p.pop("tf", None)
    p.pop("symbol", None)
    if p:
        raise ValueError("unknown tspider params: %r" % sorted(p))
    spec_dir = os.path.join(ROOT, "code", "tspider100_specs")
    cells = json.load(open(os.path.join(spec_dir, "cells.json"),
                           encoding="utf-8"))
    spec = cells.get(slug)
    if spec is None:
        raise ValueError("slug %r not in the reviewed cell registry" % slug)
    if spec["class"] != "PORTABLE" and spec["class"] != "PORTABLE_DECL":
        raise ValueError("slug %r is %s - not runnable" % (slug,
                                                          spec["class"]))
    path = paths[0]
    base = os.path.basename(path)
    symbol = base.split("_")[0]
    tf = base.rsplit("_", 1)[-1].replace(".csv", "")
    df = _load_csv(path)
    side = int(spec.get("side", 1))
    charge_funding = symbol in ("BTCUSDT", "ETHUSDT")
    fee0, slip0 = (FEE_REPO, SLIP_REPO) if charge_funding \
        else (FEE_EQ, SLIP_EQ)

    def run_with(fee, slip):
        book, meta = run_strategy(df, dict(spec, side=side), init=INIT,
                                  fee=fee, slip=slip,
                                  charge_funding=charge_funding,
                                  symbol=symbol, tf=tf)
        return book, meta

    book, meta = run_with(fee0, slip0)
    zero_book, _ = run_with(0.0, 0.0)
    repo_book, _ = run_with(FEE_REPO, SLIP_REPO)
    # declared 70/30 chronological OOS: the spec is FIXED (no fitted
    # parameters), so the OOS book is the same spec on the last 30% of bars
    n_oos = max(1, int(len(df) * 0.30))
    df_oos = df.iloc[-n_oos:].reset_index(drop=True)
    oos_book, _ = run_strategy(df_oos, dict(spec, side=side), init=INIT,
                               fee=fee0, slip=slip0,
                               charge_funding=charge_funding,
                               symbol=symbol, tf=tf)
    m = book_metrics(book, rt_bps=(fee0 + slip0) * 2 * 10000)
    mz = book_metrics(zero_book)
    mr = book_metrics(repo_book)
    mo = book_metrics(oos_book, rt_bps=(fee0 + slip0) * 2 * 10000)
    trades_v2 = build_trades_v2(book, slip0)
    out = {k: v for k, v in m.items() if not k.startswith("pack_")}
    # float-epsilon cleanup: a share of the same total cannot be 100.00000000000003
    for kk in ("conc_top5_share_pct", "best5_share_pct"):
        if isinstance(out.get(kk), float):
            out[kk] = round(out[kk], 10)
        if isinstance(out.get("net_without_top5_pct"), float):
            out["net_without_top5_pct"] = round(out["net_without_top5_pct"],
                                                10)
    out["oos_profit_factor"] = mo.get("profit_factor")
    out["oos_return_pct"] = mo.get("return_pct")
    out["oos_n_trades"] = mo.get("n_trades")
    out["oos_window_bars"] = n_oos
    out.update({
        "adapter": "tspider",
        "engine_version": ENGINE_VERSION,
        "slug": slug,
        "title": spec.get("title"),
        "strategy": slug[:48],
        "family": "tspider_store",
        "symbol": symbol, "tf": tf,
        "side": "long" if side == 1 else "short",
        "buy_hold_pct": 100.0 * (df["close"].iloc[-1] / df["close"].iloc[0]
                                 - 1),
        "zero_cost_net_pct": 100.0 * (zero_book.cash / INIT - 1),
        "zero_cost_pf": mz.get("profit_factor"),
        "repo11_net_pct": 100.0 * (repo_book.cash / INIT - 1),
        "repo11_pf": mr.get("profit_factor"),
        "funding_model": ("real settlements (binance funding file)"
                          if charge_funding else "n/a (equities, no funding)"),
        "funding_covers_bars": bool(book.n_settlements > 0)
        if charge_funding else None,
        "fill_model": "taker_next_open (repo Book conventions)",
        "cost_source": "declared-equities" if not charge_funding else "repo",
        "fee_bps_per_side": fee0 * 10000,
        "slippage_bps_per_side": slip0 * 10000,
        "conventions": "tspider-declared (see tspider_engine docstring)",
        "sizing": "1x equity per position, no leverage",
        "exit_kinds": sorted({e["kind"] for e in meta["exits"]}),
        "special": (spec.get("special") or {}).get("kind"),
        "window": [str(df["timestamp"].iloc[0]),
                   str(df["timestamp"].iloc[-1])],
        "n_bars": len(df),
    })
    tables = [{"kind": "trades_v2", "rows": trades_v2}]
    if charge_funding:
        out["funding_covers_bars"] = bool(book.n_settlements > 0)
    return out, {"adapter": "tspider", "engine_version": ENGINE_VERSION}, \
        tables


def _load_csv(path):
    df = pd.read_csv(path)
    df.columns = [c.strip().lower() for c in df.columns]
    ts_col = "timestamp" if "timestamp" in df.columns else "open_ts"
    df["timestamp"] = pd.to_datetime(df[ts_col], unit="ms", utc=True)
    df = df.sort_values("timestamp").drop_duplicates("timestamp")
    keep = [c for c in ("timestamp", "open", "high", "low", "close", "volume")
            if c in df.columns]
    return df[keep].reset_index(drop=True)
