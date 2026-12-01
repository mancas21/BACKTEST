"""Run the Klinger + Double EMA suite: six perps on 1h, repo costs + real
funding, with author/zero controls inside each artifact.

Run: python code/_klinger_matrix.py
"""
import json
import os
import sys

CODE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CODE)
os.chdir(ROOT)
sys.path.insert(0, CODE)

import vrun as V  # noqa: E402

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "SUIUSDT", "LINKUSDT", "HYPEUSDT"]
OUT = os.path.join(ROOT, "results", "klinger_matrix.json")


def main():
    cells = {}
    for sym in SYMBOLS:
        print(f"[{sym} 1h] ...", flush=True)
        a = V.make_artifact("klinger", "1h", sym, {"costs": "repo"})
        p = V.save_artifact(a)
        m = a["metrics"]
        cells[sym] = {"run_id": a["run_id"],
                      "artifact": os.path.relpath(p, ROOT).replace("\\", "/"),
                      "cut_ts": a["core"].get("cut_ts"),
                      "inputs": [os.path.basename(i["path"]) for i in a["inputs"]],
                      "gate_pass": bool(m["gate_pass"])}
        print(f"    {a['run_id']}  net {m['net_pct']:.2f}%  PF "
              f"{m['profit_factor']}  n {m['n_trades']}  gates "
              f"{sum(m['gates'].values())}/{len(m['gates'])}", flush=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"campaign": "klinger-2026-12-01", "cells": cells},
                  f, indent=1, sort_keys=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
