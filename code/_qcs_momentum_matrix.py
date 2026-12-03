"""Run QCS-MOM-1: base cell plus the four pre-registered +/-20% neighbours."""
import json, os, sys

CODE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(CODE)
os.chdir(ROOT)
sys.path.insert(0, CODE)
import vrun as V  # noqa: E402

CELLS = [
    ("base", {}),
    ("lookback_134", {"lookback": 134}),
    ("lookback_202", {"lookback": 202}),
    ("er_len_16", {"er_len": 16}),
    ("er_len_24", {"er_len": 24}),
]
OUT = os.path.join(ROOT, "results", "qcs_momentum_matrix.json")


def main():
    cells = {}
    for name, extra in CELLS:
        params = dict(extra)
        params["n_trials"] = 100
        print(f"[{name}] ...", flush=True)
        a = V.make_artifact("qcs_momentum", "1h", "U_1H", params)
        p = V.save_artifact(a)
        m = a["metrics"]
        cells[name] = {"run_id": a["run_id"], "params": params,
                       "artifact": os.path.relpath(p, ROOT).replace("\\", "/"),
                       "cut_ts": a["core"].get("cut_ts")}
        print(f"    {a['run_id']}  IS {m['IS']['ret_pct']:.2f}%  "
              f"OOS {m['OOS']['ret_pct']:.2f}%  "
              f"Sharpe {m['FULL']['sharpe']}  DSR {m['dsr_full']}", flush=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump({"campaign": "qcs-momentum-2026-12-03", "cells": cells},
                  f, indent=1, sort_keys=False)
    print("wrote", OUT)


if __name__ == "__main__":
    main()
