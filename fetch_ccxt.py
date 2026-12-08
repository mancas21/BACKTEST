#!/usr/bin/env python
"""Fetch Binance USDT-M perpetual klines and funding through ccxt.

Append-only, like every other file under data/: existing rows are never
rewritten or removed. A run only adds rows newer than what is already on disk.

    python fetch_ccxt.py ohlcv   BTCUSDT 1h [--since 2024-10-01]
    python fetch_ccxt.py funding BTCUSDT    [--since 2024-10-01]

OHLCV goes to  data/binance_klines_<tf>_ccxt/<SYMBOL>_<tf>.csv
Funding goes to data/binance_funding/<SYMBOL>_funding.json (same format as the
REST fetcher: [{"t": ms, "r": rate, "T": ms}, ...], merged by timestamp).

The bar still forming at fetch time is dropped: only closed bars are written.
Public endpoints only, no API keys.
"""
from __future__ import annotations

import argparse
import csv
import json
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

ROOT = Path(__file__).resolve().parent
DATA = ROOT / "data"
PAGE = 1000


def tf_ms(tf: str) -> int:
    n, unit = int(tf[:-1]), tf[-1]
    return n * {"m": 60_000, "h": 3_600_000, "d": 86_400_000}[unit]


def ccxt_symbol(symbol: str) -> str:
    """BTCUSDT -> BTC/USDT:USDT (linear USDT-margined perpetual)."""
    if not symbol.endswith("USDT"):
        raise ValueError(f"{symbol}: only USDT-M perpetuals are supported")
    base = symbol[:-4]
    return f"{base}/USDT:USDT"


def make_exchange():
    import ccxt  # imported here so the tests can run without the package
    return ccxt.binanceusdm({"enableRateLimit": True})


def _ms(date: str) -> int:
    return int(datetime.strptime(date, "%Y-%m-%d").replace(tzinfo=timezone.utc).timestamp() * 1000)


# ---------------------------------------------------------------- OHLCV ---
def read_last_ts(path: Path) -> int | None:
    if not path.is_file():
        return None
    last = None
    with path.open(newline="", encoding="utf-8") as f:
        for row in csv.DictReader(f):
            last = int(row["open_ts"])
    return last


def fetch_ohlcv(ex, symbol: str, tf: str, since_ms: int | None, now_ms: int | None = None) -> list[list]:
    """All closed bars from since_ms up to now, paged. Returns [ts, o, h, l, c, v] rows."""
    now_ms = int(time.time() * 1000) if now_ms is None else now_ms
    step = tf_ms(tf)
    sym = ccxt_symbol(symbol)
    cursor = since_ms if since_ms is not None else now_ms - 365 * 86_400_000
    rows: list[list] = []
    while cursor < now_ms:
        batch = ex.fetch_ohlcv(sym, tf, since=cursor, limit=PAGE)
        if not batch:
            break
        new = [r for r in batch if r[0] >= cursor and r[0] + step <= now_ms]   # closed bars only
        rows.extend(new)
        nxt = batch[-1][0] + step
        if nxt <= cursor:           # exchange returned nothing newer: stop, do not loop
            break
        cursor = nxt   # no early stop on a short page: exchanges may cap below PAGE
    dedup = {r[0]: r for r in rows}
    return [dedup[k] for k in sorted(dedup)]


def append_ohlcv(symbol: str, tf: str, rows: list[list], out_dir: Path = DATA) -> tuple[Path, int]:
    path = out_dir / f"binance_klines_{tf}_ccxt" / f"{symbol}_{tf}.csv"
    path.parent.mkdir(parents=True, exist_ok=True)
    last = read_last_ts(path)
    fresh = [r for r in rows if last is None or r[0] > last]
    if not fresh:
        return path, 0
    new_file = not path.is_file()
    with path.open("a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        if new_file:
            w.writerow(["open_ts", "open", "high", "low", "close", "volume"])
        for r in fresh:
            w.writerow([int(r[0]), r[1], r[2], r[3], r[4], r[5]])
    return path, len(fresh)


# -------------------------------------------------------------- funding ---
def fetch_funding(ex, symbol: str, since_ms: int | None, now_ms: int | None = None) -> list[dict]:
    now_ms = int(time.time() * 1000) if now_ms is None else now_ms
    sym = ccxt_symbol(symbol)
    cursor = since_ms if since_ms is not None else now_ms - 365 * 86_400_000
    out: dict[int, dict] = {}
    while cursor < now_ms:
        batch = ex.fetch_funding_rate_history(sym, since=cursor, limit=PAGE)
        if not batch:
            break
        for x in batch:
            t = int(x["timestamp"])
            if t >= cursor and t <= now_ms:
                out[t] = {"t": t, "r": float(x["fundingRate"]), "T": t}
        nxt = int(batch[-1]["timestamp"]) + 1
        if nxt <= cursor:
            break
        cursor = nxt   # no early stop on a short page: exchanges may cap below PAGE
    return [out[k] for k in sorted(out)]


def merge_funding(symbol: str, recs: list[dict], out_dir: Path = DATA) -> tuple[Path, int]:
    path = out_dir / "binance_funding" / f"{symbol}_funding.json"
    path.parent.mkdir(parents=True, exist_ok=True)
    old = json.loads(path.read_text(encoding="utf-8")) if path.is_file() else []
    have = {int(r["t"]) for r in old}
    added = [r for r in recs if int(r["t"]) not in have]
    if not added:
        return path, 0
    merged = sorted(old + added, key=lambda r: int(r["t"]))
    path.write_text(json.dumps(merged), encoding="utf-8")
    return path, len(added)


# ------------------------------------------------------------------ CLI ---
def main(argv: list[str] | None = None) -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("ohlcv")
    a.add_argument("symbol")
    a.add_argument("tf")
    a.add_argument("--since", help="YYYY-MM-DD (UTC); default: last 365 days, or resume after the last row on disk")
    f = sub.add_parser("funding")
    f.add_argument("symbol")
    f.add_argument("--since", help="YYYY-MM-DD (UTC)")
    args = ap.parse_args(argv)

    ex = make_exchange()
    if args.cmd == "ohlcv":
        since = _ms(args.since) if args.since else None
        if since is None:
            last = read_last_ts(DATA / f"binance_klines_{args.tf}_ccxt" / f"{args.symbol}_{args.tf}.csv")
            since = last + tf_ms(args.tf) if last is not None else None
        rows = fetch_ohlcv(ex, args.symbol, args.tf, since)
        path, n = append_ohlcv(args.symbol, args.tf, rows)
        print(f"{args.symbol} {args.tf}: fetched {len(rows)} closed bars, appended {n} -> {path}")
    else:
        recs = fetch_funding(ex, args.symbol, _ms(args.since) if args.since else None)
        path, n = merge_funding(args.symbol, recs)
        print(f"{args.symbol} funding: fetched {len(recs)} settlements, added {n} -> {path}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
