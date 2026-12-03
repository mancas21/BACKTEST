#!/usr/bin/env python
"""QCS-CI1: rolling-cointegration statistical arbitrage. Pre-registration:
results/qcs_ci1_pre_registration.md. ADF is evaluated at each daily
rebalance on the trailing window (declared subset of a fully rolling test)."""
from __future__ import annotations

import numpy as np
import pandas as pd
from statsmodels.tsa.stattools import adfuller

import nontrend50_engine as NT
import qcs_momentum_engine as Q

PAIRS = [("BTCUSDT", "ETHUSDT"), ("ETHUSDT", "SOLUSDT"),
         ("ETHUSDT", "AVAXUSDT"), ("ETHUSDT", "LINKUSDT"),
         ("SOLUSDT", "AVAXUSDT"), ("SOLUSDT", "LINKUSDT"),
         ("SOLUSDT", "SUIUSDT")]
SYMS = sorted({s for p in PAIRS for s in p})
FEE, SLIP = 5.0 / 1e4, 0.5 / 1e4


def pair_state(la, lb, win, z_in, z_out):
    """OLS beta, ADF p-value and half-life on the trailing window."""
    y, x = np.log(la[-win:]), np.log(lb[-win:])
    beta, intercept = np.polyfit(x, y, 1)
    spread = y - beta * x - intercept
    p = adfuller(spread, maxlag=1, autolag=None)[1]
    if len(spread) > 2 and np.std(spread) > 0:
        phi = float(np.polyfit(spread[:-1], spread[1:], 1)[0])
        hl = -np.log(2.0) / np.log(phi) if 0 < phi < 1 else np.inf
    else:
        hl = np.inf
    z = (spread[-1] - spread.mean()) / max(spread.std(), 1e-12)
    return beta, p, hl, z


def run_one(paths, params):
    win = int(params.get("window", 720))
    z_in = float(params.get("entry_z", 2.0))
    z_out = float(params.get("exit_z", 0.5))
    reb = int(params.get("rebalance", 24))
    p = NT.load_panel(SYMS, "1h", taker=False)
    fund = NT.load_funding_map(SYMS, p["ts"])
    C, O = p["C"], p["O"]
    T = len(p["ts"])
    idx = {s: i for i, s in enumerate(SYMS)}
    fund_i = {idx[s]: ev for s, ev in fund.items() if s in idx}
    settle = {}
    for j, ev in fund_i.items():
        for i0, rate in ev:
            if 0 <= i0 < T:
                settle[i0] = settle.get(i0, 0.0) + rate
    cash, eq = 10000.0, np.full(T, 10000.0)
    pos = {}
    spends = 0
    adf_hits = 0
    for i in range(win, T):
        if (i - win) % reb == 0 and i + 1 < T:
            for (a, b) in PAIRS:
                ia, ib = idx[a], idx[b]
                beta, pv, hl, z = pair_state(
                    C[:i + 1, ia], C[:i + 1, ib], win, z_in, z_out)
                if pv < 0.05:
                    adf_hits += 1
                key = (ia, ib)
                if key in pos and (abs(z) < z_out or pv >= 0.10 or
                                   not (4 <= hl <= 96)):
                    qa, qb = pos[key]["qa"], pos[key]["qb"]
                    fa, fb = O[i + 1, ia], O[i + 1, ib]
                    cash += qa * fa + qb * fb - \
                        (abs(qa * fa) + abs(qb * fb)) * FEE
                    pos.pop(key, None)
                elif key not in pos and pv < 0.05 and 4 <= hl <= 96 and \
                        abs(z) > z_in:
                    cap = 0.5 * (cash + float(sum(
                        v["qa"] * C[i, k[0]] + v["qb"] * C[i, k[1]]
                        for k, v in pos.items()))) / len(PAIRS)
                    side = -1 if z > 0 else 1   # long cheap leg, short rich
                    fa, fb = O[i + 1, ia], O[i + 1, ib]
                    qa = side * cap / fa
                    qb = -side * beta * cap / fb
                    cash -= (abs(qa * fa) + abs(qb * fb)) * FEE
                    pos[key] = dict(qa=qa, qb=qb)
                    spends += 1
        if i in settle:
            rate = settle[i]
            for (ia, ib), q in pos.items():
                cash -= float(q["qa"] * C[i, ia] + q["qb"] * C[i, ib]) * rate
        eq[i] = cash + float(sum(v["qa"] * C[i, k[0]] + v["qb"] * C[i, k[1]]
                                 for k, v in pos.items()))
    periods = np.diff(eq)
    bret = np.zeros_like(C)
    bret[1:] = C[1:] / C[:-1] - 1.0
    bench = np.cumprod(1.0 + np.nan_to_num(bret, nan=0.0), axis=1).mean(axis=1) * 10000.0
    split = int(T * 0.7)
    full, is_, oos = (Q.stats(eq, periods, bench),
                      Q.stats(eq[:split], periods[:split], bench[:split]),
                      Q.stats(eq[split:], periods[split:], bench[split:]))
    m = dict(strategy="qcs_ci1", symbol="CI_1H", timeframe="1h",
             window=win, entry_z=z_in, exit_z=z_out, rebalance=reb,
             pairs=[f"{a}-{b}" for a, b in PAIRS],
             n_entries=spends, adf_hits=adf_hits, IS=is_, OOS=oos, FULL=full,
             dsr_full=Q.dsr(full["sharpe"], int(params.get("n_trials", 100))),
             dsr_oos=Q.dsr(oos["sharpe"], int(params.get("n_trials", 100))),
             mc_p05_maxdd=Q.monte_carlo(periods),
             funding_charged=True, fee_bps_per_side=FEE * 1e4,
             slippage_bps_per_side=SLIP * 1e4,
             cost_bp_roundtrip=2 * (FEE + SLIP) * 1e4,
             bars=T,
             window_start_utc=str(pd.to_datetime(p["ts"][0], unit="ms", utc=True)),
             window_end_utc=str(pd.to_datetime(p["ts"][-1], unit="ms", utc=True)))
    prov = dict(adapter="qcs_ci1", engine_version="qcs-ci1-1",
                definition="results/qcs_ci1_pre_registration.md")
    tables = [dict(kind="equity", i=int(i), v=float(v))
              for i, v in enumerate(eq[::max(1, T // 500)])]
    return m, prov, tables


if __name__ == "__main__":
    print("qcs_ci1: run via vrun.py")
