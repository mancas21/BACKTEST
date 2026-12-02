"""_qpackv3_sweep.py - run all 100 QUANTPACK v3 strategies through vrun.py.

One process so the qpackv3_engine provider cache reuses the parsed panels; each
strategy still gets its own canonical vrun artifact (run_id = sha256 of engine
bytes + params + all served input hashes), saved under results/runs/.

Usage:  python code/_qpackv3_sweep.py [--ids A01,A02] [--grid true|false] [--workers N]
"""
from __future__ import annotations

import argparse
import json
import os
import sys
import time

import vrun

CODE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CODE)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--ids", default="", help="comma-separated strategy ids; default all 100")
    ap.add_argument("--grid", default="true")
    ap.add_argument("--workers", type=int, default=1)
    ap.add_argument("--cut-ts", default="auto")
    a = ap.parse_args()

    sys.path.insert(0, os.path.join(CODE, "quantpack_v3"))
    import registry as R
    ids = [s.strip().upper() for s in a.ids.split(",") if s.strip()] if a.ids else [s["id"] for s in R.REG]
    grid = a.grid.lower() in ("true", "1", "yes")
    params = {"card": None, "grid": grid}

    results = []
    t0 = time.time()
    manifest_path = os.path.join(os.path.dirname(CODE), "results", "_qpackv3_manifest.json")
    for sid in ids:
        prm = dict(params)
        prm["card"] = sid
        art = vrun.make_artifact("qpackv3", "1h", sid, prm, cut_ts=a.cut_ts)
        path = vrun.save_artifact(art)
        m = art["metrics"]
        results.append((sid, art["run_id"], m.get("n_trades"), m.get("profit_factor"),
                        m.get("all_pass"), m.get("verdict_failed")))
        print(f"{sid} {art['run_id']} n={m.get('n_trades')} pf={m.get('profit_factor')} "
              f"all_pass={m.get('all_pass')} failed={m.get('verdict_failed')} "
              f"[{time.time()-t0:.0f}s]", flush=True)
    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump({"ids": ids, "grid": grid, "run_ids": {sid: rid for sid, rid, *_ in results}},
                  f, indent=2)
    print(f"\nDONE {len(results)} strategies in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
