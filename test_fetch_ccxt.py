"""Offline tests for fetch_ccxt.py: a fake exchange, no network."""
import csv
import json
import tempfile
from pathlib import Path

import fetch_ccxt as F

H = 3_600_000
T0 = 1_727_740_800_000  # 2024-10-01 UTC
NOW = T0 + 200 * H       # bars with open_ts + H <= NOW are closed


class FakeEx:
    """Serves 1h bars from T0 with the same paging rule as the exchange (limit, since)."""

    def __init__(self, n_bars=500, page=None):
        self.bars = [[T0 + i * H, 100.0 + i, 101.0 + i, 99.0 + i, 100.5 + i, 10.0 + i] for i in range(n_bars)]
        self.page = page or F.PAGE
        self.calls = 0
        self.funding = [{"timestamp": T0 + k * 8 * H, "fundingRate": 0.0001 * (k % 3)} for k in range(20)]

    def fetch_ohlcv(self, sym, tf, since=None, limit=None):
        self.calls += 1
        assert sym == "BTC/USDT:USDT" and tf == "1h"
        rows = [r for r in self.bars if r[0] >= since][: min(limit, self.page)]
        return rows

    def fetch_funding_rate_history(self, sym, since=None, limit=None):
        self.calls += 1
        return [x for x in self.funding if x["timestamp"] >= since][: min(limit, self.page)]


def check(name, cond, detail=""):
    if not cond:
        raise AssertionError(f"FAIL {name} {detail}")
    print(f"  ok  {name}")


def test_symbol_mapping():
    check("BTCUSDT -> BTC/USDT:USDT", F.ccxt_symbol("BTCUSDT") == "BTC/USDT:USDT")
    try:
        F.ccxt_symbol("BTCUSD")
        check("non-USDT symbol rejected", False)
    except ValueError:
        check("non-USDT symbol rejected", True)


def test_forming_bar_dropped_and_paging():
    ex = FakeEx(n_bars=500, page=100)   # exchange caps pages at 100
    rows = F.fetch_ohlcv(ex, "BTCUSDT", "1h", T0, now_ms=NOW)
    check("all closed bars fetched across pages", len(rows) == 200, f"got {len(rows)}")
    check("no bar at or after NOW is kept", all(r[0] + H <= NOW for r in rows))
    check("rows strictly ascending, no duplicates",
          all(rows[i][0] < rows[i + 1][0] for i in range(len(rows) - 1)))
    check("volume passed through as base volume", rows[0][5] == 10.0)


def test_append_only_and_resume():
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        ex = FakeEx(n_bars=500)
        rows = F.fetch_ohlcv(ex, "BTCUSDT", "1h", T0, now_ms=T0 + 100 * H)
        path, n = F.append_ohlcv("BTCUSDT", "1h", rows[:60], out)
        check("first write appends all rows", n == 60)
        path, n2 = F.append_ohlcv("BTCUSDT", "1h", rows, out)
        check("rerun adds only newer rows", n2 == len(rows) - 60, f"added {n2}")
        with path.open(newline="") as f:
            got = list(csv.DictReader(f))
        check("file has header and no duplicate timestamps",
              len({int(r['open_ts']) for r in got}) == len(got) == len(rows))
        before = path.read_text()
        _, n3 = F.append_ohlcv("BTCUSDT", "1h", rows[:10], out)   # stale rows must not touch the file
        check("older rows never rewrite or extend the file", n3 == 0 and path.read_text() == before)
        check("path is in the ccxt folder, perp-looking for is_perp",
              path.parent.name == "binance_klines_1h_ccxt" and "binance" in str(path).lower())


def test_funding_merge_is_append_only():
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        ex = FakeEx()
        recs = F.fetch_funding(ex, "BTCUSDT", T0, now_ms=NOW)
        check("funding fetched in REST format", recs and set(recs[0]) == {"t", "r", "T"})
        _, a = F.merge_funding("BTCUSDT", recs[:5], out)
        _, b = F.merge_funding("BTCUSDT", recs, out)
        check("merge adds only missing settlements", a == 5 and b == len(recs) - 5, f"{a} {b}")
        p = out / "binance_funding" / "BTCUSDT_funding.json"
        data = json.loads(p.read_text())
        check("merged file sorted and unique", [r["t"] for r in data] == sorted({r["t"] for r in data}))
        _, c = F.merge_funding("BTCUSDT", recs[:3], out)
        check("merging old records is a no-op", c == 0)


def test_loader_reads_the_output():
    import backtest as bt
    with tempfile.TemporaryDirectory() as d:
        out = Path(d)
        ex = FakeEx(n_bars=500)
        rows = F.fetch_ohlcv(ex, "BTCUSDT", "1h", T0, now_ms=T0 + 80 * H)
        path, _ = F.append_ohlcv("BTCUSDT", "1h", rows, out)
        b = bt.load_bars("BTCUSDT", "1h", path)
        check("backtest loads the ccxt file with the same validation",
              len(b.ts) == len(rows) and b.gaps == 0)


if __name__ == "__main__":
    for fn in (test_symbol_mapping, test_forming_bar_dropped_and_paging,
               test_append_only_and_resume, test_funding_merge_is_append_only, test_loader_reads_the_output):
        print(fn.__name__)
        fn()
    print("ccxt fetcher: all pass")
