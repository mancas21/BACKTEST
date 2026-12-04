"""_minimax20_sweep.py - run all 20 MP-STRAT ids through vrun artifacts.
One process; each strategy still gets its own canonical vrun artifact.
"""
from __future__ import annotations

import json
import os
import sys
import time

import vrun

CODE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, CODE)
sys.path.insert(0, os.path.join(CODE, "minimax20_v3"))
import strategies_v3 as S3

IDS = [s[0] for s in S3.STRATEGIES_V3]


def main():
    manifest = {}
    t0 = time.time()
    for sid in IDS:
        art = vrun.make_artifact("minimax20", "1h", sid, {"card": sid}, cut_ts="auto")
        vrun.save_artifact(art)
        m = art["metrics"]
        manifest[sid] = art["run_id"]
        print(f"{sid} {art['run_id']} n={m['n_trades']} pf={m['profit_factor']} "
              f"ret={m['return_pct']:.1f}% bh={m['buy_hold_pct']:.1f}% "
              f"screen={m['screen_pass']} dx={m['max_dd_pct']:.1f}% "
              f"[{time.time()-t0:.0f}s]", flush=True)
    mp = os.path.join(os.path.dirname(CODE), "results", "_minimax20_manifest.json")
    with open(mp, "w", encoding="utf-8") as f:
        json.dump({"run_ids": manifest}, f, indent=2)
    print(f"\nDONE {len(IDS)} strategies in {time.time()-t0:.0f}s")


if __name__ == "__main__":
    main()
