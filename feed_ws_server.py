#!/usr/bin/env python3
"""WebSocket variant of the Indie derived-flow feed.

Cloudflare quick tunnel buffers SSE on this origin, so records are published
over wss:// instead. Wire format (Indie Feed protocol, WebSocket):
  {"type": "record", "time": <unix seconds>, "data": {...}}
  {"type": "heartbeat"}
  {"type": "replay_done", "replay": {...}}
The platform may send one replay request as its first frame.
"""
from __future__ import annotations

import asyncio
import json
import threading
import time
import urllib.parse
import urllib.request
from collections import deque

SYMBOL = "XRPUSDT"
POLL_SECONDS = 5.0
FAPI = "https://fapi.binance.com"
BUFFER = deque(maxlen=1000)
LATEST: dict = {}


def get(path: str, params: dict):
    url = FAPI + path + "?" + urllib.parse.urlencode(params)
    req = urllib.request.Request(url, headers={"User-Agent": "indie-flow-feed/1.0"})
    with urllib.request.urlopen(req, timeout=8) as r:
        return json.loads(r.read().decode())


def sample() -> dict | None:
    try:
        trades = get("/fapi/v1/trades", {"symbol": SYMBOL, "limit": "500"})
        book = get("/fapi/v1/ticker/bookTicker", {"symbol": SYMBOL})
        depth = get("/fapi/v1/depth", {"symbol": SYMBOL, "limit": "20"})
        fund = get("/fapi/v1/fundingRate", {"symbol": SYMBOL, "limit": "1"})
    except Exception:
        return None
    now_ms = int(time.time() * 1000)
    recent = [t for t in trades if now_ms - int(t["time"]) <= 10_000]
    buy = sum(float(t["qty"]) for t in recent if not t["isBuyerMaker"])
    sell = sum(float(t["qty"]) for t in recent if t["isBuyerMaker"])
    bid_qty, ask_qty = float(book["bidQty"]), float(book["askQty"])
    total = bid_qty + ask_qty
    bids, asks = depth.get("bids") or [], depth.get("asks") or []
    return {
        "type": "record",
        "time": int(time.time()),
        "data": {
            "tape_delta_10s": round(buy - sell, 6),
            "tape_rate": round(float(len(recent)) / 10.0, 4),
            "book_imbalance_pct": round(100.0 * (bid_qty - ask_qty) / total, 4) if total else 0.0,
            "bid_wall_px": float(bids[0][0]) if bids else float(book["bidPrice"]),
            "bid_wall_vol": round(sum(float(x[1]) for x in bids[:5]), 6),
            "ask_wall_px": float(asks[0][0]) if asks else float(book["askPrice"]),
            "ask_wall_vol": round(sum(float(x[1]) for x in asks[:5]), 6),
            "funding_rate": float(fund[-1]["fundingRate"]) if fund else 0.0,
        },
    }


def producer():
    while True:
        rec = sample()
        if rec:
            LATEST.clear()
            LATEST.update(rec)
            BUFFER.append(rec)
        time.sleep(POLL_SECONDS)


def stored():
    return list(BUFFER)


async def handler(ws):
    ask = None
    try:
        raw = await asyncio.wait_for(ws.recv(), timeout=2.0)
        msg = json.loads(raw)
        ask = msg.get("replay") if isinstance(msg, dict) else None
    except (asyncio.TimeoutError, Exception):
        ask = None
    if ask:
        items = stored()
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
    while True:
        rec = dict(LATEST)
        if rec and rec.get("time", 0) > last:
            await ws.send(json.dumps(rec, separators=(",", ":")))
            last = rec["time"]
        else:
            await ws.send(json.dumps({"type": "heartbeat"}, separators=(",", ":")))
        await asyncio.sleep(5)


async def main():
    import websockets
    async with websockets.serve(handler, "127.0.0.1", 8788, max_size=65536):
        await asyncio.Future()


if __name__ == "__main__":
    threading.Thread(target=producer, daemon=True).start()
    asyncio.run(main())
