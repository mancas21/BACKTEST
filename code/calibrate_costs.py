#!/usr/bin/env python3
"""calibrate_costs.py -- provisional cost model from the recorder's live tape.

D7 of the 2026-11-29 audit: `slip_stop_mult=3.0` in `_gates_v2.POLICY` is a
PLACEHOLDER and the 11 bps RT gate is a single 2026-10-25 snapshot applied to
every year. This script derives a per-symbol quoted-spread distribution from
`recorder/data/*/bookTicker*.parquet` (public WS tape, no keys).

SCOPE, stated plainly: bookTicker gives best bid/ask only, so it measures the
SPREAD, not market impact or stop-slippage. The outputs are therefore
PROVISIONAL inputs for a pre-registered cost campaign; they do not change
POLICY, any policy_hash, or any verdict. Stress windows (May 2021, 2022,
October 2025) must come from historical klines/funding, not from this tape.

Usage: python code/calibrate_costs.py --days 3
"""
from __future__ import annotations

import argparse
import glob
import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
REC = ROOT / "recorder" / "data"
OUT = ROOT / "results"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--days", type=int, default=7)
    ap.add_argument("--max-files", type=int, default=300)
    args = ap.parse_args()

    days = sorted(p for p in REC.glob("????-??-??") if p.is_dir())[-args.days:]
    files = []
    for d in days:
        files.extend(sorted(glob.glob(str(d / "bookTicker*.parquet"))))
    files = files[:args.max_files]
    if not files:
        print("no bookTicker parquet found")
        return 2

    by_sym: dict[str, list[float]] = {}
    frames = 0
    for p in files:
        try:
            df = pd.read_parquet(p, columns=["s", "b", "a"])
        except Exception:
            continue
        df = df[(df["b"] > 0) & (df["a"] > df["b"])]
        frames += len(df)
        for sym, grp in df.groupby("s"):
            mid = (grp["a"].to_numpy(float) + grp["b"].to_numpy(float)) / 2.0
            spread = (grp["a"].to_numpy(float) - grp["b"].to_numpy(float)) / mid * 1e4
            by_sym.setdefault(str(sym), []).extend(spread.tolist())

    out = {
        "schema": "cost-model-recorder/1",
        "built_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "source": "recorder/data/*/bookTicker*.parquet (public Binance WS tape)",
        "files_read": len(files), "rows_read": frames,
        "windows": [d.name for d in days],
        "fee_bps_per_side": 5.0,
        "status": "PROVISIONAL — spread only; no impact, no stress-window calibration",
        "note": ("Does not replace the 11 bps RT gate or POLICY. bookTicker has no "
                 "depth: market impact and stop-slippage are NOT measured here. "
                 "slip_stop_mult remains a placeholder until a pre-registered "
                 "campaign measures stops on the 2021/2022/2025 stress windows."),
        "symbols": {},
    }
    for sym, vals in sorted(by_sym.items()):
        v = np.asarray(vals, float)
        if len(v) < 100:
            continue
        med, p95, p99 = np.percentile(v, [50, 95, 99])
        out["symbols"][sym] = {
            "n_quotes": int(len(v)),
            "spread_bps_median": round(float(med), 3),
            "spread_bps_p95": round(float(p95), 3),
            "spread_bps_p99": round(float(p99), 3),
            "provisional_half_spread_slip_bps": round(float(p95 / 2.0), 3),
            "provisional_rt_bps": round(10.0 + float(p95), 3),
        }
    if not out["symbols"]:
        print("no usable quote rows")
        return 2

    name = OUT / f"cost_model_recorder_{datetime.now(timezone.utc).strftime('%Y-%m-%d')}.json"
    name.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"wrote {name.relative_to(ROOT)} — {len(out['symbols'])} symbols, "
          f"{frames:,} quote rows, windows {out['windows'][0]}..{out['windows'][-1]}")
    for sym, s in sorted(out["symbols"].items()):
        print(f"  {sym:<12} spread median {s['spread_bps_median']:>7.3f} bps  "
              f"p95 {s['spread_bps_p95']:>7.3f}  provisional RT {s['provisional_rt_bps']:>7.3f}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
