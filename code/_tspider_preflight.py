#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""_tspider_preflight.py -- fast pre-flight for the TrendSpider-100 cells.

The s101 lesson: three failed 86-minute screen passes were caused by port
bugs a 60-day slice catches in minutes.  For every PORTABLE cell with data
on disk this runs a SHORT slice (last ~1,200 bars) through the real engine
and reports ok / error / no-data / zero-trades.  No artifacts are written.
"""
import importlib.util
import json
import os
import sys
import time
import traceback

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)


def load_vrun():
    spec = importlib.util.spec_from_file_location(
        "vrun_pf", os.path.join(HERE, "vrun.py"))
    v = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(v)
    return v


def load_engine():
    spec = importlib.util.spec_from_file_location(
        "tspider_pf", os.path.join(HERE, "tspider_engine.py"))
    E = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(E)
    return E


def main():
    cells_path = os.path.join(HERE, "tspider100_specs", "cells.json")
    cells = json.load(open(cells_path, encoding="utf-8"))
    v = load_vrun()
    E = load_engine()
    rows = []
    t0 = time.time()
    for slug, cell in sorted(cells.items()):
        if cell["class"] not in ("PORTABLE", "PORTABLE_DECL"):
            rows.append((slug, cell["class"], "-", "skip", ""))
            continue
        sym, tf = cell["symbol"], cell["tf"]
        paths = v._tspider_inputs(tf, sym)
        if not paths or not all(os.path.exists(p) for p in paths):
            rows.append((slug, sym, tf, "NO-DATA", ""))
            continue
        try:
            df = E._load_csv(paths[0])
            tail = df.iloc[-1200:].reset_index(drop=True)
            book, meta = E.run_strategy(
                tail, dict(cell, side=int(cell.get("side", 1))),
                fee=E.FEE_EQ, slip=E.SLIP_EQ,
                charge_funding=sym in ("BTCUSDT", "ETHUSDT"),
                symbol=sym, tf=tf)
            n = len(book.trades)
            rows.append((slug, sym, tf, "ok", f"n={n}"))
        except Exception as e:
            rows.append((slug, sym, tf, "ERROR",
                         repr(e)[:150] + " | " +
                         traceback.format_exc().splitlines()[-2][:120]))
    print("=" * 100)
    n_ok = sum(1 for r in rows if r[3] == "ok")
    n_err = sum(1 for r in rows if r[3] == "ERROR")
    n_nd = sum(1 for r in rows if r[3] == "NO-DATA")
    n_z = sum(1 for r in rows if r[3] == "ok" and r[4] == "n=0")
    for slug, sym, tf, status, detail in rows:
        print(f"[{status:^7}] {sym or '-':7s} {tf or '-':4s} {slug[:52]:52s} {detail}")
    print("=" * 100)
    print(f"ok {n_ok} (zero-trade {n_z}) | error {n_err} | no-data {n_nd} "
          f"| {time.time() - t0:.0f}s")
    if n_err:
        sys.exit(1)


if __name__ == "__main__":
    main()
