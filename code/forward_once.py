#!/usr/bin/env python3
"""forward_once.py -- revive the forward loop, locally, without keys or a VPS.

WHY
---
The 2026-11-16 tombstone removed every VPS paper bot (AGENTS.md:96-128). That
deleted the *arbiter*: a backtest lab whose forward track is dead cannot call
any result evidence of a tradeable edge (README.md:102-103). This wrapper does
NOT re-deploy those bots. It runs the already-audited 1m paper engine against
Binance public REST, in one isolated book under `forward/XRPUSDT/`.

WHAT IT DOES
------------
  * fixes XRP_BOT_HOME / XRP_BOT_DATA / NEUTRAL_SYMBOL explicitly;
  * freezes Day-0 exactly once (`--init` refuses to overwrite a baseline);
  * runs one cycle (`--once`) per invocation;
  * prints the forward health fields, including the 1m coverage guard.

SAFETY: PAPER ONLY. The runner places no orders, holds no keys and reads no
account (`code/neutral_paper_1m.py:25-26`). Never point this at the retired
deploy scripts (`deploy_xrp_live_bot.sh`, `--arm-live`).

Usage:
    python code/forward_once.py            # init if needed, then one cycle
    python code/forward_once.py --status   # show the book's status only
"""
from __future__ import annotations

import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CODE = ROOT / "code"
BOOK = ROOT / "forward" / "XRPUSDT"
DATA = ROOT / "data"
RUNNER = CODE / "neutral_paper_1m.py"
SYMBOL = "XRPUSDT"

DAY0 = BOOK / "xrp_paper_bot_day0.json"
STATUS = BOOK / "xrp_paper_bot_status_1m.json"
EVENTS = BOOK / "xrp_paper_bot_events_1m.csv"


def env() -> dict:
    e = os.environ.copy()
    e["XRP_BOT_HOME"] = str(BOOK)
    e["XRP_BOT_DATA"] = str(DATA)
    e["NEUTRAL_SYMBOL"] = SYMBOL
    e["NEUTRAL_LABEL"] = "XRP neutral paper (local 1m forward, no keys)"
    return e


def run(args: list[str]) -> int:
    cmd = [sys.executable, str(RUNNER), *args]
    print("forward:", " ".join(cmd), flush=True)
    return subprocess.call(cmd, cwd=str(CODE), env=env())


def show_status() -> int:
    if not STATUS.exists():
        print("no 1m status yet — run a cycle first")
        return 1
    s = json.loads(STATUS.read_text(encoding="utf-8"))
    print(json.dumps({
        "updated_utc": s.get("updated_utc"),
        "day0_utc": s.get("day0_utc"),
        "forward_closed": s.get("forward_closed_lots"),
        "forward_pnl": s.get("forward_pnl"),
        "forward_pf": s.get("forward_pf"),
        "coverage_ok": (s.get("one_m") or {}).get("forward_coverage_ok"),
        "coverage_pct": (s.get("one_m") or {}).get("forward_coverage_pct"),
        "day0_replay_matches": (s.get("one_m") or {}).get("day0_replay_matches"),
        "kill_triggered": s.get("kill_triggered"),
        "kill_reason": s.get("kill_reason"),
        "ledger_rows": sum(1 for _ in EVENTS.open(encoding="utf-8")) - 1 if EVENTS.exists() else 0,
    }, indent=2))
    return 0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--status", action="store_true")
    a = ap.parse_args()
    if a.status:
        return show_status()

    BOOK.mkdir(parents=True, exist_ok=True)
    (BOOK / "runs").mkdir(exist_ok=True)

    if not DAY0.exists():
        print("no Day-0 baseline: freezing it once (public REST, paper only)", flush=True)
        rc = run(["--init"])
        if rc or not DAY0.exists():
            print(f"forward: Day-0 init failed (rc={rc}); no cycle was run")
            return rc or 1

    rc = run(["--once"])
    if rc:
        print(f"forward: cycle failed (rc={rc})")
        return rc
    return show_status()


if __name__ == "__main__":
    raise SystemExit(main())
