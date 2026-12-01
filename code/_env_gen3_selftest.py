#!/usr/bin/env python
"""_env_gen3_selftest.py -- generation-3 run_id environment binding.

SYNTHETIC: a fake adapter and a tiny CSV. Nothing here is a market result and
nothing carries a citable run_id. Run: python code/_env_gen3_selftest.py
"""
from __future__ import annotations

import argparse
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrun  # noqa: E402

fails = []


def check(name, cond, extra=""):
    print(("PASS  " if cond else "FAIL  ") + name + (f"   [{extra}]" if extra else ""))
    if not cond:
        fails.append(name)


h1 = vrun._env_sha256()
h2 = vrun._env_sha256()
check("env fingerprint is stable within one interpreter", h1 == h2, h1[:12])

os.environ["QAE_ENV_OVERRIDE"] = "simulated-different-interpreter"
h3 = vrun._env_sha256()
os.environ.pop("QAE_ENV_OVERRIDE", None)
check("env fingerprint changes with the declared environment", h3 != h1, h3[:12])

with tempfile.TemporaryDirectory() as td:
    # Never write a synthetic artifact into the real store: input paths are
    # part of core, so each temp dir makes a new run_id and would pollute it.
    old_runs = vrun.RUNS
    vrun.RUNS = str(Path(td) / "runs")
    tmp = Path(td)
    engine = tmp / "fake_engine.py"
    engine.write_text("# synthetic engine\n", encoding="utf-8")
    csvp = tmp / "FAKE_1h.csv"
    rows = ["open_ts,open,high,low,close,volume"]
    t0 = 1609459200000
    for i in range(120):
        px = 100.0 + (i % 7) * 0.1
        rows.append(f"{t0 + i * 3600000},{px},{px + 0.2},{px - 0.2},{px},10")
    csvp.write_text("\n".join(rows) + "\n", encoding="utf-8")

    vrun.ADAPTERS["__envtest"] = {
        "inputs": lambda tf, sym: [str(csvp)],
        "run": lambda paths, params: ({"synthetic": 1.0}, {"note": "synthetic"}, []),
        "sources": [str(engine)],
        "version": "envtest/1",
    }
    base = dict(strategy="__envtest", tf="1h", symbol="FAKE", params={}, cut_ts="full")
    a2 = vrun.make_artifact(**base, env_gen3=False)
    a3 = vrun.make_artifact(**base, env_gen3=True)
    check("gen3 adds env_sha256 to core", "env_sha256" in a3["core"])
    check("legacy artifact has no env_sha256", "env_sha256" not in a2["core"])
    check("gen3 run_id differs from legacy", a3["run_id"] != a2["run_id"])
    check("gen3 run_id equals hash of its own core",
          a3["run_id"] == __import__("hashlib").sha256(
              __import__("json").dumps(a3["core"], sort_keys=True,
                                       separators=(",", ":")).encode()).hexdigest()[:16])

    vrun.save_artifact(a3)
    ns = argparse.Namespace(run_id=a3["run_id"])
    check("gen3 artifact verifies in the same environment", vrun.cmd_verify(ns) == 0)
    os.environ["QAE_ENV_OVERRIDE"] = "simulated-different-interpreter"
    rc = vrun.cmd_verify(ns)
    os.environ.pop("QAE_ENV_OVERRIDE", None)
    check("gen3 artifact REFUSED after environment change", rc == 2)

    led = vrun.make_artifact(**base, ledger_gen=True)
    check("D11 ledger hash is bound into core", "ledger_sha256" in led["core"])
    check("D11 run_id differs from legacy", led["run_id"] != a2["run_id"])
    vrun.save_artifact(led)
    ns_led = argparse.Namespace(run_id=led["run_id"])
    check("ledger-gen artifact verifies with unchanged ledger", vrun.cmd_verify(ns_led) == 0)
    original_ledger_hash = vrun._ledger_sha256
    vrun._ledger_sha256 = lambda: "0" * 64
    rc_led = vrun.cmd_verify(ns_led)
    vrun._ledger_sha256 = original_ledger_hash
    check("ledger-gen artifact REFUSED after ledger change", rc_led == 2)

    vrun.ADAPTERS.pop("__envtest", None)
    vrun.RUNS = old_runs

print()
if fails:
    print(f"{len(fails)} FAILED: {fails}")
    sys.exit(1)
print("all gen3 self-tests passed")
