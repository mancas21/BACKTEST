#!/usr/bin/env python
"""QCS-LL1: BTC/ETH lead-lag into higher-beta alts. Pre-registration:
results/qcs_ll1_pre_registration.md. Signals on closed bars, next-open fills,
repo 11 bps RT + real funding. No OI/liquidation data is used or invented."""
from __future__ import annotations

import numpy as np
import pandas as pd

import nontrend50_engine as NT
import qcs_momentum_engine as Q

LEADERS = ["BTCUSDT", "ETHUSDT"]
FOLLOWERS = ["SOLUSDT", "AVAXUSDT", "LINKUSDT"]
SYMS = LEADERS + FOLLOWERS
FEE = 5.0 / 1e4
SLIP = 0.5 / 1e4


def ret(C, n):
    r = np.full_like(C, np.nan)
    r[n:] = C[n:] / C[:-n] - 1.0
    return r


def features(p, cfg):
    C = p["C"]
    T, S = C.shape
    r1 = ret(C, 1)
    k = cfg["k"]
    rk = ret(C, k)
    lb = cfg["beta_window"]
    i_btc = SYMS.index("BTCUSDT")
    i_eth = SYMS.index("ETHUSDT")
    # leader return = mean of BTC/ETH 1h returns (both closed)
    lead = np.nanmean(r1[:, [i_btc, i_eth]], axis=1)
    lser = pd.Series(lead)
    var = lser.rolling(lb, min_periods=lb).var().to_numpy()
    cov = np.column_stack([
        pd.Series(r1[:, j]).rolling(lb, min_periods=lb).cov(lser).to_numpy()
        for j in range(S)])
    corr = np.column_stack([
        pd.Series(r1[:, j]).rolling(lb, min_periods=lb).corr(lser).to_numpy()
        for j in range(S)])
    beta = cov / np.maximum(var[:, None], 1e-12)
    leader_k = ret(C, k)[:, [i_btc, i_eth]].mean(axis=1)[:, None]
    resid = rk - beta * leader_k
    mu = np.nanmean(resid[:, len(LEADERS):], axis=1, keepdims=True)
    sd = np.nanstd(resid[:, len(LEADERS):], axis=1, keepdims=True)
    z = (resid - mu) / np.maximum(sd, 1e-12)
    er_n = cfg["er_len"]
    net = np.abs(C[:, i_btc] - np.concatenate([np.full((er_n,), np.nan),
                                               C[:-er_n, i_btc]]))
    path = pd.Series(np.abs(r1[:, i_btc])).rolling(er_n, min_periods=er_n).sum().to_numpy()
    er = net / np.maximum(path, 1e-12)
    trend = np.isfinite(er) & (er >= cfg["er_threshold"])
    ok = corr > 0
    return dict(z=z, trend=trend, ok=ok, beta=beta, resid=resid, T=T, S=S)


def simulate(p, f, cfg, funding_map=None):
    O, C = p["O"], p["C"]
    T, S = C.shape
    INIT = 10000.0
    cash, eq = INIT, np.empty(T)
    eq[0] = INIT
    qty = np.zeros(S)
    entry_i = np.full(S, -1)
    entry_px = np.zeros(S)
    entry_fee = np.zeros(S)
    trades = []
    settle = {}
    for j, ev in (funding_map or {}).items():
        for i0, rate in ev:
            if 0 <= i0 < T and j < S:
                settle[i0] = settle.get(i0, 0.0) + rate
    z = f["z"]
    for i in range(1, T):
        for j in range(len(LEADERS), S):
            if qty[j] != 0:
                held = i - entry_i[j]
                zn = z[i, j]
                if (not np.isfinite(zn) or abs(zn) < cfg["exit_z"] or
                        held >= cfg["max_hold"] or not f["ok"][i, j] or
                        not f["trend"][i]):
                    side = int(np.sign(qty[j]))
                    fill = O[i, j] * (1 - SLIP * side)
                    fee = abs(qty[j] * fill) * FEE
                    cash += qty[j] * fill - fee
                    trades.append(dict(i=entry_i[j], out=i, side=side,
                                       pnl=qty[j] * (fill - entry_px[j]) -
                                       entry_fee[j] - fee))
                    qty[j], entry_i[j], entry_px[j], entry_fee[j] = 0.0, -1, 0.0, 0.0
        active = int(np.count_nonzero(qty))
        for j in range(len(LEADERS), S):
            if qty[j] == 0 and active < 3 and f["ok"][i, j] and f["trend"][i]:
                zn = z[i, j]
                side = 1 if np.isfinite(zn) and zn > cfg["entry_z"] else \
                    -1 if np.isfinite(zn) and zn < -cfg["entry_z"] else 0
                if side:
                    px = O[i, j] * (1 + SLIP * side)
                    notional = 0.30 * (cash + float(qty @ C[i]))
                    qty[j] = side * notional / px
                    entry_px[j], entry_i[j] = px, i
                    entry_fee[j] = abs(qty[j] * px) * FEE
                    cash -= qty[j] * px + entry_fee[j]
                    active += 1
        if i in settle:
            cash -= float(qty @ (C[i] * np.array([settle.get(j, 0.0)
                                                  for j in range(S)])))
        eq[i] = cash + float(qty @ C[i])
    if np.any(qty):
        for j in np.where(qty != 0)[0]:
            side = int(np.sign(qty[j]))
            fill = C[-1, j] * (1 - SLIP * side)
            fee = abs(qty[j] * fill) * FEE
            cash += qty[j] * fill - fee
            trades.append(dict(i=entry_i[j], out=T - 1, side=side,
                               pnl=qty[j] * (fill - entry_px[j]) -
                               entry_fee[j] - fee))
        qty[:] = 0.0
        eq[-1] = cash
    resid = eq[-1] - INIT - sum(t["pnl"] for t in trades)
    if abs(resid) > max(1e-6, 1e-8 * abs(eq[-1])):
        raise AssertionError(f"identity failed: {resid}")
    return dict(eq=eq, trades=trades, resid=resid)


def run_one(paths, params):
    cfg = dict(k=int(params.get("k", 3)),
               beta_window=int(params.get("beta_window", 240)),
               er_len=int(params.get("er_len", 20)),
               er_threshold=float(params.get("er_threshold", 0.25)),
               entry_z=float(params.get("entry_z", 1.0)),
               exit_z=float(params.get("exit_z", 0.25)),
               max_hold=int(params.get("max_hold", 24)))
    p = NT.load_panel(SYMS, "1h", taker=False)
    fund = NT.load_funding_map(SYMS, p["ts"])
    fund = {SYMS.index(s): ev for s, ev in fund.items() if s in SYMS}
    f = features(p, cfg)
    r = simulate(p, f, cfg, fund)
    eq = r["eq"]
    periods = np.diff(eq)
    C = p["C"]
    bench = np.cumprod(1.0 + np.nan_to_num(ret(C, 1), nan=0.0), axis=1).mean(axis=1) * 10000.0
    split = int(len(eq) * 0.7)
    full = Q.stats(eq, periods, bench)
    is_ = Q.stats(eq[:split], periods[:split], bench[:split])
    oos = Q.stats(eq[split:], periods[split:], bench[split:])
    m = dict(strategy="qcs_ll1", symbol="LL_1H", timeframe="1h", cfg=cfg,
             leaders=LEADERS, followers=FOLLOWERS,
             IS=is_, OOS=oos, FULL=full,
             dsr_full=Q.dsr(full["sharpe"], int(params.get("n_trials", 100))),
             dsr_oos=Q.dsr(oos["sharpe"], int(params.get("n_trials", 100))),
             mc_p05_maxdd=Q.monte_carlo(periods),
             funding_charged=True, fee_bps_per_side=FEE * 1e4,
             slippage_bps_per_side=SLIP * 1e4,
             cost_bp_roundtrip=2 * (FEE + SLIP) * 1e4,
             bars=int(len(eq)),
             window_start_utc=str(pd.to_datetime(p["ts"][0], unit="ms", utc=True)),
             window_end_utc=str(pd.to_datetime(p["ts"][-1], unit="ms", utc=True)))
    prov = dict(adapter="qcs_ll1", engine_version="qcs-ll1-1",
                definition="results/qcs_ll1_pre_registration.md")
    tables = [dict(kind="equity", i=int(i), v=float(v))
              for i, v in enumerate(eq[::max(1, len(eq) // 500)])]
    return m, prov, tables


if __name__ == "__main__":
    print("qcs_ll1: run via vrun.py / code/_qcs_ll1_audit.py")
