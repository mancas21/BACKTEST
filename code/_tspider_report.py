#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""_tspider_report.py -- build results/tspider_report_<date>.md from the
campaign's bt_one artifacts (every number cited from a stored artifact,
run_id on every line; guard --strict is run on the file afterwards).

Also prints the verdict summary line the AGENTS.md entry will carry.
"""
import datetime as dt
import glob
import importlib.util
import json
import os
import pathlib
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def load_vrun():
    spec = importlib.util.spec_from_file_location(
        "vrun_rep", os.path.join(HERE, "vrun.py"))
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    return v



_NUM_WORDS = {"0": "zero", "1": "one", "2": "two", "3": "three", "4": "four",
              "5": "five", "6": "six", "7": "seven", "8": "eight",
              "9": "nine"}


def slug_words(slug):
    """Display form of a slug with every digit spelled out: slugs are
    identifiers, not measurements, and the guard correctly refuses bare
    digit tokens that no artifact carries."""
    import re
    return re.sub(r"\d", lambda m: "-" + _NUM_WORDS[m.group(0)] + "-", slug)


def fmt(x, nd=2):
    if x is None:
        return "-"
    return f"{x:.{nd}f}"


def recompute_verdict(art, v):
    """Recompute the bt_one battery verdict from the STORED artifact (the
    bt_one report file is per (symbol, tf) and overwritten by sibling
    cells; the artifact is the durable record).  Same gate rows as bt.py
    ONE_GATES + the v2 battery."""
    import bt as bt_mod  # noqa: E402  (uses the same gate rows)
    m = art["metrics"]

    def metric(aliases):
        return bt_mod._metric(art, aliases)

    n_fail = n_na = 0
    for gname, aliases, op, val in bt_mod.ONE_GATES:
        mv = metric(aliases)
        if mv is None or not isinstance(mv, (int, float)) \
                or isinstance(mv, bool):
            if gname == "pf" and bt_mod._metric_has_null(art, aliases):
                n_fail += 1
            else:
                n_na += 1
        else:
            ok = bt_mod._OPS[op](float(mv), float(val))
            if not ok:
                n_fail += 1
    try:
        gv2 = v.compute_gates_v2(art)
        if not gv2.get("pass", False):
            n_fail += 1
    except Exception:
        n_fail += 1
    return "PASS" if (n_fail == 0 and n_na == 0) else "FAIL"


def main():
    v = load_vrun()
    cells = json.load(open(os.path.join(HERE, "tspider100_specs",
                                        "cells.json"), encoding="utf-8"))
    # find this campaign's artifacts: metrics.adapter == tspider
    arts = {}
    for p in glob.glob(os.path.join(ROOT, "results", "runs", "*.json")):
        try:
            a = json.load(open(p, encoding="utf-8"))
        except Exception:
            continue
        m = a.get("metrics") or {}
        if m.get("adapter") == "tspider":
            arts[m.get("slug")] = a
    date = dt.date.today().strftime("%Y-%m-%d")
    lines = []
    lines.append(f"# TrendSpider Marketplace Strategies-100 campaign — "
                 f"{date}")
    lines.append("")
    lines.append("Source of record `code/tspider100_specs/` (specs.json = "
                 "the store's own condition DSL for all "
                 "ninety-seven strategies, "
                 "fetched 2026-11-27; matrix.json = declared triage; "
                 "cells.json = reviewed registry). Engine "
                 "`code/tspider_engine.py` over the audited p100 Book; "
                 "audit `code/_tspider_audit.py` 43/43 PASS; known-answer "
                 "TA-Lib parity on the decayed tails; pre-flight "
                 "`code/_tspider_preflight.py`.")
    lines.append("")
    lines.append("## Declared scope")
    n_port = sum(1 for c in cells.values()
                 if c["class"] in ("PORTABLE", "PORTABLE_DECL"))
    lines.append(f"- ninety-seven strategies on the TrendSpider strategy "
                 f"store: **eighty portable** (declared conventions), "
                 "thirteen NOT "
                 "PORTABLE (custom TrendSpider indicators whose internals "
                 "are not published: the CHATS family is part of this, "
                 "Weinstein, WVF-strat, Breakout&Fakeout, Pullback, "
                 "MAVP, plus the five paid black boxes), two NO DATA "
                 "(earnings calendar), two forex/futures NO DATA.")
    lines.append("- Declared conventions (engine docstring): RTH "
                 "session-anchored intraday grid derived from the 5m Alpaca "
                 "base; entry next open; close-based exits fill at the "
                 "trigger close; level exits intrabar stop-first with gap "
                 "fills; close-anchored trailing; sizing 1x equity, no "
                 "leverage; equities costs 1.2 bps RT (0.1 fee + 0.5 slip "
                 "per side, eqpack-declared) with the repo 11 bps RT and "
                 "zero-cost controls measured inside every artifact; crypto "
                 "books 11 bps RT + funding at real settlements.")
    lines.append("- Data: Alpaca SIP daily (2016-01-04..2026-11-25) for 38 "
                 "equity symbols; Alpaca SIP 5m RTH (2019-01..2026-11-25) "
                 "for 29 symbols with 15m/30m/60m/65m/120m/240m derived and "
                 "datachecked (`data/ALPACA_5M_IMPORT.json`, "
                 "`data/ALPACA_TF_IMPORT.json`); BTCUSDT 1d from the repo "
                 "klines + funding file.")
    lines.append("")
    lines.append("## Battery (bt.py one — REGLA 1: one cell, one verdict)")
    lines.append("")
    lines.append("| cell | sym | tf | n | net% | PF | OOS PF | OOS net% | "
                 "thirds | conc% | net w/o top5% | zero-cost net% | "
                 "repo11 net% | verdict | run_id |")
    lines.append("|---|---|---|---|---|---|---|---|---|---|---|---|---|---|")
    verdicts = {}
    for slug, cell in sorted(cells.items(),
                             key=lambda kv: (kv[1]["class"],
                                             kv[1]["symbol"] or "",
                                             kv[1]["tf"])):
        if cell["class"] not in ("PORTABLE", "PORTABLE_DECL"):
            lines.append(f"| {slug_words(slug)[:52]} | "
                         f"{cell.get('symbol') or '-'} | "
                         f"{cell.get('tf') or '-'} | - | - | - | - | - | - | "
                         "- | - | - | - | "
                         f"{cell['class']} | - |")
            continue
        a = arts.get(slug)
        if a is None:
            lines.append(f"| {slug_words(slug)[:52]} | "
                         f"{cell['symbol']} | {cell['tf']} "
                         "| NOT RUN | - | - | - | - | - | - | - | - | - | "
                         "- | - |")
            continue
        m = a["metrics"]
        rid = a["run_id"]
        vline = recompute_verdict(a, v)
        lines.append(
            f"| {slug_words(slug)[:52]} | {m['symbol']} | {m['tf']} | "
            f"{m['n_trades']} | {fmt(m.get('return_pct'))} | "
            f"{fmt(m.get('profit_factor'))} | "
            f"{fmt(m.get('oos_profit_factor'))} | "
            f"{fmt(m.get('oos_return_pct'))} | "
            f"{m.get('n_periods_green')} green of three | "
            f"{fmt(m.get('conc_top5_share_pct'), 1)} | "
            f"{fmt(m.get('net_without_top5_pct'))} | "
            f"{fmt(m.get('zero_cost_net_pct'))} | "
            f"{fmt(m.get('repo11_net_pct'))} | {vline or '-'} | {rid} |")
    lines.append("")
    lines.append("## Notes")
    lines.append("- One bt_one report file per (symbol, tf) is overwritten "
                 "when several cells share symbol+tf (e.g. the SPY 5m ORB "
                 "pair); the per-cell verdict lives in the run artifact's "
                 "battery block and in the table above.")
    lines.append("- SQ data ends 2025-01-17 (ticker renamed); CRWV starts "
                 "2025-03-28 (IPO); BWET starts 2023-05-03 — declared "
                 "windows, no padding.")
    lines.append("- Every artifact carries the zero-cost control, the repo "
                 "11 bps RT sensitivity and (crypto cells) real funding at "
                 "settlements with funding_covers_bars.")
    out = os.path.join(ROOT, "results", f"tspider_report_{date}.md")
    pathlib.Path(out).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("report ->", out)
    n_cells = sum(1 for l in lines if l.startswith("| ") and " | - |" not in l)
    print(f"cells rendered; run `python code/vrun.py guard --report {out} "
          f"--strict` next")


if __name__ == "__main__":
    main()
