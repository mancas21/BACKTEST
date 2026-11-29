#!/usr/bin/env python
"""_cien_build_plan.py -- pre-register the runnable subset of the 100-strategy
pack. Only the 18 CATALOG ids in cien_engine.py are implemented; the 82 [host]
ids are deliberately NOT planned (no fabricated routing). 4h and BNB-1d have no
native directory, so those cells declare resample_to from 1h.
"""
import json, os, importlib.util
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
spec = importlib.util.spec_from_file_location("cien_plan", os.path.join(ROOT, "code", "cien_engine.py"))
m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)

jobs = []
for sid, c in sorted(m.CATALOG.items()):
    tf, sym = c["tf"], c["sym"]
    sets = [f"id={sid}"]
    native = os.path.join(ROOT, "data", f"binance_klines_{tf}", f"{sym}_{tf}.csv")
    if tf == "4h" or not os.path.exists(native):
        sets.append(f"resample_to={tf}")
    jobs.append(dict(label=f"cien_{sid}_{sym}_{tf}", role="screen", strategy="cien",
                     tf=tf, symbol=sym, set=sets))

plan = dict(name="cien-screen", workers=4,
            gates={"screen": [["n_trades", ">=", 30], ["profit_factor", ">", 1.0],
                              ["return_pct", ">", 0.0]]},
            jobs=jobs)
p = os.path.join(ROOT, "results", "bt_plans", "cien.json")
json.dump(plan, open(p, "w", encoding="utf-8"), indent=1)
print(f"plan: {len(jobs)} cells -> {p}")
print(f"CATALOG implemented: {len(m.CATALOG)} / 100 ; HOST ids not planned: {len(m.HOST_IDS)}")
for j in jobs:
    print(" ", j["label"], j["set"])
