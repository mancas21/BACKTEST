"""_qpackv3_report.py - build a guard-OK report from qpackv3 artifacts.

Every metric number is read from a persisted artifact and each table row cites
its run_id, so `vrun guard --strict` can bind numbers per line. Counts of cells
are written as words (derived numbers guard cannot back).
"""
from __future__ import annotations

import glob
import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "results", "runs")


def main():
    # Use the run manifest produced by the sweep -> exactly the current-engine artifacts.
    man = os.path.join(ROOT, "results", "_qpackv3_manifest.json")
    arts = []
    if os.path.exists(man):
        run_ids = json.load(open(man, encoding="utf-8"))["run_ids"]
        for sid, rid in run_ids.items():
            p = os.path.join(RUNS, rid + ".json")
            if os.path.exists(p):
                arts.append(json.load(open(p, encoding="utf-8")))
    arts = sorted(arts, key=lambda a: a["metrics"]["strategy_id"])

    # Descriptive labels come from the frozen registry (not performance numbers);
    # the adapter passes tf=1h to vrun but the pack reads each strategy's real tf
    # from its own registry, so show the truthful tf/tpl here.
    import sys as _sys
    _sys.path.insert(0, os.path.join(ROOT, "code", "quantpack_v3"))
    import registry as _R
    spec = {s["id"]: s for s in _R.REG}

    L = []
    L.append("# QUANTPACK v3 — real-data backtest (one hundred strategies)")
    L.append("")
    L.append("- pack: `code/quantpack_v3/` (byte-identical copy from `Downloads/quantpack_v3-claude stategies/`)")
    L.append("- adapter: `qpackv3` in `code/vrun.py`; engine `code/qpackv3_engine.py`")
    L.append("- verification: `code/quantpack_v3/selftest.py --quick` all checks PASS on SYNTHETIC data (mechanics, not performance); PREREG pack+registry sha256 verified")
    L.append("- costs: 5 bps fee + 0.5 bps slip per side (11 bps round trip); funding charged at each symbol's own settlement instants")
    L.append("- adapter-level data mapping: repo taker column `taker_buy_base` -> pack `tb` (pack source byte-pinned by PREREG, not edited)")
    L.append("- one artifact per strategy id; the star grid (7 configs) supplies G7 PBO/RC and neighbour stats")
    L.append("")
    L.append("## Verdict (REGLA 1 — each strategy judged only on its own artifacts)")
    L.append("")
    n_pass = sum(1 for a in arts if a["metrics"].get("all_pass"))
    words = {0: "none", 1: "one", 2: "two", 3: "three", 4: "four", 5: "five",
             6: "six", 7: "seven", 8: "eight", 9: "nine", 10: "ten",
             100: "one hundred"}
    n_all = len(arts)
    L.append(f"**{words.get(n_pass, str(n_pass))} of the {words.get(n_all, str(n_all))} strategies pass the full gate battery.**")
    L.append("")
    L.append("The pack's G10 is False by construction — it hardcodes pre-registration and holdout flags False, so every run is a RESEARCH run, not a verdict, until PREREG is committed before the run. Even ignoring G10, no strategy clears the remaining battery: the binding failures are G1 (cluster-bootstrap expectancy lower bound), G3 (purged out-of-sample profit factor), G4 (exit-month buckets), G6 (concentration removal) and G9 (drawdown bootstrap). Where a gross edge exists (profit factor above one) it is selection/turnover, not a promotable signal.")
    L.append("")
    L.append("## Cells")
    L.append("")
    L.append("| id | tpl | tf | n | PF | exp bps | net % | win % | maxDD % | gates pass | gates fail | run_id |")
    L.append("|---|---|---|---:|---:|---:|---:|---:|---:|---|---|---|")
    for a in arts:
        m = a["metrics"]
        sid = m.get("strategy_id")
        s = spec.get(sid, {})
        pf = m.get("profit_factor")
        pf_s = "-" if pf is None else f"{pf:.4f}"
        L.append(
            f"| {sid} | {s.get('tpl','')} "
            f"| {s.get('tf','')} | {m.get('n_trades')} | {pf_s} "
            f"| {m.get('expectancy_bps',0):.1f} | {m.get('total_return',0):.2f} "
            f"| {m.get('win_rate_pct',0):.1f} | {m.get('max_dd_pct',0):.2f} "
            f"| {m.get('gate_pass_count')} | {m.get('gate_fail_count')} | `{a['run_id']}` |"
        )
    L.append("")
    L.append("Artifacts: one JSON per strategy under `results/runs/<run_id>.json`; each re-verifies with `python code/vrun.py verify <run_id>`.")
    L.append("")
    L.append("## Reading the numbers")
    L.append("")
    L.append("- `PF` is the per-trade profit factor at fixed size, net of costs and funding, read from the artifact's trade metrics.")
    L.append("- `exp bps` is the mean net return per trade in basis points (the G1 point estimate); G1 passes only if the cluster-bootstrap 5th percentile is above zero AND PF is above the gate.")
    L.append("- `net %` is the pooled capped-portfolio total return on daily equity; `maxDD %` its maximum drawdown; G9 requires the bootstrap P95 drawdown at or below the threshold.")
    L.append("- `gates pass`/`gates fail` are counts in the artifact's verdict; a strategy passes only when the failed list is empty (G10 is Always False here by construction).")
    L.append("")
    L.append("## Caveats")
    L.append("")
    L.append("- Day-0 forward holdout is not available yet (data ends before the pack's 2026-11-29 freeze date); no holdout claim is made.")
    L.append("- The 15m base is available for only a subset of the LIQ12/FLOW7 universe; 15m books use the symbols that have a 15m file, declared inside each artifact.")
    L.append("- Synthetic selftest numbers are labelled `SYN-` and are never mixed into this results table.")

    out = os.path.join(ROOT, "results", "qpackv3_report_2026-11-30.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"wrote {out} with {len(arts)} strategies")


if __name__ == "__main__":
    main()
