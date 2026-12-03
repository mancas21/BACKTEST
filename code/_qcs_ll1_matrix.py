"""QCS-LL1 grid: base plus four pre-registered neighbours."""
import json, os, sys
CODE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CODE)
os.chdir(ROOT)
sys.path.insert(0, CODE)
import vrun as V  # noqa: E402
CELLS = [("base", {}), ("k_2", {"k": 2}), ("k_4", {"k": 4}),
         ("z_08", {"entry_z": 0.8}), ("z_12", {"entry_z": 1.2})]
OUT = os.path.join(ROOT, "results", "qcs_ll1_matrix.json")


def main():
    cells = {}
    for name, extra in CELLS:
        params = dict(extra)
        params["n_trials"] = 100
        print(f"[{name}] ...", flush=True)
        a = V.make_artifact("qcs_ll1", "1h", "LL_1H", params)
        p = V.save_artifact(a)
        m = a["metrics"]
        cells[name] = {"run_id": a["run_id"], "params": params,
                       "artifact": os.path.relpath(p, ROOT).replace("\\", "/"),
                       "cut_ts": a["core"].get("cut_ts")}
        print(f"    {a['run_id']} IS {m['IS']['ret_pct']:.2f}% "
              f"OOS {m['OOS']['ret_pct']:.2f}% Sharpe {m['FULL']['sharpe']} "
              f"DSR {m['dsr_full']}", flush=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"campaign": "qcs-ll1-2026-12-03", "cells": cells}, f, indent=1)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
