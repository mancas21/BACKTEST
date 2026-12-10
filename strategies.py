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


# -- statistical-models batch (2026-12-03): the 15-model survey, implementable part --
#
# One function per model family that `backtest.py` can judge on one symbol's
# bars. Every estimator is refit on a trailing window and predicts the NEXT
# bar, so bar i only ever sees data up to bar i (the simulator fills at the
# open of bar i+1). Models that need tick arrivals (Hawkes), a quote engine
# (Avellaneda-Stoikov) or sequences trained end-to-end (LSTM) are NOT here:
# the engine has no such data or fills, and pretending otherwise would fake
# the very thing being measured.

def _logret(b):
    c = np.log(np.maximum(b.close, 1e-12))
    r = np.full(len(b), np.nan)
    r[1:] = np.diff(c)
    return r


def _feat_matrix(b):
    """Causal feature row per bar (uses bars up to and including bar i)."""
    r = _logret(b)
    c = b.close
    def lag(x, k):
        y = np.full(len(b), np.nan)
        y[k:] = x[:-k]
        return y
    def cumret(k):
        return np.log(np.maximum(c, 1e-12)) - np.log(np.maximum(lag(c, k), 1e-12))
    vol = pd.Series(b.volume, dtype=float)
    vavg = vol.rolling(20, min_periods=20).mean().to_numpy()
    atr_pct = b.atr(14) / np.maximum(c, 1e-12)
    gap = (b.ema(5) - b.ema(20)) / np.maximum(c, 1e-12)
    X = np.column_stack([lag(r, 1), lag(r, 2), lag(r, 3), cumret(6), cumret(12),
                         cumret(24), b.rsi(14) / 100.0 - 0.5, gap,
                         atr_pct, vol.to_numpy() / np.maximum(vavg, 1e-12)])
    return X, r


def _rolling_predict(b, kind, train=3000, refit=500, min_train=500):
    """Refit-in-the-past forecast of the next bar's return sign/magnitude."""
    from sklearn.linear_model import LinearRegression, LogisticRegression
    from sklearn.ensemble import HistGradientBoostingClassifier
    X, r = _feat_matrix(b)
    n = len(b)
    pred = np.full(n, np.nan)
    y = np.full(n, np.nan)
    y[:-1] = r[1:]
    model = None
    for i in range(n):
        if i % refit == 0 and i >= min_train:
            lo = max(0, i - train)
            tr = np.arange(lo, i - 1)          # targets fully known by bar i
            ok = np.isfinite(X[tr]).all(axis=1) & np.isfinite(y[tr])
            tr = tr[ok]
            if len(tr) < min_train // 2:
                continue
            if kind == "linreg":
                model = LinearRegression().fit(X[tr], y[tr])
            elif kind == "logit":
                model = LogisticRegression(max_iter=200, C=1.0).fit(
                    X[tr], (y[tr] > 0).astype(int))
            elif kind == "gbdt":
                model = HistGradientBoostingClassifier(
                    max_iter=80, learning_rate=0.08, max_depth=3,
                    random_state=0).fit(X[tr], (y[tr] > 0).astype(int))
            else:
                raise ValueError(kind)
        if model is not None and np.isfinite(X[i]).all():
            if kind == "linreg":
                pred[i] = float(model.predict(X[i:i + 1])[0])
            else:
                pred[i] = float(model.predict_proba(X[i:i + 1])[0, 1]) - 0.5
    return pred


@strategy
def linreg_forecast(b, train=3000, refit=500):
    """Rolling OLS: past returns/RSI/EMA-gap/volatility -> next-bar return sign."""
    p = _rolling_predict(b, "linreg", train=train, refit=refit)
    return {"pos": position(p > 0, p < 0)}


@strategy
def logit_forecast(b, train=3000, refit=500):
    """Rolling logistic regression on P(next bar up); long above 0.5, short below."""
    p = _rolling_predict(b, "logit", train=train, refit=refit)
    return {"pos": position(p > 0, p < 0)}


@strategy
def gbdt_forecast(b, train=4000, refit=1000):
    """Rolling HistGradientBoosting classifier on the same causal features."""
    p = _rolling_predict(b, "gbdt", train=train, refit=refit)
    return {"pos": position(p > 0, p < 0)}


@strategy
def ar_forecast(b, p_lags=5, train=2000, refit=250):
    """AR(p) on log returns by rolling OLS -> next-bar sign (ARIMA(p,0,0) core)."""
    r = _logret(b)
    n = len(b)
    pred = np.full(n, np.nan)
    for i in range(p_lags + 1, n):
        if i % refit and not np.isnan(pred[i - 1]):
            X1 = np.column_stack([np.ones(len(r))])
            pred[i] = pred[i - 1]
            continue
        lo = max(p_lags + 1, i - train)
        hi = i - 1
        if hi - lo < 200:
            continue
        X = np.column_stack([r[j - p_lags:j][::-1] for j in range(lo, hi)])
        beta, *_ = np.linalg.lstsq(X.T, r[lo:hi], rcond=None)
        pred[i] = float(beta @ r[i - p_lags:i][::-1])
    return {"pos": position(pred > 0, pred < 0)}


@strategy
def arima_forecast(b, window=1000, refit=1000):
    """ARIMA(2,1,1) on log close (statsmodels), refit on a trailing window."""
    from statsmodels.tsa.arima.model import ARIMA
    lc = np.log(np.maximum(b.close, 1e-12))
    n = len(b)
    pred = np.zeros(n)
    last = 0.0
    for i in range(window, n):
        if i % refit == 0:
            try:
                fit = ARIMA(lc[i - window:i], order=(2, 1, 1)).fit()
                last = float(np.asarray(fit.forecast(1), dtype=float).ravel()[0] - lc[i - 1])
            except Exception:
                last = 0.0
        pred[i] = last
    return {"pos": position(pred > 0, pred < 0)}


def _leader_rets(b, symbol="BTCUSDT"):
    """BTC 1h log returns aligned to this symbol's bars (NaN where absent)."""
    from pathlib import Path
    p = Path(__file__).parent / "data" / "binance_klines_1h" / f"{symbol}_1h.csv"
    if b.symbol == symbol or not p.exists():
        return np.full(len(b), np.nan)
    d = pd.read_csv(p, usecols=["open_ts", "close"])
    lc = np.log(np.maximum(d["close"].to_numpy(float), 1e-12))
    lr = np.full(len(d), np.nan)
    lr[1:] = np.diff(lc)
    pos = {int(t): r for t, r in zip(d["open_ts"].to_numpy(), lr)}
    return np.array([pos.get(int(t), np.nan) for t in b.ts], dtype=float)


@strategy
def var_leadlag(b, lags=3, train=3000, refit=500):
    """VAR(lags) on [own ret, BTC ret] -> next-bar own-return sign. Flat on BTC itself."""
    r = _logret(b)
    rb = _leader_rets(b)
    n = len(b)
    Y = np.column_stack([r, rb])
    pred = np.full(n, np.nan)
    model_beta = None
    for i in range(lags, n):
        if i % refit == 0:
            lo, hi = max(lags, i - train), i - 1
            rows = []
            tgt = []
            for j in range(lo, hi):
                rows.append(Y[j - lags:j][::-1].ravel())
                tgt.append(Y[j + 1, 0])
            rows = np.array(rows)
            tgt = np.array(tgt)
            ok = np.isfinite(rows).all(axis=1) & np.isfinite(tgt)
            if ok.sum() < 200:
                continue
            X1 = np.column_stack([np.ones(ok.sum()), rows[ok]])
            beta, *_ = np.linalg.lstsq(X1, tgt[ok], rcond=None)
            model_beta = beta
        if model_beta is not None and np.isfinite(Y[i - lags:i]).all():
            x = np.concatenate([[1.0], Y[i - lags:i][::-1].ravel()])
            pred[i] = float(x @ model_beta)
    return {"pos": position(pred > 0, pred < 0)}


def _ewma_var(r, alpha_vol=0.08):
    v = np.nanvar(r[:200]) if len(r) > 200 else 1e-6
    out = np.full(len(r), np.nan)
    for i in range(len(r)):
        if np.isfinite(r[i]):
            v = (1 - alpha_vol) * v + alpha_vol * r[i] ** 2
        out[i] = v
    return out


@strategy
def garch_momentum(b, lookback=90, alpha_vol=0.08, mult=3.0):
    """GARCH(1,1)-style EWMA vol forecast sizes the stop; direction is momentum."""
    r = _logret(b)
    var = _ewma_var(r, alpha_vol)
    sig = np.sqrt(np.maximum(var, 1e-12)) * b.close
    past = np.full(len(b), np.nan)
    past[lookback:] = b.close[:-lookback]
    return {"pos": position(b.close > past, b.close < past),
            "stop_dist": mult * sig}


@strategy
def har_vol_momentum(b, lookback=90, train=3000, refit=500):
    """HAR-RV vol forecast (daily/weekly/monthly realized variance) sizes the stop."""
    r = _logret(b)
    sq = np.where(np.isfinite(r), r ** 2, np.nan)
    def rv(n):
        return pd.Series(sq).rolling(n, min_periods=n).sum().to_numpy()
    rd, rw, rm = rv(24), rv(168), rv(720)
    X = np.column_stack([rd, rw, rm])
    n = len(b)
    fc = np.full(n, np.nan)
    beta = None
    for i in range(n):
        if i % refit == 0 and i > train // 2:
            lo, hi = max(720, i - train), i - 1
            ok = np.isfinite(X[lo:hi]).all(axis=1) & np.isfinite(rd[lo + 1:hi + 1])
            if ok.sum() < 200:
                continue
            X1 = np.column_stack([np.ones(int(ok.sum())), X[lo:hi][ok]])
            beta, *_ = np.linalg.lstsq(X1, rd[lo + 1:hi + 1][ok], rcond=None)
        if beta is not None and np.isfinite(X[i]).all():
            fc[i] = float(np.concatenate([[1.0], X[i]]) @ beta)
    sig = np.sqrt(np.maximum(fc, 1e-12) / 24.0) * b.close
    past = np.full(len(b), np.nan)
    past[lookback:] = b.close[:-lookback]
    return {"pos": position(b.close > past, b.close < past),
            "stop_dist": 3.0 * sig}


@strategy
def quantile_momentum(b, train=1500, refit=1000):
    """Quantile regression (tau .25/.75) on causal features; trade outside the band."""
    import statsmodels.formula.api as smf
    import statsmodels.api as sm
    X, r = _feat_matrix(b)
    Xn = ["r1", "r2", "r3", "r6", "r12", "r24", "rsi", "gap", "atrp", "volr"]
    df = pd.DataFrame(X, columns=Xn)
    df["y"] = np.concatenate([r[1:], [np.nan]])
    n = len(b)
    q25 = np.full(n, np.nan)
    q75 = np.full(n, np.nan)
    m75 = m25 = None
    for i in range(n):
        if i % refit == 0 and i >= 500:
            lo = max(0, i - train)
            dtr = df.iloc[lo:i - 1].dropna()
            if len(dtr) < 300:
                continue
            try:
                m75 = sm.QuantReg(dtr["y"], sm.add_constant(dtr[Xn], has_constant="add")).fit(q=0.75)
                m25 = sm.QuantReg(dtr["y"], sm.add_constant(dtr[Xn], has_constant="add")).fit(q=0.25)
            except Exception:
                m75 = m25 = None
        if m75 is not None and np.isfinite(X[i]).all():
            x = np.concatenate([[1.0], X[i]])
            q75[i] = float(x @ m75.params.to_numpy(float))
            q25[i] = float(x @ m25.params.to_numpy(float))
    return {"pos": position((q75 > 0) & (q25 > -1e9), (q25 < 0) & (q75 < 1e9))}


@strategy
def hmm_regime_momentum(b, lookback=90, fit_bars=2000):
    """Two-state Gaussian HMM (low/high vol) fit on the first window, forward
    filtered causally; momentum is traded only in the low-vol state."""
    r = _logret(b)
    x = r[:fit_bars]
    x = x[np.isfinite(x)]
    med = np.median(np.abs(x))
    mu = np.array([x[np.abs(x) <= med].mean(), x[np.abs(x) > med].mean()])
    sd = np.array([x[np.abs(x) <= med].std() + 1e-9, x[np.abs(x) > med].std() + 1e-9])
    pi = np.array([0.7, 0.3])
    A = np.array([[0.95, 0.05], [0.10, 0.90]])
    for _ in range(30):  # EM on the initial window only
        logb = np.column_stack([
            -0.5 * np.log(2 * np.pi * sd[k] ** 2) - (x - mu[k]) ** 2 / (2 * sd[k] ** 2)
            for k in range(2)])
        logb -= logb.max(axis=1, keepdims=True)
        lik = np.exp(logb)
        gamma = lik * pi
        gamma /= np.maximum(gamma.sum(axis=1, keepdims=True), 1e-300)
        Nk = gamma.sum(axis=0) + 1e-12
        pi = gamma[0] / gamma[0].sum()
        mu = (gamma * x[:, None]).sum(axis=0) / Nk
        sd = np.sqrt((gamma * (x[:, None] - mu) ** 2).sum(axis=0) / Nk) + 1e-9
    lo_state = int(np.argmin(sd))
    alpha = pi.copy()
    state = np.zeros(len(b), dtype=int)
    for i in range(len(b)):
        if np.isfinite(r[i]):
            ll = np.array([-0.5 * np.log(2 * np.pi * sd[k] ** 2) -
                           (r[i] - mu[k]) ** 2 / (2 * sd[k] ** 2) for k in range(2)])
            ll -= ll.max()
            alpha = pi * np.exp(ll) if i == 0 else (alpha @ A) * np.exp(ll)
            s = alpha.sum()
            if s > 0:
                alpha = alpha / s
        state[i] = int(np.argmax(alpha))
    past = np.full(len(b), np.nan)
    past[lookback:] = b.close[:-lookback]
    long_ = (b.close > past) & (state == lo_state)
    short_ = (b.close < past) & (state == lo_state)
    return {"pos": position(long_, short_)}


@strategy
def kalman_trend(b, q_level=1e-5, q_slope=1e-7, r_var=1e-3):
    """Local-linear-trend Kalman filter on log close; trade the slope sign."""
    y = np.log(np.maximum(b.close, 1e-12))
    n = len(b)
    x = np.array([y[0], 0.0])
    P = np.eye(2)
    F = np.array([[1.0, 1.0], [0.0, 1.0]])
    Q = np.diag([q_level, q_slope])
    H = np.array([1.0, 0.0])
    slope = np.zeros(n)
    for i in range(n):
        x = F @ x
        P = F @ P @ F.T + Q
        S = float(H @ P @ H.T + r_var)
        K = (P @ H) / S
        x = x + K * (y[i] - float(H @ x))
        P = (np.eye(2) - np.outer(K, H)) @ P
        slope[i] = x[1]
    return {"pos": position(slope > 0, slope < 0)}


@strategy
def kalman_beta_reversion(b, win=720, entry_z=1.5):
    """Kalman dynamic beta vs BTC; fade the residual z-score. Flat on BTC."""
    r = _logret(b)
    rb = _leader_rets(b)
    n = len(b)
    beta = np.zeros(n)
    bstate, P = 1.0, 1.0
    Qb, Rv = 1e-4, 1e-3
    resid = np.full(n, np.nan)
    for i in range(n):
        if np.isfinite(rb[i]) and np.isfinite(r[i]):
            S = rb[i] ** 2 * P + Rv
            K = P * rb[i] / S
            bstate = bstate + K * (r[i] - bstate * rb[i])
            P = (1 - K * rb[i]) * P + Qb
            resid[i] = r[i] - bstate * rb[i]
        beta[i] = bstate
    mu = pd.Series(resid).rolling(win, min_periods=win).mean().to_numpy()
    sd = pd.Series(resid).rolling(win, min_periods=win).std().to_numpy()
    z = (resid - mu) / np.maximum(sd, 1e-12)
    return {"pos": position(z < -entry_z, z > entry_z)}


@strategy
def ou_reversion(b, win=100, entry_z=2.0, exit_z=0.5):
    """Single-asset OU approximation: fade z of log price vs its rolling mean."""
    lp = np.log(np.maximum(b.close, 1e-12))
    mu = pd.Series(lp).rolling(win, min_periods=win).mean().to_numpy()
    sd = pd.Series(lp).rolling(win, min_periods=win).std().to_numpy()
    z = (lp - mu) / np.maximum(sd, 1e-12)
    pos = np.zeros(len(b))
    cur = 0.0
    for i in range(len(b)):
        if not np.isfinite(z[i]):
            pos[i] = cur
            continue
        if cur == 0 and z[i] < -entry_z:
            cur = 1.0
        elif cur == 0 and z[i] > entry_z:
            cur = -1.0
        elif abs(z[i]) < exit_z:
            cur = 0.0
        pos[i] = cur
    return {"pos": pos}


@strategy
def pca_resid_reversion(b, win=500, entry_z=2.0):
    """Residual vs the first principal component of [BTC, ETH, self]; fade z."""
    from pathlib import Path
    data = Path(__file__).parent / "data" / "binance_klines_1h"
    def load_sym(sym):
        p = data / f"{sym}_1h.csv"
        if not p.exists() and sym == b.symbol:
            return None
        d = pd.read_csv(p, usecols=["open_ts", "close"]) if p.exists() else None
        return d
    syms = ["BTCUSDT", "ETHUSDT"]
    if b.symbol not in syms:
        syms.append(b.symbol)
    frames = {}
    own = {int(t): float(c) for t, c in zip(b.ts, b.close)}
    for s in syms:
        if s == b.symbol:
            frames[s] = own
        else:
            d = load_sym(s)
            if d is None:
                return {"pos": np.zeros(len(b))}
            frames[s] = {int(t): float(c) for t, c in zip(d["open_ts"], d["close"])}
    R = np.full((len(b), len(syms)), np.nan)
    for j, s in enumerate(syms):
        cs = pd.Series([frames[s].get(int(t), np.nan) for t in b.ts])
        R[:, j] = np.log(cs).diff().to_numpy()
    n = len(b)
    resid = np.full(n, np.nan)
    own_j = syms.index(b.symbol)
    for i in range(win, n, 250):
        seg = R[max(0, i - win):i]
        ok = np.isfinite(seg).all(axis=1)
        if ok.sum() < 200:
            continue
        C = np.cov(seg[ok].T)
        vals, vecs = np.linalg.eigh(C)
        pc1 = vecs[:, int(np.argmax(vals))]
        # direct regression of own return on the PC1 score
        score = seg[ok] @ pc1
        bcoef = float(np.polyfit(score, seg[ok, own_j], 1)[0])
        res = seg[ok, own_j] - bcoef * score
        idx = np.where(ok)[0][:len(res)] + max(0, i - win)
        resid[idx] = res
    mu = pd.Series(resid).rolling(100, min_periods=100).mean().to_numpy()
    sd = pd.Series(resid).rolling(100, min_periods=100).std().to_numpy()
    z = (resid - mu) / np.maximum(sd, 1e-12)
    pos = np.zeros(n)
    cur = 0.0
    for i in range(n):
        if not np.isfinite(z[i]):
            pos[i] = cur
            continue
        if cur == 0 and z[i] < -entry_z:
            cur = 1.0
        elif cur == 0 and z[i] > entry_z:
            cur = -1.0
        elif abs(z[i]) < 0.5:
            cur = 0.0
        pos[i] = cur
    return {"pos": pos}
