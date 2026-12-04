#!/usr/bin/env python3
"""
_quant_metrics_selftest.py — known-answer checks for quant_metrics additions.
Convention: VaR/CVaR are LOSS MAGNITUDES in PERCENT (positive = loss).

Test A (per-bar): r = [0.01, -0.02, 0.005, -0.05, 0.03, -0.01, 0.02, -0.015,
0.04, -0.005]; sorted: [-0.05, -0.02, -0.015, -0.01, -0.005, 0.005, 0.01,
0.02, 0.03, 0.04]. 5th percentile, linear interp: pos = 0.05*9 = 0.45 ->
-0.05 + 0.45*0.03 = -0.0365 -> VaR95 = 3.65%. CVaR95 = mean of obs <= that
= mean([-0.05]) = 5.0%. 1st percentile: pos = 0.09 -> -0.0473 -> VaR99 =
4.73%, CVaR99 = 5.0%.

Test B (scorecard daily aggregation): 30 days at 24 bars/day; daily returns
= 26 days +0.2%, then [-1%, -2%, -5%, -3%]. Sorted: [-5,-3,-2,-1, +0.2 x26].
n=30. 5th pct pos = 29*0.05 = 1.45 -> -3 + 0.45*1 = -2.55 -> VaR95 = 2.55%.
CVaR95 = mean([-5,-3]) = 4.0%. 1st pct pos = 0.29 -> -5 + 0.29*2 = -4.42 ->
VaR99 = 4.42%. CVaR99 = mean([-5]) = 5.0%. Bar returns are the exact 24th
root of each daily return, so daily compounding reproduces them exactly.
"""
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))

import numpy as np

import quant_metrics as qm


def main() -> int:
    fails = []

    r = [0.01, -0.02, 0.005, -0.05, 0.03, -0.01, 0.02, -0.015, 0.04, -0.005]
    vc = qm.historical_var_cvar(r, levels=(0.95, 0.99))
    for k, exp in {"var_95_pct": 3.65, "cvar_95_pct": 5.0,
                   "var_99_pct": 4.73, "cvar_99_pct": 5.0}.items():
        got = vc.get(k)
        if got is None or abs(got - exp) > 1e-9:
            fails.append(f"A/{k}: expected {exp}, got {got}")
        else:
            print(f"PASS A/{k} = {got}")

    short = qm.historical_var_cvar(r[:5])
    if short != {}:
        fails.append(f"A/short: should return {{}}, got {short}")
    else:
        print("PASS A/short-series guard returns empty dict")

    daily_rets = [0.002] * 26 + [-0.01, -0.02, -0.05, -0.03]
    bars = []
    eq = [100.0]
    for rd in daily_rets:
        rb = (1.0 + rd) ** (1.0 / 24.0) - 1.0
        for _ in range(24):
            eq.append(eq[-1] * (1.0 + rb))
    art = {
        "run_id": "selftest", "strategy": "selftest", "symbol": "TESTUSDT",
        "timeframe": "1h",
        "metrics": {"return_pct": 0.0, "max_dd_pct": 5.0},
        "equity_curve": eq,
    }
    card = qm.compute_artifact_scorecard(art)
    v = card.get("var_cvar") or {}
    if v.get("bars_per_day") != 24 or v.get("n_days") != 30:
        fails.append(f"B/aggregation: bars_per_day={v.get('bars_per_day')} n_days={v.get('n_days')}")
    else:
        print(f"PASS B/aggregation bars_per_day={v['bars_per_day']} n_days={v['n_days']}")
    for k, exp in {"var_95_pct": 2.55, "cvar_95_pct": 4.0,
                   "var_99_pct": 4.42, "cvar_99_pct": 5.0}.items():
        got = v.get(k)
        if got is None or abs(got - exp) > 1e-6:
            fails.append(f"B/{k}: expected {exp}, got {got}")
        else:
            print(f"PASS B/{k} = {got}")

    # ── audit regressions (2026-12-04) ─────────────────────────────────────
    # C. Sortino denominator = ALL n observations (target downside deviation).
    #    r below: mean = 0.045/6 = 0.0075; shortfalls -0.01, -0.02;
    #    dd = sqrt((0.01^2 + 0.02^2)/6) = sqrt(0.0005/6); x sqrt(12).
    #    The old (wrong) denominator averaged over the 2 negative bars only
    #    and returned 1.64317 = the right answer x sqrt(2/6).
    sr = qm.annualized_sortino([0.02, 0.01, -0.01, 0.03, -0.02, 0.015], periods_per_year=12)
    exp_sr = 0.0075 / math.sqrt(0.0005 / 6.0) * math.sqrt(12.0)
    if abs(sr - exp_sr) > 1e-12:
        fails.append(f"C/sortino: expected {exp_sr:.5f} (dd over all n), got {sr:.5f}")
    else:
        print(f"PASS C/sortino denominator = all n -> {sr:.5f}")
    no_down = qm.annualized_sortino([0.01, 0.02, 0.03], periods_per_year=12)
    if no_down != float("inf"):
        fails.append(f"C/sortino no downside: expected inf, got {no_down}")
    else:
        print("PASS C/sortino no observation below target -> inf")

    # D. Calmar: ruin is -100 %, insolvency below it is -inf (used to raise
    #    TypeError: fractional power of a negative base is complex).
    for net, exp in ((100.0, (math.sqrt(2.0) - 1.0) * 100.0 / 50.0),
                     (-100.0, -2.0), (-105.0, float("-inf")), (float("nan"), float("nan"))):
        got = qm.calmar_ratio(net, 50.0, 2.0)
        if math.isnan(exp):
            same = math.isnan(got)
        elif exp == float("-inf"):
            same = got == exp
        else:
            same = abs(got - exp) < 1e-12
        if not same:
            fails.append(f"D/calmar net={net}: expected {exp}, got {got}")
        else:
            print(f"PASS D/calmar net={net} -> {got}")

    # E. Annualization is parsed from the label and follows the calendar.
    for tf, exp in (("1h", 365.25 * 24), ("30m", 365.25 * 48), ("3m", 365.25 * 480),
                    ("8h", 365.25 * 3), ("240m", 365.25 * 6), ("1w", 365.25 / 7),
                    ("1M", 12.0), ("renko", None)):
        got = qm.bars_per_year(tf)
        if None if got is None else round(got, 9) != (None if exp is None else round(exp, 9)):
            fails.append(f"E/bars_per_year {tf}: expected {exp}, got {got}")
        else:
            print(f"PASS E/bars_per_year {tf} = {got}")
    for tf, eq, exp in (("1d", True, 252.0), ("5m", True, 252.0 * 78), ("1d", False, 365.25)):
        got = qm.bars_per_year(tf, eq)
        if abs(got - exp) > 1e-9:
            fails.append(f"E/bars_per_year {tf} equities={eq}: expected {exp}, got {got}")
        else:
            print(f"PASS E/bars_per_year {tf} equities={eq} = {got}")
    for tf, eq, exp in (("1d", False, 1), ("1d", True, 1), ("5m", False, 288), ("5m", True, 78),
                        ("30m", False, 48), ("65m", False, None), ("1w", False, None), ("renko", False, None)):
        got = qm.bars_per_day(tf, eq)
        if got != exp:
            fails.append(f"E/bars_per_day {tf} equities={eq}: expected {exp}, got {got}")
        else:
            print(f"PASS E/bars_per_day {tf} equities={eq} = {got}")

    # F. The scorecard survives a ruined book and says which calendar it used.
    ruined = {
        "run_id": "selftest", "strategy": "selftest", "symbol": "TESTUSDT",
        "timeframe": "30m",
        "metrics": {"return_pct": -105.0, "max_dd_pct": 100.0},
        "equity_curve": [100.0, 95.0, 90.0, 80.0, 50.0, 0.0, -5.0],
        "inputs": [{"path": "data/binance_klines_15m/TESTUSDT_15m.csv"}],
    }
    card = qm.compute_artifact_scorecard(ruined)
    if card.get("calmar_ratio") is not None or card.get("annualization", {}).get("bars_per_year") != 365.25 * 48:
        fails.append(f"F/ruined scorecard: calmar={card.get('calmar_ratio')} "
                     f"annualization={card.get('annualization')}")
    else:
        print("PASS F/ruined book: scorecard computed, calmar=None (insolvent), 30m factor applied")
    ruined["inputs"] = [{"path": "data/alpaca_1d/SPY_1d.csv"}]
    ruined["timeframe"] = "1d"
    card = qm.compute_artifact_scorecard(ruined)
    if card.get("annualization") != {"bars_per_year": 252.0, "calendar": "equities_rth"}:
        fails.append(f"F/equities calendar: got {card.get('annualization')}")
    else:
        print("PASS F/equities daily bar annualized on 252 sessions")

    if fails:
        print("SELFTEST FAILED:")
        for f in fails:
            print("  " + f)
        return 1
    print("ALL PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
