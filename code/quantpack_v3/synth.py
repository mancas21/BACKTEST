"""synth.py - SYNTHETIC panels for self-tests only. Nothing produced here is evidence of any edge.

make_panel(null) -> random walk with vol clustering, jumps, common factor, noisy volume/taker/funding (no edge by construction).
make_panel(trend=..., ou=..., xs_mom=...) plants a known edge so the engine/stat battery can be power-checked.
"""
from __future__ import annotations
import numpy as np
from core import Panel, build_asset, TF_MIN
import pandas as pd

SYMS12 = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "BNBUSDT", "ADAUSDT", "DOGEUSDT", "AVAXUSDT",
          "LINKUSDT", "NEARUSDT", "SUIUSDT", "HYPEUSDT"]


def make_panel(seed=0, syms=None, n_bars=17520, tf="1h", ann_vol=0.7, trend=0.0, ou=0.0, xs_mom=0.0,
               with_taker=True, with_funding=True, t0_ms=1_640_995_200_000):
    """trend: persistence of a Markov-switching drift regime (per-bar drift in sigma units, planted);
    ou: strength of mean reversion of price to a slow EMA (planted); xs_mom: cross-sectional drift = xs_mom * sigma * persistent rank."""
    rng = np.random.default_rng(seed)
    syms = syms or SYMS12
    tfm = TF_MIN[tf]
    m = len(syms)
    sig_bar = ann_vol / np.sqrt(525600.0 / tfm)
    # common factor with GARCH-like vol
    def garch(n, base, a=0.08, b=0.90):
        e = rng.standard_normal(n)
        s2 = base ** 2
        r = np.empty(n)
        v2 = np.empty(n)
        w = base ** 2 * (1 - a - b)
        for t in range(n):
            v2[t] = s2
            r[t] = np.sqrt(s2) * e[t]
            s2 = w + a * r[t] ** 2 + b * s2
        return r, v2
    fac, fac_v2 = garch(n_bars, sig_bar)
    # regime drift for trend
    drift_f = np.zeros(n_bars)
    if trend > 0:
        state = 1.0
        for t in range(n_bars):
            if rng.random() < 1.0 / 400:
                state = -state if rng.random() < 0.5 else state
            drift_f[t] = state * trend * sig_bar
    fac = fac + drift_f
    betas = rng.uniform(0.6, 1.4, m)
    betas[0] = 1.0
    rank_persist = rng.permutation(m) / (m - 1) - 0.5
    ts = t0_ms + np.arange(n_bars, dtype=np.int64) * tfm * 60_000
    assets = {}
    # funding settlement times every 8h aligned to 00/08/16 UTC
    first = (ts[0] // (8 * 3600_000) + 1) * 8 * 3600_000
    f_ts = np.arange(first, ts[-1] + 1, 8 * 3600_000, dtype=np.int64)
    for j, s in enumerate(syms):
        idio, idio_v2 = garch(n_bars, sig_bar * rng.uniform(0.6, 1.1))
        # arithmetic-martingale null: subtract half the conditional variance so E[P_t/P_{t-1}] = 1 for both sides
        r = betas[j] * fac + idio - 0.5 * (betas[j] ** 2 * fac_v2 + idio_v2)
        if xs_mom > 0:
            r = r + xs_mom * sig_bar * rank_persist[j]
        c = 3000.0 * np.exp(np.cumsum(r) + 0.0)
        if ou > 0:
            # plant mean reversion: subtract fraction of deviation from a 200-bar EMA (applied to log price)
            lp = np.log(c)
            e = lp[0]
            out = lp.copy()
            alpha = 2.0 / 201
            for t in range(1, n_bars):
                dev = out[t - 1] - e
                out[t] = out[t - 1] + (lp[t] - lp[t - 1]) - ou * dev
                e = e + alpha * (out[t] - e)
            c = np.exp(out)
        o = np.empty(n_bars)
        o[0] = c[0]
        o[1:] = c[:-1] * (1 + rng.normal(0, 0.08 * sig_bar, n_bars - 1))
        # intrabar extremes of a Brownian bridge from open to close, sampled exactly (inverse CDF of the bridge max/min):
        # continuous trading => a stop at level S is filled at ~S (no discretisation overshoot in the null)
        lo_, lc_ = np.log(o), np.log(c)
        s2_in = betas[j] ** 2 * fac_v2 + idio_v2
        d2 = (lc_ - lo_) ** 2
        mid = (lo_ + lc_) / 2
        Mx = mid + 0.5 * np.sqrt(d2 - 2 * s2_in * np.log(rng.random(n_bars)))
        Mn = mid - 0.5 * np.sqrt(d2 - 2 * s2_in * np.log(rng.random(n_bars)))
        h = np.exp(Mx)
        l = np.exp(Mn)
        absr = np.abs(r) / sig_bar
        v = np.exp(rng.normal(0, 0.5, n_bars) + 0.4 * np.log1p(absr)) * 1000.0
        d = dict(ts=ts, o=o, h=h, l=l, c=c, v=v)
        if with_taker:
            tbr = np.clip(0.5 + 0.12 * np.tanh(r / sig_bar) + rng.normal(0, 0.05, n_bars), 0.05, 0.95)
            d["tb"] = v * tbr
        df = pd.DataFrame(d)
        fr = None
        if with_funding:
            # funding: AR(1) around 1e-4, mildly positively linked to trailing 24h return
            lr = np.log(c)
            fr = np.empty(len(f_ts))
            x = 1e-4
            for k, t in enumerate(f_ts):
                i = min(int((t - ts[0]) // (tfm * 60_000)), n_bars - 1)
                back = max(0, i - int(24 * 60 / tfm))
                mom = lr[i] - lr[back]
                x = 0.85 * x + 0.15 * 1e-4 + 2e-4 * mom + rng.normal(0, 3e-5)
                fr[k] = x
        assets[s] = build_asset(s, df, tfm, f_ts if with_funding else None, fr, ts)
    return Panel(ts, tf, assets, list(syms))
