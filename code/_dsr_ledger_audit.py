#!/usr/bin/env python3
"""
_dsr_ledger_audit.py -- is the Deflated-Sharpe bar of G7 a measurement of
selection bias, or of something else? Read-only: prints to stdout.

G7 deflates a candidate's daily Sharpe with an expected maximum
(Bailey & Lopez de Prado 2014):

    SR0 = sqrt(V[SR_trials]) * [(1-g) Z^-1(1 - 1/N) + g Z^-1(1 - 1/(N e))]

V[SR_trials] is `TrialLedger.sr_variance()`: the cross-sectional variance of
the `sr_daily` values stored in the ledger. The estimator presumes the trials
are exchangeable noise around zero. This tool shows what the stored trials
actually are and what each estimator does to the bar:

  * the distribution of sr_daily (left tail, right tail, the share of the sum
    of squares contributed by the extreme trials);
  * the bar under the stored (cross-sectional) variance;
  * the bar under robust scales (winsorized, IQR, MAD) -- diagnostics only;
  * the bar under the SAMPLING variance, which is what the formula means when
    the trials have no skill: Var(SR_hat_n) ~ 1/(T_n - 1) for a trial with
    T_n daily observations. T_n is read from the artifact's own input span;
  * each bar expressed in t-units (SR0 * sqrt(T)) for a range of horizons.

Nothing here is a result of a strategy. It is a measurement of the ledger,
printed so a report can describe it and a calibration can be pre-registered.

Usage:
    python code/_dsr_ledger_audit.py
    python code/_dsr_ledger_audit.py --json
"""
from __future__ import annotations

import argparse
import json
import math
import os
import sys
from statistics import NormalDist

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

import vrun  # noqa: E402
import _gates_v2 as G  # noqa: E402

ND, GAMMA = NormalDist(), 0.5772156649015329
T_GRID = (250, 500, 1000, 2000)


def e_max_sigma(n_eff: float) -> float:
    """E[max of N standard normals] (Bailey & Lopez de Prado 2014)."""
    return ((1 - GAMMA) * ND.inv_cdf(1 - 1.0 / n_eff)
            + GAMMA * ND.inv_cdf(1 - 1.0 / (n_eff * math.e)))


def trial_days() -> dict:
    """run_id -> calendar days spanned by the artifact's first kline input."""
    out = {}
    for fn in os.listdir(vrun.RUNS):
        if not fn.endswith(".json") or len(fn) != 21:
            continue
        try:
            a = vrun.load_artifact(fn[:-5])
        except (ValueError, OSError):
            continue
        for inp in (a.get("inputs") or []):
            p = vrun._input_field(inp, "path", 0)
            if p and str(p).lower().endswith(".csv"):
                lo = pd.Timestamp(vrun._input_field(inp, "start", 3))
                hi = pd.Timestamp(vrun._input_field(inp, "end", 4))
                if pd.notna(lo) and pd.notna(hi) and hi > lo:
                    out[fn[:-5]] = float((hi.normalize() - lo.normalize()).days + 1)
                break
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="machine-readable result on stdout")
    args = ap.parse_args(argv)

    led_path = next(os.path.join(vrun.ROOT, "results", n)
                    for n in ("_trial_ledger_sr.jsonl", "_trial_ledger.jsonl")
                    if os.path.exists(os.path.join(vrun.ROOT, "results", n)))
    led = G.TrialLedger(led_path)
    chain_ok, _bad = led.verify()
    rows = led._read()
    n_trials = led.total_trials()
    sr = np.array([r["sr_daily"] for r in rows
                   if isinstance(r.get("sr_daily"), (int, float)) and math.isfinite(r["sr_daily"])])
    days = trial_days()
    t_of = np.array([days[r["run_id"]] for r in rows
                     if isinstance(r.get("sr_daily"), (int, float)) and r["run_id"] in days
                     and days[r["run_id"]] >= 3])
    extreme = np.abs(sr) >= 0.5
    ss_total = float(((sr - sr.mean()) ** 2).sum())
    q25, q75 = np.percentile(sr, [25, 75])
    med = float(np.median(sr))

    def bar(variance: float) -> float:
        """SR0 = sqrt(V) * E[max]: `variance` is V[SR_trials], NOT its square root."""
        return float(math.sqrt(variance) * e_max_sigma(n_trials)) if variance > 0 else float("nan")

    sd_stored = float(sr.var(ddof=1))                     # == TrialLedger.sr_variance()
    variances = {
        "cross_section_stored": sd_stored,
        "winsorized_abs_le_0.5": float(sr[~extreme].var(ddof=1)),
        "iqr_over_1.349": float(((q75 - q25) / 1.349) ** 2),
        "mad_1.4826": float((1.4826 * np.median(np.abs(sr - med))) ** 2),
        "sampling_mean_1_over_T_minus_1": float(np.mean(1.0 / (t_of - 1.0))) if len(t_of) else float("nan"),
    }
    out = {
        "ledger": os.path.basename(led_path),
        "chain_ok": bool(chain_ok),
        "n_trials_counted": int(n_trials),
        "n_trials_with_sr_daily": int(len(sr)),
        "n_trials_with_T": int(len(t_of)),
        "sr_daily": {"min": float(sr.min()), "p05": float(np.percentile(sr, 5)),
                     "median": med, "p95": float(np.percentile(sr, 95)),
                     "max": float(sr.max()), "mean": float(sr.mean()),
                     "sd": float(sr.std(ddof=1)), "n_abs_ge_0.5": int(extreme.sum()),
                     "share_of_sum_of_squares_from_abs_ge_0.5":
                         float(((sr[extreme] - sr.mean()) ** 2).sum() / ss_total)},
        "T_days_of_trials": {"min": float(t_of.min()), "median": float(np.median(t_of)),
                             "max": float(t_of.max())} if len(t_of) else None,
        "e_max_sigma": float(e_max_sigma(n_trials)),
        "sd_of_sr_trials": {k: (float(math.sqrt(v)) if v > 0 else float("nan")) for k, v in variances.items()},
        "bar_daily": {k: bar(v) for k, v in variances.items()},
        "bar_in_t_units": {k: {str(t): (bar(v) * math.sqrt(t) if bar(v) == bar(v) else None)
                               for t in T_GRID} for k, v in variances.items()},
        "best_realized_sr_daily": float(sr.max()),
        "bar_over_best_realized": {k: (bar(v) / float(sr.max())) for k, v in variances.items()},
    }
    if args.json:
        print(json.dumps(out, indent=2))
        return 0
    d = out["sr_daily"]
    print(f"ledger {out['ledger']}  chain ok: {out['chain_ok']}")
    print(f"trials counted: {out['n_trials_counted']}   with sr_daily: {out['n_trials_with_sr_daily']}"
          f"   with a readable T: {out['n_trials_with_T']}")
    print(f"sr_daily  min {d['min']:.4f}  p05 {d['p05']:.4f}  median {d['median']:.4f}"
          f"  p95 {d['p95']:.4f}  max {d['max']:.4f}  mean {d['mean']:.4f}  sd {d['sd']:.4f}")
    print(f"trials with |sr_daily| >= 0.5: {d['n_abs_ge_0.5']}; they carry "
          f"{d['share_of_sum_of_squares_from_abs_ge_0.5']:.1%} of the sum of squares")
    if out["T_days_of_trials"]:
        t = out["T_days_of_trials"]
        print(f"T (days) of trials: min {t['min']:.0f}  median {t['median']:.0f}  max {t['max']:.0f}")
    print(f"E[max] of {out['n_trials_counted']} standard normals: {out['e_max_sigma']:.3f} sigma")
    print(f"\n{'estimator of V[SR_trials]':<36}{'sd':>8}{'bar/day':>9}{'x best realized':>17}"
          + "".join(f"{'t@' + str(t):>9}" for t in T_GRID))
    for k in variances:
        b = out["bar_daily"][k]
        tu = out["bar_in_t_units"][k]
        print(f"{k:<36}{out['sd_of_sr_trials'][k]:>8.4f}{b:>9.4f}{out['bar_over_best_realized'][k]:>16.1f}x"
              + "".join(f"{(tu[str(t)] if tu[str(t)] is not None else float('nan')):>9.2f}"
                        for t in T_GRID))
    print("\nt@T = the t-statistic a candidate with T daily observations needs just to REACH the bar\n"
          "(G7 then asks for 1.645 more on top for its one-sided 95 %).")
    print(f"best sr_daily any trial ever produced: {out['best_realized_sr_daily']:.4f}")
    print("The cross-sectional estimator presumes exchangeable noise around zero; a bar that sits\n"
          "several times above the best realized trial is not measuring selection among noise.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
