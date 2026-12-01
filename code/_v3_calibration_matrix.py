"""Run the pre-registered v3 calibration grid (18 cells) and save artifacts.

Run: python code/_v3_calibration_matrix.py
"""
import json
import os
import sys

CODE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CODE)
os.chdir(ROOT)
sys.path.insert(0, CODE)

import vrun as V  # noqa: E402

OUT = os.path.join(ROOT, "results", "v3_calibration_matrix.json")
CELLS = [(fam, n, t) for fam in ("A", "B", "C")
         for n in (100, 300) for t in (0.0, 3.0, 5.0)]


def main():
    cells = {}
    for fam, n, t in CELLS:
        params = {"family": fam, "n_trades": n, "t": t,
                  "n_sims": 40, "reps": 5000}
        print(f"[{fam} n={n} t={t:g}] ...", flush=True)
        a = V.make_artifact("gatecalv3", "1h", "BTCUSDT", params)
        p = V.save_artifact(a)
        m = a["metrics"]
        cells[f"{fam}_{n}_{int(t)}"] = {
            "run_id": a["run_id"], "params": params,
            "artifact": os.path.relpath(p, ROOT).replace("\\", "/"),
            "cut_ts": a["core"].get("cut_ts")}
        print(f"    {a['run_id']}  P0/Pw v3={m['pass_rate_joint_v3']:.4f} "
              f"v2={m['pass_rate_joint_v2']:.4f} "
              f"exG7={m['pass_rate_joint_ex_G7_v3']:.4f} "
              f"edge={m['edge_bps_planted']:.2f}bps", flush=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"campaign": "v3-calibration-2026-12-01", "cells": cells},
                  f, indent=1, sort_keys=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
