#!/usr/bin/env python3
"""WebSocket variant of the Indie derived-flow feed.

Cloudflare quick tunnel buffers SSE on this origin, so records are published
over wss:// instead. Wire format (Indie Feed protocol, WebSocket):
  {"type": "record", "time": <unix seconds>, "data": {...}}
  {"type": "heartbeat"}
  {"type": "replay_done", "replay": {...}}
The platform may send one replay request as its first frame.

Producer (GCP, us-central1): Binance Futures REST and its markPrice streams
are geo-blocked there (HTTP 451 / no data), so the feed consumes the combined
fstream stream (<symbol>@trade, @bookTicker, @depth20@100ms) which does work
from that egress, and takes funding from OKX public REST as a labelled proxy
(funding_rate below is OKX's current-period rate, not Binance's).
Record schema is unchanged.
"""
from __future__ import annotations

import asyncio
import json
import os
import time
import urllib.parse
import urllib.request
from collections import deque

SYMBOL = "XRPUSDT"
POLL_SECONDS = 5.0
FUNDING_REFRESH_S = 60.0
STREAM_BASE = "wss://fstream.binance.com"
OKX_FUNDING = "https://www.okx.com/api/v5/public/funding-rate"
# Only these symbols are ever served. The tunnel is public, so a client must
# not be able to add symbols: each one costs upstream streams.
ALLOWED_SYMBOLS = frozenset(
    s.strip().upper() for s in os.environ.get("FEED_SYMBOLS", SYMBOL).split(",") if s.strip())
SYMBOLS = sorted(ALLOWED_SYMBOLS)
TAPE_WINDOW_MS = 10_000
BUFFER: dict[str, deque] = {}
LATEST: dict[str, dict] = {}
STATE: dict[str, dict] = {
    s: {
        "trades": deque(maxlen=40000),  # (ts_ms, qty, is_buyer_maker)
        "book": None,                    # (bid_px, bid_qty, ask_px, ask_qty)
        "bids": [], "asks": [],          # depth20 levels [px, qty]
        "funding_rate": None,
    }
    for s in SYMBOLS
}


def resolve_symbol(requested: str | None) -> str:
    """Only whitelisted symbols are served; anything else gets the default."""
    s = (requested or SYMBOL).upper()
    return s if s in ALLOWED_SYMBOLS else SYMBOL


def build_record(symbol: str, now_ms: int) -> dict | None:
    st = STATE[symbol]
    book = st["book"]
    if book is None:
        return None
    bid_px0, bid_qty, ask_px0, ask_qty = book
    recent = [(q, m) for (ts, q, m) in st["trades"] if now_ms - ts <= TAPE_WINDOW_MS]
    buy = sum(q for q, m in recent if not m)
    sell = sum(q for q, m in recent if m)
    bids, asks = st["bids"], st["asks"]
    total = bid_qty + ask_qty
    data = {
        "tape_delta_10s": round(buy - sell, 6),
        "tape_rate": round(len(recent) / 10.0, 4),
        "book_imbalance_pct": round(100.0 * (bid_qty - ask_qty) / total, 4) if total else 0.0,
        "bid_wall_px": float(bids[0][0]) if bids else float(bid_px0),
        "bid_wall_vol": round(sum(float(x[1]) for x in bids[:5]), 6),
        "ask_wall_px": float(asks[0][0]) if asks else float(ask_px0),
        "ask_wall_vol": round(sum(float(x[1]) for x in asks[:5]), 6),
    }
    # No OKX figure yet means no funding figure: omit the key, never zero it.
    if st["funding_rate"] is not None:
        data["funding_rate"] = float(st["funding_rate"])
    return {"type": "record", "time": int(time.time()), "data": data}


def on_trade(d: dict) -> None:
    st = STATE.get(d.get("s"))
    if st is None:
        return
    try:
        st["trades"].append((int(d["T"]), float(d["q"]), bool(d["m"])))
    except Exception:
        return


def on_book_ticker(d: dict) -> None:
    st = STATE.get(d.get("s"))
    if st is None:
        return
    try:
        st["book"] = (float(d["b"]), float(d["B"]), float(d["a"]), float(d["A"]))
    except Exception:
        return


def on_depth_update(d: dict) -> None:
    st = STATE.get(d.get("s"))
    if st is None:
        return
    try:
        st["bids"] = [[float(p), float(q)] for p, q in d["b"]]
        st["asks"] = [[float(p), float(q)] for p, q in d["a"]]
    except Exception:
        return


HANDLERS = {"trade": on_trade, "bookTicker": on_book_ticker, "depthUpdate": on_depth_update}


async def collect_symbol_streams() -> None:
    import websockets
    names = []
    for s in SYMBOLS:
        low = s.lower()
        names += [f"{low}@trade", f"{low}@bookTicker", f"{low}@depth20@100ms"]
    url = f"{STREAM_BASE}/stream?streams=" + "/".join(names)
    delay = 1.0
    while True:
        try:
            async with websockets.connect(url, ping_interval=20, ping_timeout=20,
                                           max_size=32 * 1024 * 1024) as ws:
                delay = 1.0
                async for raw in ws:
                    try:
                        msg = json.loads(raw)
                        data = msg.get("data", msg)
                        fn = HANDLERS.get(data.get("e", ""))
                        if fn is not None:
                            fn(data)
                    except Exception:
                        continue
        except asyncio.CancelledError:
            raise
        except Exception:
            await asyncio.sleep(delay)
            delay = min(delay * 2.0, 60.0)


def fetch_funding_okx(symbol: str) -> float | None:
    base = symbol[:-4] if symbol.endswith("USDT") else symbol
    inst = f"{base}-USDT-SWAP"
    url = f"{OKX_FUNDING}?instId={inst}"
    req = urllib.request.Request(url, headers={"User-Agent": "indie-flow-feed/1.0"})
    try:
        with urllib.request.urlopen(req, timeout=8) as r:
            payload = json.loads(r.read().decode())
        rows = payload.get("data") or []
        if rows and rows[0].get("fundingRate") not in (None, ""):
            return float(rows[0]["fundingRate"])
    except Exception:
        return None
    return None


async def refresh_funding() -> None:
    for symbol in SYMBOLS:
        val = await asyncio.to_thread(fetch_funding_okx, symbol)
        if val is not None:
            STATE[symbol]["funding_rate"] = val


async def ticker() -> None:
    last_funding = 0.0
    while True:
        now = time.time()
        if now - last_funding >= FUNDING_REFRESH_S:
            await refresh_funding()
            last_funding = time.time()
        now_ms = int(time.time() * 1000)
        for symbol in SYMBOLS:
            trades = STATE[symbol]["trades"]
            while trades and now_ms - trades[0][0] > 120_000:
                trades.popleft()
            rec = build_record(symbol, now_ms)
            if rec:
                LATEST[symbol] = rec
                BUFFER.setdefault(symbol, deque(maxlen=1000)).append(rec)
        await asyncio.sleep(POLL_SECONDS)


def stored(symbol: str):
    return list(BUFFER.get(symbol, []))


async def handler(ws):
    path = getattr(getattr(ws, "request", None), "path", "/feed")
    query = urllib.parse.parse_qs(urllib.parse.urlparse(path).query)
    symbol = resolve_symbol(query.get("symbol", [SYMBOL])[0])
    ask = None
    try:
        raw = await asyncio.wait_for(ws.recv(), timeout=2.0)
        msg = json.loads(raw)
        ask = msg.get("replay") if isinstance(msg, dict) else None
    except (asyncio.TimeoutError, Exception):
        ask = None
    if ask:
        items = stored(symbol)
        if "count" in ask:
            cutoff = ask.get("to_time", 2**31 - 1)
            out = [r for r in items if r["time"] < cutoff][-int(ask["count"]):]
        else:
            lo, hi = ask.get("from_time", 0), ask.get("to_time", 2**31 - 1)
            out = [r for r in items if lo <= r["time"] < hi]
        for rec in out:
            await ws.send(json.dumps(rec, separators=(",", ":")))
        await ws.send(json.dumps({"type": "replay_done", "replay": ask},
                                 separators=(",", ":")))
        if "to_time" in ask:
            await ws.close()
            return
    last = 0
    try:
        while True:
            rec = dict(LATEST.get(symbol, {}))
            if rec and rec.get("time", 0) > last:
                await ws.send(json.dumps(rec, separators=(",", ":")))
                last = rec["time"]
            else:
                await ws.send(json.dumps({"type": "heartbeat"}, separators=(",", ":")))
            await asyncio.sleep(5)
    except Exception:
        return


async def main():
    import websockets
    tasks = [
        asyncio.create_task(collect_symbol_streams()),
        asyncio.create_task(ticker()),
    ]
    async with websockets.serve(handler, "127.0.0.1", 8788, max_size=65536):
        await asyncio.Future()


if __name__ == "__main__":
    asyncio.run(main())
