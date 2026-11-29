#!/usr/bin/env python
"""_cien_run_all.py -- run the 18 pre-registered cells directly via vrun.py,
sequentially (bt.py's multiprocessing pool is unreliable with this engine:
AttributeError/MemoryError/TypeError -> sequential fallback). Writes one line
per cell with its run_id; a failed cell is logged explicitly, never skipped.
"""
import json, os, subprocess, sys, time
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PY = sys.executable
plan = json.load(open(os.path.join(ROOT, "results", "bt_plans", "cien.json"), encoding="utf-8"))
log = open(os.path.join(ROOT, "results", "cien_direct_run.log"), "w", encoding="utf-8")
t0 = time.time()
for j in plan["jobs"]:
    cmd = [PY, os.path.join(ROOT, "code", "vrun.py"), "run", "--strategy", "cien",
           "--tf", j["tf"], "--symbol", j["symbol"]]
    for s in j["set"]:
        cmd += ["--set", s]
    p = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True,
                       encoding="utf-8", errors="replace", env=dict(os.environ, PYTHONPATH=""))
    txt = (p.stdout or "") + (p.stderr or "")
    rid = ""
    import re
    m = re.search(r"artifact\s*:\s*\S+[\\/]([0-9a-f]{16})\.json", txt)
    if m: rid = m.group(1)
    m2 = re.search(r"run_id\s*:\s*([0-9a-f]{16})", txt)
    if m2: rid = m2.group(1)
    status = "OK" if rid else "FAIL"
    line = f"{j['label']:<28} {status} {rid} rc={p.returncode}"
    print(line, flush=True); log.write(line + "\n"); log.flush()
    if not rid:
        log.write(txt[-1200:] + "\n"); log.flush()
log.write(f"\n{len(plan['jobs'])} cells in {time.time()-t0:.0f}s\n")
log.close()
