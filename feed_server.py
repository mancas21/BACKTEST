#!/usr/bin/env python3
"""feed_server.py -- public SSE feed of derived live flow for Indie DataFeed.

Publishes, every 5 seconds, one flat typed record built from Binance USDT-M
public REST (no keys, no account):
  tape_delta_10s, tape_rate, book_imbalance_pct,
  bid_wall_px, bid_wall_vol, ask_wall_px, ask_wall_vol, funding_rate

SSE contract: https://takeprofit.com/docs/indie/External-data/Feed-protocol-and-limits
  data: {"time": <unix seconds>, "data": {...}}
level-2 replay: replay_from_time / replay_count+replay_to_time /
replay_from_time+replay_to_time, answered with replay_done.

Listen on localhost only; the public TLS endpoint is provided by cloudflared.
"""
from __future__ import annotations

import json
import threading
import time
import urllib.parse
import urllib.request
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

SYMBOL = "XRPUSDT"
POLL_SECONDS = 5.0
FAPI = "https://fapi.binance.com"
BUFFER = deque(maxlen=1000)
LOCK = threading.Lock()
LATEST: dict = {}


def get(path: str, params: dict | None = None):
    url = FAPI + path
    if params:
        url += "?" + urllib.parse.urlencode(params)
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
    bid_px, ask_px = float(book["bidPrice"]), float(book["askPrice"])
    bid_qty, ask_qty = float(book["bidQty"]), float(book["askQty"])
    total = bid_qty + ask_qty
    bids = depth.get("bids") or []
    asks = depth.get("asks") or []
    return {
        "time": int(time.time()),
        "data": {
            "tape_delta_10s": round(buy - sell, 6),
            "tape_rate": round(float(len(recent)) / 10.0, 4),
            "book_imbalance_pct": round(100.0 * (bid_qty - ask_qty) / total, 4) if total else 0.0,
            "bid_wall_px": float(bids[0][0]) if bids else bid_px,
            "bid_wall_vol": round(sum(float(x[1]) for x in bids[:5]), 6),
            "ask_wall_px": float(asks[0][0]) if asks else ask_px,
            "ask_wall_vol": round(sum(float(x[1]) for x in asks[:5]), 6),
            "funding_rate": float(fund[-1]["fundingRate"]) if fund else 0.0,
        },
    }


def producer():
    global LATEST
    while True:
        rec = sample()
        if rec:
            LATEST = rec
            with LOCK:
                BUFFER.append(rec)
        time.sleep(POLL_SECONDS)


def as_sse(rec: dict) -> bytes:
    return ("data: " + json.dumps(rec, separators=(",", ":")) + "\n\n").encode()


def replay_done(ask: dict) -> bytes:
    return ("event: replay_done\ndata: " + json.dumps(ask, separators=(",", ":"))
            + "\n\n").encode()


def chunk(payload: bytes) -> bytes:
    return f"{len(payload):X}\r\n".encode() + payload + b"\r\n"


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def do_GET(self):
        parsed = urllib.parse.urlparse(self.path)
        if parsed.path != "/feed":
            self.send_error(404)
            return
        q = {k: v[0] for k, v in urllib.parse.parse_qs(parsed.query).items()}
        ask = {}
        for key in ("from_time", "to_time", "count"):
            if key in q:
                try:
                    ask[key] = int(q[key])
                except ValueError:
                    pass
        self.send_response(200)
        self.send_header("Content-Type", "text/event-stream")
        self.send_header("Cache-Control", "no-cache")
        self.send_header("Connection", "keep-alive")
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        try:
            if ask:
                with LOCK:
                    items = list(BUFFER)
                if "count" in ask:
                    cutoff = ask.get("to_time", 2**31 - 1)
                    pool = [r for r in items if r["time"] < cutoff]
                    out = pool[-ask["count"]:]
                else:
                    lo = ask.get("from_time", 0)
                    hi = ask.get("to_time", 2**31 - 1)
                    out = [r for r in items if lo <= r["time"] < hi]
                for rec in out:
                    self.wfile.write(chunk(as_sse(rec)))
                self.wfile.write(chunk(replay_done(ask)))
                self.wfile.flush()
                if "to_time" in ask:
                    return
            last = 0
            while True:
                rec = LATEST
                if rec and rec["time"] > last:
                    self.wfile.write(chunk(as_sse(rec)))
                    self.wfile.flush()
                    last = rec["time"]
                self.wfile.write(chunk(b": heartbeat\n\n"))
                self.wfile.flush()
                time.sleep(5)
        except (BrokenPipeError, ConnectionResetError):
            return


def main():
    threading.Thread(target=producer, daemon=True).start()
    server = ThreadingHTTPServer(("127.0.0.1", 8787), Handler)
    print("feed listening on 127.0.0.1:8787/feed", flush=True)
    server.serve_forever()


if __name__ == "__main__":
    main()
