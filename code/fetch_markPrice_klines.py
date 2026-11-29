#!/usr/bin/env python3
"""fetch_markPrice_klines.py -- mark-price klines for the G9 liquidation check.

The current G9 liquidation-distance test uses MAE from the LAST price, but
Binance liquidates on the MARK price (declared limitation F17 in
AUDIT_REPO_2026-11-19.md). This fetcher makes the input available; it does NOT
by itself change any verdict. Engines must emit a `mark_mae` column in
`trades_v2` before G9 can use it.

Public REST only, no keys. Append-only, idempotent merge by open_ts. Writes
  data/binance_markprice_1h/<SYMBOL>_1h.csv   (open_ts,open,high,low,close)
  data/MARKPRICE_MANIFEST.json                (sha256 of every file)

Usage:
  python code/fetch_markPrice_klines.py --symbols BTCUSDT,ETHUSDT --start 2024-01
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import time
import urllib.parse
import urllib.request
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "binance_markprice_1h"
MANIFEST = ROOT / "data" / "MARKPRICE_MANIFEST.json"
FAPI = "https://fapi.binance.com"
INTERVAL_MS = 3600_000
LIMIT = 1000


def get(path: str, params: dict, tries: int = 3) -> list:
    url = FAPI + path + "?" + urllib.parse.urlencode(params)
    last = None
    for _ in range(tries):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "mark-fetch/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                return json.loads(r.read().decode())
        except Exception as e:
            last = e
            time.sleep(1.0)
    raise RuntimeError(f"{path} failed: {last}")


def parse_start(s: str) -> int:
    dt = datetime.strptime(s, "%Y-%m").replace(tzinfo=timezone.utc)
    return int(dt.timestamp() * 1000)


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--symbols", default="BTCUSDT,ETHUSDT,SOLUSDT,XRPUSDT")
    ap.add_argument("--start", default="2024-01")
    ap.add_argument("--end", default=None, help="exclusive ISO/YYYY-MM")
    args = ap.parse_args()

    OUT.mkdir(parents=True, exist_ok=True)
    end_ms = None
    if args.end:
        end_ms = parse_start(args.end) if len(args.end) <= 7 else \
            int(datetime.fromisoformat(args.end).replace(tzinfo=timezone.utc).timestamp() * 1000)
    manifest = {"schema": "markprice-manifest/1",
                "built_by": "code/fetch_markPrice_klines.py",
                "endpoint": "/fapi/v1/markPriceKlines",
                "built_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
                "note": ("G9 still uses last-price MAE until an engine emits mark_mae "
                         "in trades_v2. This is input availability, not a verdict change."),
                "files": {}}

    for sym in [s.strip().upper() for s in args.symbols.split(",") if s.strip()]:
        target = OUT / f"{sym}_1h.csv"
        existing: dict[int, list[str]] = {}
        if target.exists():
            with target.open(encoding="utf-8") as f:
                r = csv.reader(f)
                next(r, None)
                for row in r:
                    if row:
                        existing[int(row[0])] = row
        start = max(existing.keys(), default=parse_start(args.start)) + INTERVAL_MS
        if start <= max(existing.keys(), default=0):
            start = max(existing.keys()) + INTERVAL_MS
        n_new = 0
        while True:
            params = {"symbol": sym, "interval": "1h", "limit": LIMIT, "startTime": start}
            rows = get("/fapi/v1/markPriceKlines", params)
            if not rows:
                break
            for row in rows:
                if end_ms and int(row[0]) >= end_ms:
                    break
                existing[int(row[0])] = [str(int(row[0])), *[str(x) for x in row[1:5]]]
                n_new += 1
            start = int(rows[-1][0]) + INTERVAL_MS
            if end_ms and start >= end_ms:
                break
            if len(rows) < LIMIT:
                break
            time.sleep(0.25)
        with target.open("w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["open_ts", "open", "high", "low", "close"])
            for ts in sorted(existing):
                w.writerow(existing[ts])
        h = hashlib.sha256(target.read_bytes()).hexdigest()
        manifest["files"][target.name] = {"sha256": h, "bars": len(existing),
                                          "first_ts": min(existing) if existing else None,
                                          "last_ts": max(existing) if existing else None}
        print(f"{sym}: {n_new} new bars -> {target.name} ({len(existing)} bars)")

    MANIFEST.write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(f"manifest: {MANIFEST}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
