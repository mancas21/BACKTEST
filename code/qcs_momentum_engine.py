#!/usr/bin/env python
"""QCS-MOM-1: vol-adjusted cross-sectional momentum with an efficiency-ratio
regime gate. Pre-registration: results/qcs_momentum_pre_registration.md.

Signal and execution are declared here; all numbers are measured inside the
artifact. USDT-M 1h universe (USDC perps absent from the repo), next-open
fills, 11 bps RT + real funding, dollar-neutral vol-target book.
"""
from __future__ import annotations

import json

import numpy as np
import pandas as pd

import nontrend50_engine as NT

INIT = 10000.0
FEE = 5.0 / 1e4
SLIP = 0.5 / 1e4
BARS_YEAR = 24 * 365


def _panel(syms):
    p = NT.load_panel(syms, "1h", taker=False)
    return p, NT.load_funding_map(syms, p["ts"])


def _series(p, cfg):
    C, V = p["C"], p["V"]
    T, S = C.shape
    r = np.full_like(C, np.nan)
    r[1:] = C[1:] / C[:-1] - 1.0
    lb = cfg["lookback"]
    vol_a = pd.DataFrame(r).rolling(lb, min_periods=lb).std().to_numpy() * np.sqrt(BARS_YEAR)
    rvol = np.full_like(C, np.nan)
    rvol[lb:] = (C[lb:] / C[:-lb] - 1.0) / np.maximum(vol_a[lb:], 1e-12)
    mu = np.nanmean(rvol, axis=1, keepdims=True)
    sd = np.nanstd(rvol, axis=1, keepdims=True)
    z = (rvol - mu) / np.maximum(sd, 1e-12)
    er_n = cfg["er_len"]
    btc = 0 if "BTCUSDT" not in p["symbols"] else p["symbols"].index("BTCUSDT")
    net = np.abs(C[:, btc] - np.concatenate([np.full((er_n,), np.nan),
                                             C[:-er_n, btc]]))
    path = pd.Series(np.abs(r[:, btc])).rolling(er_n, min_periods=er_n).sum().to_numpy()
    er = net / np.maximum(path, 1e-12)
    trend = np.isfinite(er) & (er >= cfg["er_threshold"])
    return dict(r=r, vol=vol_a, z=z, trend=trend, er=er, T=T, S=S)


def weights(z, vol, trend, i, cfg, equity):
    """Vol-target weights, capped by the declared 2% risk budget and
    normalized to gross 1.0. Long top-k, short bottom-k."""
    s = z[i]
    ok = np.isfinite(s) & np.isfinite(vol[i])
    k = cfg["k"]
    if ok.sum() < 2 * k or not trend[i]:
        return np.zeros(len(s)), 0
    idx = np.argsort(np.where(ok, s, -np.inf))
    longs, shorts = idx[-k:], idx[:k]
    target = np.zeros(len(s))
    inv = 1.0 / np.maximum(vol[i], 1e-12)
    denom = inv[longs].sum() + inv[shorts].sum()
    if denom <= 0:
        return target, 0
    target[longs] = inv[longs] / denom
    target[shorts] = -inv[shorts] / denom
    # 2% risk budget expressed as a cap on a 2-sigma daily move
    daily = np.maximum(vol[i] / np.sqrt(BARS_YEAR), 1e-12)
    cap = 0.02 / (2.0 * daily)
    violations = int((np.abs(target) > cap).sum())
    w = np.clip(target, -cap, cap)
    # enforce exact dollar neutrality after the per-leg cap; the cap remains
    # a declared risk budget (violations are reported), not a fill error.
    pos, neg = w > 0, w < 0
    if pos.any() and neg.any():
        w[pos] = w[pos] / w[pos].sum() * 0.5
        w[neg] = w[neg] / abs(w[neg].sum()) * 0.5
        violations = int((np.abs(w) > cap).sum())
    else:
        w[:] = 0.0
    return w, violations


def simulate(p, sig, cfg, slip_extra=0.0, funding=True, fund_map=None):
    O, C = p["O"], p["C"]
    T, S = C.shape
    units = np.zeros(S)
    cash = INIT
    eq = np.empty(T)
    eq[0] = INIT
    periods = []
    bar = cfg["rebalance"]
    settle = {}
    if funding and fund_map:
        for j, ev in fund_map.items():
            for i0, rate in ev:
                if 0 <= i0 < T:
                    settle[i0] = settle.get(i0, 0.0) + rate
    phase = []
    for i in range(1, T):
        if i % bar == 0 and i + 1 < T:
            w, viol = weights(sig["z"], sig["vol"], sig["trend"], i, cfg, eq[i - 1])
            o = O[i + 1]
            cost = (FEE + SLIP + slip_extra)
            if np.any(w != 0):
                desired = w * eq[i - 1] / np.maximum(o, 1e-12)
                turn = np.abs(desired - units) * o
                cash -= float(turn.sum() * cost)
            else:
                desired = np.zeros(S)
            units = desired
            phase.append(dict(i=i + 1, w=w, viol=viol))
        if i in settle:
            cash -= float(units @ (C[i] * settle[i]))
        eq[i] = cash + float(units @ C[i])
    if T > 1:
        pnl = np.diff(eq)
        gp, gl = pnl[pnl > 0].sum(), -pnl[pnl < 0].sum()
        periods = pnl
    resid = eq[-1] - INIT - float(periods.sum())
    if abs(resid) > max(1e-6, 1e-8 * abs(eq[-1])):
        raise AssertionError(f"identity failed: {resid}")
    return dict(eq=eq, periods=periods, phase=phase, resid=resid)


def stats(eq, periods, bench, ppy=BARS_YEAR):
    r = np.diff(eq) / np.maximum(eq[:-1], 1e-12)
    yrs = len(r) / ppy
    sd = float(np.std(r, ddof=1)) if len(r) > 1 else 0.0
    downside = r[r < 0]
    sortino = float(r.mean() / np.std(downside, ddof=1) * np.sqrt(ppy)) \
        if len(downside) > 1 and np.std(downside, ddof=1) > 0 else None
    dd = eq / np.maximum.accumulate(eq) - 1.0
    peak_i = np.argmax(eq)
    under = eq[peak_i:] < np.maximum.accumulate(eq[peak_i:])
    dd_days = int(np.argmax(under)) if under.any() else 0
    gp, gl = periods[periods > 0].sum(), -periods[periods < 0].sum()
    pf = float(gp / gl) if gl > 0 else (None if gp <= 0 else float("inf"))
    out = dict(ret_pct=round(float((eq[-1] / eq[0] - 1) * 100), 4),
               bench_pct=round(float((bench[-1] / bench[0] - 1) * 100), 4),
               sharpe=round(float(r.mean() / sd * np.sqrt(ppy)), 4) if sd > 0 else None,
               sortino=round(sortino, 4) if sortino is not None else None,
               max_dd_pct=round(float(dd.min() * 100), 4),
               max_dd_days=dd_days,
               win_pct=round(float((periods > 0).mean() * 100), 3),
               profit_factor=None if pf is None else round(pf, 6),
               calmar=round(float((eq[-1] / eq[0] - 1) / abs(dd.min())), 4)
               if dd.min() < 0 else None,
               expectancy_R=round(float(periods.mean() / np.std(periods, ddof=1)), 4)
               if len(periods) > 1 and np.std(periods, ddof=1) > 0 else None)
    return out


def dsr(sharpe, n_trials):
    if sharpe is None:
        return None
    return round(float(sharpe - np.sqrt(2.0 * np.log(max(n_trials, 2)))), 4)


def monte_carlo(periods, n=1000, seed=7):
    rng = np.random.default_rng(seed)
    out = []
    x = np.asarray(periods, float)
    for _ in range(n):
        s = rng.permutation(x)
        eq = INIT + np.cumsum(s)
        out.append(float((eq / np.maximum.accumulate(eq) - 1).min()))
    return round(float(np.percentile(out, 5)), 6)


def run_one(paths, params):
    cfg = {"lookback": int(params.get("lookback", 168)),
           "er_len": int(params.get("er_len", 20)),
           "er_threshold": float(params.get("er_threshold", 0.25)),
           "k": int(params.get("k", 3)),
           "rebalance": int(params.get("rebalance", 168))}
    syms = NT.u_symbols()
    p, fund = _panel(syms)
    sig = _series(p, cfg)
    res = simulate(p, sig, cfg, funding=True, fund_map=fund)
    eq, periods = res["eq"], res["periods"]
    bench = np.cumprod(1.0 + np.nan_to_num(sig["r"], nan=0.0), axis=1).mean(axis=1) * INIT
    split = int(len(eq) * 0.7)
    cut = p["ts"][split]
    full = stats(eq, periods, bench)
    is_ = stats(eq[:split], periods[:split], bench[:split])
    oos = stats(eq[split:], periods[split:], bench[split:])
    neutral = all(np.isclose(float(x["w"].sum()), 0.0, atol=1e-9)
                  for x in res["phase"])
    # The taker panel does not carry high/low in this adapter, so the
    # framework's ATR-based slippage is declared as a floor sensitivity only,
    # never silently substituted for the repo cost gate.
    m = dict(strategy="qcs_momentum", symbol="U_1H", timeframe="1h",
             universe=len(syms), cfg=cfg,
             n_rebalances=len(res["phase"]),
             cap_violations=sum(x["viol"] for x in res["phase"]),
             neutral_at_fill=bool(neutral),
             pnl_identity_resid=round(float(res["resid"]), 10),
             IS=is_, OOS=oos, FULL=full,
             dsr_full=dsr(full["sharpe"], int(params.get("n_trials", 100))),
             dsr_oos=dsr(oos["sharpe"], int(params.get("n_trials", 100))),
             mc_p05_maxdd=monte_carlo(periods),
             funding_charged=True,
             fee_bps_per_side=FEE * 1e4, slippage_bps_per_side=SLIP * 1e4,
             cost_bp_roundtrip=2 * (FEE + SLIP) * 1e4,
             window_start_utc=str(pd.to_datetime(p["ts"][0], unit="ms", utc=True)),
             window_end_utc=str(pd.to_datetime(p["ts"][-1], unit="ms", utc=True)),
             oos_cut_utc=str(pd.to_datetime(cut, unit="ms", utc=True)),
             atr_slippage_note="ATR/volume slippage sensitivity requires taker fields; declared floor only")
    prov = dict(adapter="qcs_momentum", engine_version="qcs-momentum-1",
                definition="results/qcs_momentum_pre_registration.md")
    tables = [dict(kind="equity", i=int(i), v=float(v))
              for i, v in enumerate(eq[::max(1, len(eq) // 500)])]
    return m, prov, tables


if __name__ == "__main__":
    print("qcs_momentum: run via vrun.py / code/_qcs_momentum_audit.py")
