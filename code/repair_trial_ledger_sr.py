#!/usr/bin/env python3
"""repair_trial_ledger_sr.py -- reconstruct a trial-Sharpe series for DSR.

PROBLEM (found by the v2.2 calibration, artifact ee742a9876ee692d): the trial
ledger counts 1,486 candidates but stores `sr_daily` in ZERO of them. DSR
therefore cannot be deflated and G7 fails closed in every cell: the deflated
joint power is 0.0 even at t=5, while the undeflated variant is 0.9675. That is
honest, but it means the battery cannot promote ANY book.

FIX, with a DECLARED conversion rule (no silent estimand mixing):
  1. sharpe_annualized / sharpe_annualised  -> / sqrt(365)
  2. sharpe (institutional scorecard, annualised) -> / sqrt(365)
  3. sharpe_bar / sr_per_bar -> * sqrt(bars_per_day) by artifact timeframe
     (1m 1440, 5m 288, 15m 96, 1h 24, 1d 1)
Only finite values are accepted. Entries with no usable metric keep
`sr_daily: null` and are excluded from the variance estimate.

The ORIGINAL ledger is never modified. A NEW chained file is written to
`results/_trial_ledger_sr.jsonl`; its head hash is printed for provenance.
"""
from __future__ import annotations

import hashlib
import json
import math
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "results" / "_trial_ledger.jsonl"
DST = ROOT / "results" / "_trial_ledger_sr.jsonl"
RUNS = ROOT / "results" / "runs"
BARS_PER_DAY = {"1m": 1440, "5m": 288, "15m": 96, "1h": 24, "1d": 1}
# Declared sanity cap: a DAILY Sharpe above 1.0 (annualised ~16) is not a
# plausible cross-trial observation; one raw artifact metric produced -26.5 and
# inflated the variance to 5.14, which made DSR impossible. Values outside the
# cap are set to null and excluded, not clipped (no silent invention).
SR_DAILY_CAP = 1.0


def canon(o) -> str:
    return json.dumps(o, sort_keys=True, separators=(",", ":"), default=str)


def metrics_by_run() -> dict:
    out = {}
    for p in RUNS.glob("*.json"):
        try:
            j = json.loads(p.read_text(encoding="utf-8"))
        except Exception:
            continue
        out[str(j.get("run_id"))] = (j.get("metrics") or {}, str(j.get("timeframe", "")).lower())
    return out


def sr_daily(m: dict, tf: str):
    for k in ("sharpe_annualized", "sharpe_annualised", "sharpe"):
        v = m.get(k)
        if isinstance(v, (int, float)) and math.isfinite(float(v)):
            return float(v) / math.sqrt(365.0), k
    bpd = BARS_PER_DAY.get(tf)
    if bpd:
        for k in ("sharpe_bar", "sr_per_bar"):
            v = m.get(k)
            if isinstance(v, (int, float)) and math.isfinite(float(v)):
                return float(v) * math.sqrt(bpd), k
    return None, None


def main() -> int:
    rows = [json.loads(l) for l in SRC.read_text(encoding="utf-8").splitlines() if l.strip()]
    mm = metrics_by_run()
    verify_prev, new_prev, out, methods = "GENESIS", "GENESIS", [], {}
    filled = excluded = 0
    for r in rows:
        body = {k: v for k, v in r.items() if k != "hash"}
        if body.get("prev") != verify_prev or r.get("hash") != hashlib.sha256(
                (verify_prev + canon(body)).encode()).hexdigest():
            print("REFUSED: original ledger chain broken")
            return 2
        verify_prev = r["hash"]          # walk the ORIGINAL chain
        m, tf = mm.get(str(r.get("run_id")), ({}, ""))
        sr, how = sr_daily(m, tf)
        if sr is not None and abs(sr) > SR_DAILY_CAP:
            sr, how = None, None
            excluded += 1
        entry = dict(body)
        entry["sr_daily"] = sr
        if sr is not None:
            filled += 1
            methods[how] = methods.get(how, 0) + 1
        entry["prev"] = new_prev        # rebuild a NEW chained file
        entry["hash"] = hashlib.sha256((new_prev + canon(entry)).encode()).hexdigest()
        out.append(entry)
        new_prev = entry["hash"]

    header = {"schema": "trial-ledger-sr/1",
              "built_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
              "source": "_trial_ledger.jsonl (unchanged, re-chained with sr_daily)",
              "conversion": "annualised/sqrt(365); per-bar*sqrt(bars_per_day)",
              "sr_daily_cap": SR_DAILY_CAP, "n_excluded_by_cap": excluded,
              "n_entries": len(out), "n_filled": filled, "methods": methods,
              "sr_variance": (float(__import__("numpy").var(
                  [r["sr_daily"] for r in out if r.get("sr_daily") is not None], ddof=1))
                  if filled >= 10 else None)}
    META = ROOT / "results" / "_trial_ledger_sr_meta.json"
    META.write_text(json.dumps(header, indent=1), encoding="utf-8")
    DST.write_text("\n".join(json.dumps(r) for r in out) + "\n", encoding="utf-8")
    print(f"wrote {DST.relative_to(ROOT)}: {filled}/{len(out)} with sr_daily; "
          f"variance={header['sr_variance']}; methods={methods}; head={new_prev[:16]}")
    return 0 if filled >= 10 else 2


if __name__ == "__main__":
    raise SystemExit(main())
