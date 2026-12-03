"""QCS-CI1 grid: base plus four pre-registered neighbours."""
import json, os, sys
CODE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CODE)
os.chdir(ROOT)
sys.path.insert(0, CODE)
import vrun as V  # noqa: E402
CELLS = [("base", {}), ("window_576", {"window": 576}),
         ("window_864", {"window": 864}),
         ("z_18", {"entry_z": 1.8}), ("z_22", {"entry_z": 2.2})]
OUT = os.path.join(ROOT, "results", "qcs_ci1_matrix.json")


def main():
    cells = {}
    for name, extra in CELLS:
        params = dict(extra)
        params["n_trials"] = 100
        print(f"[{name}] ...", flush=True)
        a = V.make_artifact("qcs_ci1", "1h", "CI_1H", params)
        p = V.save_artifact(a)
        m = a["metrics"]
        cells[name] = {"run_id": a["run_id"], "params": params,
                       "artifact": os.path.relpath(p, ROOT).replace("\\", "/"),
                       "cut_ts": a["core"].get("cut_ts")}
        print(f"    {a['run_id']} IS {m['IS']['ret_pct']:.2f}% "
              f"OOS {m['OOS']['ret_pct']:.2f}% Sharpe {m['FULL']['sharpe']} "
              f"DSR {m['dsr_full']}", flush=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"campaign": "qcs-ci1-2026-12-03", "cells": cells}, f, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
