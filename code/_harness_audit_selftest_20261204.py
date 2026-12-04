#!/usr/bin/env python3
"""
_harness_audit_selftest_20261204.py -- known-answer checks for the harness
fixes of the 2026-12-04 audit (vrun.py / quant_metrics wiring).

What it proves, each on a hand-built case:
  A. save_artifact is ATOMIC: a serialization failure writes nothing, a valid
     existing artifact of the same id is never rewritten, a non-reproducing
     re-run keeps the original and warns, truncated debris is replaced, no
     temp file is left behind.
  B. artifact_path refuses anything that is not sixteen hex characters.
  C. load_artifact names a truncated file for what it is (debris, not a result).
  D. _benchmark_series reads BOTH stored input shapes, serves the frozen cut,
     is refused when the bytes no longer hash to the artifact, and is cut to
     the traded window.
  E. compute_gates_v2 feeds G7 from the hash-chained ledger.
  F. _corpus_integrity._input_hash equals vrun._slice_serve's recorded hash on
     cases whose answer is known BY CONSTRUCTION (the fixture bytes are built
     in the test), incl. the one-pass pre-fill over several cuts of one file.
  G. _corpus_integrity.classify names every stage of the chain on a fake
     adapter, and --report exits 2 exactly when a cited artifact is not
     re-derivable from disk.

Writes only inside one temporary directory (RUNS is redirected for the
duration); the repository's results/runs/ is never touched.
"""
from __future__ import annotations

import argparse
import contextlib
import glob
import hashlib
import io
import json
import os
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import numpy as np
import pandas as pd

import vrun

FAILS: list = []
REAL_RUNS = vrun.RUNS
REAL_ROOT = vrun.ROOT
H_MS = 3_600_000
T0 = 1_767_225_600_000          # 2026-01-01T00:00:00Z in epoch ms


def check(name: str, cond: bool, detail: str = "") -> None:
    if cond:
        print(f"PASS {name}")
    else:
        print(f"FAIL {name} {detail}")
        FAILS.append(name)


def _artifact(run_id: str, metrics: dict) -> dict:
    return {"schema": vrun.SCHEMA, "run_id": run_id, "strategy": "selftest",
            "symbol": "SELFUSDT", "timeframe": "1h", "params": {},
            "created_utc": "2026-12-04T00:00:00+00:00", "metrics": metrics,
            "tables": [], "core": {}, "provenance": {}, "inputs": []}


def _plant_truncated_file(test_dir: Path, run_id: str) -> Path:
    """Put a deliberately TRUNCATED json file under `run_id` inside the
    test's own temporary directory. The name is a validated run_id and the
    resolved target is checked to sit inside `test_dir` before anything is
    written; it is the debris a failed save used to leave behind."""
    if not vrun._RUN_ID_RE.fullmatch(run_id):
        raise ValueError("not a run_id")
    root = test_dir.resolve()
    target = (root / f"{run_id}.json").resolve()
    if root not in target.parents:
        raise ValueError("refusing to write outside the test directory")
    target.write_text('{"run_id": "' + run_id + '", "metrics": {"return_pct": 1.5',
                      encoding="utf-8")
    return target


def _plant(test_dir: Path, name: str, data) -> Path:
    """Put `data` (bytes or str) in a PLAIN file called `name` inside the test's
    own temporary directory: the name must carry no path part and the resolved
    target must sit inside `test_dir` before anything is written."""
    if os.path.basename(name) != name or name in ("", ".", ".."):
        raise ValueError("not a plain file name")
    root = test_dir.resolve()
    target = (root / name).resolve()
    if root not in target.parents:
        raise ValueError("refusing to write outside the test directory")
    if isinstance(data, bytes):
        target.write_bytes(data)
    else:
        target.write_text(data, encoding="utf-8")
    return target


def _crlf_csv(rows: list) -> bytes:
    """A kline CSV the way the taker exports look: header, CRLF rows, and a
    BLANK line between rows."""
    head = b"open_ts,open,high,low,close,volume\r\n"
    return head + b"".join(str(t).encode() + b",1,2,0,1,1.5\r\n\r\n" for t in rows)


def _bare_csv(rows: list) -> bytes:
    """Headerless: the first field of the first line parses as a number."""
    return b"".join(str(t).encode() + b",1,2,0,1,1.5\n" for t in rows)


def _bare_prefix(rows: list, k: int) -> bytes:
    return b"".join(str(t).encode() + b",1,2,0,1,1.5\n" for t in rows[:k])


def _sha(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def test_integrity_hash(tmp: str) -> None:
    """The tool's in-place hash must equal the hash vrun RECORDS for the same
    (file, cut). Where the fixture is simple enough the answer is also known
    by construction; where vrun's cut has an idiosyncrasy the test pins the
    two properties that make the record honest -- the served rows are exactly
    the rows with ts < cut, and the recorded hash is the hash of the served
    bytes -- and states the idiosyncrasy instead of assuming it away."""
    import _corpus_integrity as CI
    d = Path(tmp)
    rows = [T0 + i * H_MS for i in range(48)]
    cut = lambda ms: vrun._norm_cut_ts(ms)  # noqa: E731

    def agrees(name: str, path: Path, cut_iso, known: str) -> None:
        try:
            mine = CI._input_hash(str(path), cut_iso)
        except Exception as e:  # noqa: BLE001
            mine = f"raised {e!r}"
        vrun._SLICE_CACHE.clear()
        theirs = (vrun._slice_serve(str(path), cut_iso)[0]["sha256"] if cut_iso
                  else vrun._read_input(str(path))["sha256"])
        check(f"F/{name}", mine == known and theirs == known,
              f"tool {str(mine)[:12]} vrun {str(theirs)[:12]} known {known[:12]}")

    # ---- CSV WITHOUT blank lines (the bulk kline files): answer by construction
    head = b"open_ts,open,high,low,close,volume\n"
    body = lambda rs: b"".join(str(t).encode() + b",1,2,0,1,1.5\n" for t in rs)  # noqa: E731
    p = _plant(d, "X_1h.csv", head + body(rows))
    agrees("csv: cut before the first row = the header only", p, cut(T0 - 1), _sha(head))
    agrees("csv: cut ON a row excludes that row", p, cut(rows[10]), _sha(head + body(rows[:10])))
    agrees("csv: cut between rows", p, cut(rows[20] + 1_800_000), _sha(head + body(rows[:21])))
    agrees("csv: cut after the last row = the whole file", p, cut(rows[-1] + 1), _sha(head + body(rows)))
    agrees("csv: legacy whole-file hash", p, None, _sha(head + body(rows)))

    # the one-pass pre-fill over several cuts of ONE file must agree with
    # the single computations above
    CI._HASH_CACHE.clear()
    CI._WORK.update({"files": 0, "bytes": 0})
    cuts = [cut(T0 - 1), cut(rows[10]), cut(rows[20] + 1_800_000), cut(rows[-1] + 1), None]
    known = [_sha(head), _sha(head + body(rows[:10])), _sha(head + body(rows[:21])),
             _sha(head + body(rows)), _sha(head + body(rows))]
    with contextlib.redirect_stderr(io.StringIO()):
        CI._prefill_all([(str(p), c) for c in cuts])
    one_pass = [CI._input_hash(str(p), c) for c in cuts]
    check("F/one pass over five cuts of one file = the single hashes", one_pass == known,
          f"{[k[:8] for k in one_pass]} vs {[k[:8] for k in known]}")
    check("F/the pass read the file exactly once", CI._WORK["files"] == 1, str(CI._WORK))

    # ---- CSV the way the taker exports look: CRLF rows and a BLANK line
    # between rows. No answer by construction here -- vrun's cut leaves the
    # blank line before the first excluded row OUT of the slice -- so the test
    # pins the properties and states the idiosyncrasy.
    tq = _plant(d, "T_1h.csv", _crlf_csv(rows))
    for label, cut_ms in (("cut on a row", rows[10]), ("cut between rows", rows[20] + 1_800_000),
                          ("cut after the last row", rows[-1] + 1)):
        c = cut(cut_ms)
        vrun._SLICE_CACHE.clear()
        rec, served = vrun._slice_serve(str(tq), c)
        served_bytes = Path(served).read_bytes()
        want_rows = pd.read_csv(str(tq))
        want_rows = want_rows[want_rows["open_ts"] < cut_ms].reset_index(drop=True)
        got_rows = pd.read_csv(served)
        check(f"F/taker csv, {label}: served rows are exactly ts < cut",
              got_rows.equals(want_rows) and rec["bars"] == len(want_rows),
              f"{rec['bars']} vs {len(want_rows)}")
        check(f"F/taker csv, {label}: recorded hash == hash of the served bytes",
              rec["sha256"] == _sha(served_bytes), f"{rec['sha256'][:12]} vs {_sha(served_bytes)[:12]}")
        check(f"F/taker csv, {label}: the tool reproduces the recorded hash",
              CI._input_hash(str(tq), c) == rec["sha256"])
    _data_start, boundary, _size = vrun._csv_cut_boundary(str(tq), rows[10])
    first_excluded = _crlf_csv(rows).index(str(rows[10]).encode() + b",1,2,0,1,1.5")
    check("F/taker csv: the blank line before the first excluded row is NOT in the slice "
          "(vrun idiosyncrasy, pinned)",
          boundary == first_excluded - 2, f"boundary {boundary} vs first excluded row {first_excluded}")
    check("F/taker csv: so a cut after the last row is NOT the whole-file hash",
          vrun._slice_serve(str(tq), cut(rows[-1] + 1))[0]["sha256"] != _sha(_crlf_csv(rows)))
    agrees("taker csv: cut before the first row = the header only", tq, cut(T0 - 1),
           _sha(b"open_ts,open,high,low,close,volume\r\n"))
    agrees("taker csv: legacy whole-file hash", tq, None, _sha(_crlf_csv(rows)))

    # headerless CSV: the cut machinery supports it, vrun._read_input cannot
    # DESCRIBE such a slice (pandas takes the first row as the header), so
    # there is no vrun-side record to compare with; the tool's answer is still
    # the by-construction prefix. No stored artifact reads a headerless file.
    q = _plant(d, "Y_1h.csv", _bare_csv(rows))
    check("F/headerless csv: tool hash = by-construction prefix",
          CI._input_hash(str(q), cut(rows[7])) == _sha(_bare_prefix(rows, 7)))

    # funding history: canonical records with t < cut (keys out of order on
    # purpose: the canonical form sorts them)
    recs = [{"r": 0.0001 * (i + 1), "t": T0 + i * 8 * H_MS} for i in range(20)]

    def canon(k: int) -> str:
        return _sha(json.dumps(recs[:k], sort_keys=True, separators=(",", ":")).encode("utf-8"))

    fbytes = json.dumps(recs, indent=2).encode("utf-8")
    fp = _plant(d, "X_funding.json", fbytes)
    agrees("funding: cut before the first settlement", fp, cut(T0 - 1), _sha(b""))
    agrees("funding: cut on a settlement excludes it", fp, cut(recs[7]["t"]), canon(7))
    agrees("funding: cut after the last record = all records, canonical", fp,
           cut(recs[-1]["t"] + 1), canon(20))
    agrees("funding: legacy whole-file hash (not the canonical form)", fp, None, _sha(fbytes))

    # static JSON: hashed and served as its original path under any cut
    sp = _plant(d, "cost_model.json", '{"a": 1, "b": [1, 2]}')
    agrees("static json: whole-file hash under a cut", sp, cut(rows[3]), _sha(b'{"a": 1, "b": [1, 2]}'))
    agrees("static json: legacy whole-file hash", sp, None, _sha(b'{"a": 1, "b": [1, 2]}'))

    # parquet tape: whole-file hash under any cut
    try:
        import pyarrow as pa
        import pyarrow.parquet as pq
        tbl = pa.table({"recv_ts": pa.array([T0, T0 + 1], pa.int64()), "p": pa.array([1.0, 2.0])})
        pq.write_table(tbl, str(d / "tape.parquet"))
        want = vrun._sha256_file(str(d / "tape.parquet"))
        agrees("parquet: whole-file hash under a cut", d / "tape.parquet", cut(rows[3]), want)
    except ImportError:
        check("F/parquet: pyarrow available", False, "pyarrow missing")


def _fake_run(paths, params):
    """Stand-in for an adapter's engine entry. It returns no provenance of its
    own, so make_artifact falls back to the adapter's declared version."""
    return {}, {}, None


def test_integrity_classification(tmp: str) -> None:
    import _corpus_integrity as CI
    key = "zz_selftest_integrity"
    d = Path(tmp)
    rows48 = [T0 + i * H_MS for i in range(48)]
    data = _plant(d, "XUSDT_1h.csv", _crlf_csv(rows48))
    eng = _plant(d, "eng_selftest.py", b"# engine bytes, version one\n")
    cut20 = vrun._norm_cut_ts(rows48[20])
    ad = {"sources": [str(eng)], "version": "t1", "inputs": lambda tf, sym: [str(data)],
          "run": _fake_run}
    vrun.ADAPTERS[key] = ad
    vrun.RUNS = tmp
    vrun.ROOT = tmp
    try:
        cur = CI._current_engines()

        def build(cut_iso=None, inputs=None, version="t1", engine_sha=None, case="", strategy=None):
            k = strategy or key
            srcs = vrun.ADAPTERS[k]["sources"]
            if cut_iso:
                rec = vrun._slice_serve(str(data), cut_iso)[0]
            else:
                rec = vrun._read_input(str(data))
            core = {"strategy": k, "params": {"case": case} if case else {},
                    "inputs": inputs if inputs is not None else [[rec["path"], rec["sha256"], rec["bars"]]],
                    "engine_sha256": engine_sha or vrun._sha256_engine(srcs),
                    "engine_version": version}
            if cut_iso:
                core["cut_ts"] = cut_iso
            rid = hashlib.sha256(json.dumps(core, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]
            _plant(d, f"{rid}.json", json.dumps({
                "run_id": rid, "strategy": k, "symbol": "XUSDT", "timeframe": "1h",
                "params": core["params"], "metrics": {}, "tables": None,
                "core": core, "inputs": [rec],
                "provenance": {"engine_files": [os.path.basename(s) for s in srcs]}}))
            return rid

        def status(rid: str, check_data: bool = True) -> str:
            return CI.classify(vrun.artifact_path(rid), cur, check_data)[2]

        good = build(cut20)
        check("G/gen-2 artifact: engine bytes match", status(good, False) == "engine_exact")
        check("G/gen-2 artifact: every hash stage matches", status(good) == "hash_exact")

        # an APPEND after the cut cannot stale it
        _plant(d, "XUSDT_1h.csv", _crlf_csv(rows48 + [rows48[-1] + i * H_MS for i in range(1, 13)]))
        check("G/append after the cut leaves the artifact exact", status(good) == "hash_exact")

        # an EDIT inside the cut is caught
        edited = _crlf_csv(rows48).replace(b",1,2,0,1,1.5\r\n\r\n", b",1,2,0,7.25,1.5\r\n\r\n", 1)
        _plant(d, "XUSDT_1h.csv", edited)
        check("G/edit inside the cut -> data_stale", status(good) == "data_stale")

        # a recorded hash that the bytes never had (tampered input record,
        # binding kept consistent on purpose so the chain reaches the data)
        _plant(d, "XUSDT_1h.csv", _crlf_csv(rows48))
        liar = build(cut20, inputs=[[os.path.abspath(str(data)), "0" * 64, 20]])
        check("G/recorded hash the bytes never had -> data_stale", status(liar) == "data_stale")

        # the adapter now resolves a different list / cannot resolve
        ad["inputs"] = lambda tf, sym: []
        check("G/adapter resolves another input list -> inputs_relisted", status(good) == "inputs_relisted")

        def _boom(tf, sym):
            raise FileNotFoundError("gone")
        ad["inputs"] = _boom
        check("G/input resolution raises FileNotFoundError -> data_missing", status(good) == "data_missing")

        def _no_tf(tf, sym):
            raise KeyError("1d")            # TF_DIR[tf] for a tf the store lacks
        ad["inputs"] = _no_tf
        check("G/input resolution raises KeyError -> inputs_unresolvable",
              status(good) == "inputs_unresolvable")
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = vrun.cmd_verify(argparse.Namespace(run_id=good))
        check("G/verify refuses BY NAME (exit 2) instead of a traceback when the input "
              "list can no longer be resolved",
              rc == 2 and "can no longer resolve" in buf.getvalue(), f"rc {rc} {buf.getvalue()[-160:]}")
        ad["inputs"] = lambda tf, sym: [str(data)]

        # data_dir: the adapter's own lambda is not consulted (its result was
        # always discarded there), so a tf the crypto store lacks resolves fine
        head = b"open_ts,open,high,low,close,volume\n"
        body = lambda rs: b"".join(str(t).encode() + b",1,2,0,1,1.5\n" for t in rs)  # noqa: E731
        eq = _plant(d, "SPY_1d.csv", head + body(rows48))
        eqkey = key + "_eq"
        vrun.ADAPTERS[eqkey] = {"sources": [str(eng)], "version": "t1", "inputs": _no_tf,
                                "run": _fake_run}
        cur = CI._current_engines()
        eq_rec = vrun._read_input(str(eq))
        eq_params = {"data_dir": tmp}
        eq_core = {"strategy": eqkey, "params": eq_params,
                   "inputs": [[eq_rec["path"], eq_rec["sha256"], eq_rec["bars"]]],
                   "engine_sha256": vrun._sha256_engine(vrun.ADAPTERS[eqkey]["sources"]),
                   "engine_version": "t1"}
        eq_rid = hashlib.sha256(json.dumps(eq_core, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]
        _plant(d, f"{eq_rid}.json", json.dumps({
            "run_id": eq_rid, "strategy": eqkey, "symbol": "SPY", "timeframe": "1d",
            "params": eq_params, "core": eq_core, "inputs": [eq_rec], "provenance": {},
            "metrics": {}, "tables": None}))
        check("G/data_dir: a lambda that raises is not consulted -> the alternative file resolves",
              CI._resolved_paths({"strategy": eqkey, "symbol": "SPY", "timeframe": "1d",
                                  "params": eq_params}, vrun.ADAPTERS[eqkey])
              == [os.path.abspath(str(eq))])
        check("G/data_dir artifact on a tf the crypto store lacks classifies hash_exact",
              status(eq_rid) == "hash_exact", status(eq_rid))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = vrun.cmd_verify(argparse.Namespace(run_id=eq_rid))
        check("G/data_dir artifact verifies end to end (was a KeyError traceback)",
              rc == 0 and "reproduces bit-for-bit" in buf.getvalue(), f"rc {rc} {buf.getvalue()[-200:]}")

        # a core key the command no longer produces (an edited policy) is a
        # refusal even when the engine output is identical
        pol = build(cut20, case="policy")
        doc = json.loads((d / f"{pol}.json").read_text(encoding="utf-8"))
        doc["core"]["policy_hash"] = "0" * 16
        pol2 = hashlib.sha256(json.dumps(doc["core"], sort_keys=True,
                                         separators=(",", ":")).encode()).hexdigest()[:16]
        doc["run_id"] = pol2
        _plant(d, f"{pol2}.json", json.dumps(doc))
        buf = io.StringIO()
        with contextlib.redirect_stdout(buf):
            rc = vrun.cmd_verify(argparse.Namespace(run_id=pol2))
        check("G/a core key today's command does not produce -> REFUSED, naming the key",
              rc == 2 and "differs in ['policy_hash']" in buf.getvalue(), f"rc {rc} {buf.getvalue()[-200:]}")

        # the other hash stages verify compares
        ad["version"] = "t2"
        check("G/adapter version moved, engine emits none -> version_drift", status(good) == "version_drift")
        ad["version"] = "t1"
        # ...and the tool stays SILENT where the engine emits its own version
        # (verify uses the emitted one, and only a run can show what it is)
        emits = key + "_emits"
        eng2 = _plant(d, "eng_emits.py", b'ENGINE_VERSION = "e-1"\n')
        vrun.ADAPTERS[emits] = {"sources": [str(eng2)], "version": "e-9",
                                "inputs": lambda tf, sym: [str(data)], "run": _fake_run}
        cur = CI._current_engines()
        own = build(cut20, case="emits", version="e-1", strategy=emits)
        check("G/engine that mentions a version of its own: no version flag",
              status(own) == "hash_exact", status(own))
        drift = build(cut20, engine_sha="f" * 64)
        check("G/engine sha that the files do not have -> engine_drift_code",
              status(drift) == "engine_drift_code")
        _plant(d, "eng_selftest.py", b"# engine bytes, version two\n")
        cur = CI._current_engines()          # the on-disk engine hash moved
        check("G/edited engine file -> engine_drift_code", status(good, False) == "engine_drift_code")
        _plant(d, "eng_selftest.py", b"# engine bytes, version one\n")
        cur = CI._current_engines()
        check("G/engine restored -> exact again", status(good) == "hash_exact")

        # the input file is gone
        os.remove(data)
        check("G/input file deleted -> data_missing", status(good) == "data_missing")
        _plant(d, "XUSDT_1h.csv", _crlf_csv(rows48))

        # legacy artifacts: whole-file hash, so an append DOES stale them
        legacy = build(None)
        check("G/legacy artifact, file unchanged -> hash_exact", status(legacy) == "hash_exact")
        _plant(d, "XUSDT_1h.csv", _crlf_csv(rows48 + [rows48[-1] + H_MS]))
        check("G/legacy artifact after an append -> data_stale_legacy",
              status(legacy) == "data_stale_legacy")
        check("G/...while the gen-2 artifact is still exact", status(good) == "hash_exact")
        _plant(d, "XUSDT_1h.csv", _crlf_csv(rows48))

        # the stages before the engine (distinct cores: a fixture must never
        # overwrite another one -- same core, same id)
        broken = build(cut20, case="binding")
        doc = json.loads((d / f"{broken}.json").read_text(encoding="utf-8"))
        doc["run_id"] = "0" * 16
        _plant(d, f"{broken}.json", json.dumps(doc))
        check("G/core that does not hash to the id -> binding_broken", status(broken) == "binding_broken")
        other = build(cut20, case="unregistered")
        doc = json.loads((d / f"{other}.json").read_text(encoding="utf-8"))
        doc["strategy"] = "no_such_strategy"
        _plant(d, f"{other}.json", json.dumps(doc))
        check("G/strategy not in ADAPTERS -> unregistered", status(other) == "unregistered")
        check("G/the fixtures above did not overwrite the good artifact", status(good) == "hash_exact")

        # --report: the gate a report passes before it is sent
        CI._HASH_CACHE.clear()
        _plant(d, "rep.md", f"# report\n\ngood: {good}\nbad: {liar}\n")
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            rc = CI.main(["--data", "--report", "rep.md"])
        check("G/--report exits 2 while a cited artifact is not re-derivable", rc == 2, str(rc))
        _plant(d, "rep.md", f"# report\n\ngood: {good}\nlegacy: {legacy}\n")
        _plant(d, "XUSDT_1h.csv", _crlf_csv(rows48))
        out = io.StringIO()
        with contextlib.redirect_stdout(out), contextlib.redirect_stderr(io.StringIO()):
            rc = CI.main(["--data", "--report", "rep.md"])
        check("G/--report exits 0 when every cited artifact is hash_exact", rc == 0,
              f"rc {rc}\n{out.getvalue()[-900:]}")
        check("G/the test left no temp slice behind in the repository",
              not glob.glob(os.path.join(REAL_RUNS, ".tmp_*")))
    finally:
        vrun.ADAPTERS.pop(key, None)
        vrun.ADAPTERS.pop(key + "_emits", None)
        vrun.ADAPTERS.pop(key + "_eq", None)
        vrun.RUNS = REAL_RUNS
        vrun.ROOT = REAL_ROOT


def test_save_artifact(tmp: str) -> None:
    vrun.RUNS = tmp
    rid = "0123456789abcdef"
    p = vrun.save_artifact(_artifact(rid, {"return_pct": 1.5}))
    check("A/new artifact written as valid JSON",
          json.load(open(p, encoding="utf-8"))["run_id"] == rid)
    first = os.stat(p).st_mtime_ns
    txt_first = Path(p).read_text(encoding="utf-8")

    # same core -> same metrics: the record is left exactly as first written
    vrun.save_artifact(_artifact(rid, {"return_pct": 1.5}))
    check("A/identical re-run does not rewrite the record",
          os.stat(p).st_mtime_ns == first and Path(p).read_text(encoding="utf-8") == txt_first)

    # same id, different metrics: non-reproducible -> original kept + warning
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf):
        vrun.save_artifact(_artifact(rid, {"return_pct": 9.9}))
    check("A/non-reproducing re-run keeps the original",
          json.load(open(p, encoding="utf-8"))["metrics"] == {"return_pct": 1.5})
    check("A/non-reproducing re-run warns", "DIFFERENT" in buf.getvalue())

    # debris: a truncated file under a real id is replaced
    _plant_truncated_file(Path(tmp), rid)
    vrun.save_artifact(_artifact(rid, {"return_pct": 1.5}))
    check("A/truncated debris is replaced by the valid document",
          json.load(open(p, encoding="utf-8"))["metrics"] == {"return_pct": 1.5})

    # serialization failure half-way: nothing is written, nothing is left
    rid2 = "fedcba9876543210"
    raised = False
    try:
        vrun.save_artifact(_artifact(rid2, {"gate": np.bool_(True)}))
    except TypeError:
        raised = True
    check("A/serialization failure raises", raised)
    check("A/serialization failure leaves NO file and NO temp file",
          not os.path.exists(vrun.artifact_path(rid2))
          and not glob.glob(os.path.join(tmp, ".tmp_*")))
    check("A/artifact bytes use LF, not the platform newline",
          b"\r\n" not in Path(p).read_bytes())
    vrun.RUNS = REAL_RUNS


def test_paths(tmp: str) -> None:
    for bad in ("../../x", "0123456789abcde", "0123456789abcdef0", "ZZZZ", "", None, 12345):
        try:
            vrun.artifact_path(bad)
            check(f"B/artifact_path refuses {bad!r}", False, "(accepted)")
        except ValueError:
            check(f"B/artifact_path refuses {bad!r}", True)
    check("B/artifact_path accepts a run_id case-insensitively",
          vrun.artifact_path("0123456789ABCDEF").endswith(os.path.join("0123456789abcdef.json")))
    vrun.RUNS = tmp
    _plant_truncated_file(Path(tmp), "00aa00aa00aa00aa")
    try:
        vrun.load_artifact("00aa00aa00aa00aa")
        check("C/truncated artifact is refused", False, "(loaded)")
    except ValueError as e:
        check("C/truncated artifact is refused and named as debris",
              "CORRUPT" in str(e) and "not a result" in str(e), str(e)[:80])
    vrun.RUNS = REAL_RUNS


def test_benchmark_series() -> None:
    p = os.path.join(vrun.DATA, "binance_klines_1d_taker", "BTCUSDT_1d.csv")
    if not os.path.exists(p):
        check("D/fixture present", False, p)
        return
    cut = "2026-11-01T00:00:00+00:00"
    rec, served = vrun._slice_serve(p, cut)
    sliced = pd.read_csv(served)
    check("D/fixture slice is the frozen prefix",
          rec["bars"] == len(sliced) and int(sliced["open_ts"].iloc[-1]) < 1793491200000)
    trades = [{"entry_time": "2026-03-10T00:00:00+00:00", "exit_time": "2026-04-20T00:00:00+00:00",
               "gross_ret": 0.0, "cost_ret": 0.0}] * 3

    def art(inputs):
        return {"run_id": "00aa00aa00aa00aa", "symbol": "BTCUSDT", "timeframe": "1d",
                "inputs": inputs, "core": {"cut_ts": cut}, "trades_v2": trades, "metrics": {}}

    s = vrun._benchmark_series(art([{"path": p, "sha256": rec["sha256"], "bars": rec["bars"]}]))
    check("D/dict-shaped input record is read", isinstance(s, pd.Series) and len(s) > 0)
    check("D/series is cut to the traded window",
          isinstance(s, pd.Series)
          and s.index[0] == pd.Timestamp("2026-03-10", tz="UTC")
          and s.index[-1] == pd.Timestamp("2026-04-20", tz="UTC"),
          "" if s is None else f"{s.index[0]} .. {s.index[-1]}")
    check("D/len == whole window (42 daily bars incl. both ends)",
          isinstance(s, pd.Series) and len(s) == 42, str(None if s is None else len(s)))

    s2 = vrun._benchmark_series(art([[p, rec["sha256"], rec["bars"]]]))
    check("D/list-shaped input record (core shape) is read",
          isinstance(s2, pd.Series) and s2.equals(s))

    s3 = vrun._benchmark_series(art([{"path": p, "sha256": "0" * 64, "bars": rec["bars"]}]))
    check("D/bytes that no longer hash to the artifact are refused", s3 is None)
    check("D/refusal carries the reason",
          "no longer hashes" in vrun._BENCH_NOTE.get("00aa00aa00aa00aa", ""))

    fund = os.path.join(vrun.DATA, "binance_funding", "BTCUSDT_funding.json")
    if os.path.exists(fund):
        check("D/a non-CSV input is skipped, the kline file is used",
              isinstance(vrun._benchmark_series(
                  art([{"path": fund, "sha256": None, "bars": 0},
                       {"path": p, "sha256": rec["sha256"], "bars": rec["bars"]}])), pd.Series))
    check("D/no kline input -> None with a reason",
          vrun._benchmark_series({"run_id": "00aa00aa00aa00aa", "inputs": [], "core": {}}) is None
          and "no kline CSV" in vrun._BENCH_NOTE.get("00aa00aa00aa00aa", ""))


def test_ledger_wiring() -> None:
    led = vrun._trial_ledger_context()
    check("E/ledger is read and its chain verifies", led["ledger_ok"] and led["n_trials"] > 0,
          str(led))
    check("E/ledger supplies a trial-Sharpe variance", led["trial_sr_var"] is not None)
    # 120 trades closing on 120 DIFFERENT days with alternating outcomes: G7
    # needs g7_min_days (60) daily returns AND a non-zero dispersion before it
    # reaches the DSR itself
    days = pd.date_range("2026-01-01", periods=120, freq="D", tz="UTC")
    trades = [{"entry_time": d.isoformat(), "exit_time": (d + pd.Timedelta(hours=5)).isoformat(),
               "gross_ret": 0.0031 if i % 2 == 0 else 0.0001, "cost_ret": 0.0011}
              for i, d in enumerate(days)]
    art = {"run_id": "00aa00aa00aa00aa", "symbol": "BTCUSDT", "timeframe": "1d",
           "metrics": {}, "core": {}, "inputs": [], "trades_v2": trades}
    r = vrun.compute_gates_v2(art)
    info = r.get("trial_ledger") or {}
    check("E/compute_gates_v2 reports the ledger it used",
          info.get("source") == "ledger" and info.get("n_trials") == led["n_trials"], str(info))
    g7 = (r.get("gates") or {}).get("G7") or {}
    check("E/G7 evaluates the DSR instead of failing for want of a count",
          "reason" not in g7 and g7.get("T") == 120
          and g7.get("n_eff_trials") == float(led["n_trials"])
          and np.isfinite(g7.get("sr0")), str(g7)[:160])
    # wiring, not outcome: sr0 must be the expected-maximum bar derived from
    # the ledger's OWN variance and trial count (Bailey & Lopez de Prado 2014),
    # whatever estimator the ledger uses now or later
    import math
    from statistics import NormalDist
    nd, gamma = NormalDist(), 0.5772156649015329
    n_eff = float(led["n_trials"])
    exp_sr0 = led["trial_sr_var"] ** 0.5 * (
        (1 - gamma) * nd.inv_cdf(1 - 1 / n_eff) + gamma * nd.inv_cdf(1 - 1 / (n_eff * math.e)))
    check("E/the deflation bar is the one derived from the ledger's variance",
          isinstance(g7.get("sr0"), float) and abs(g7["sr0"] - exp_sr0) < 1e-12,
          f"{g7.get('sr0')} vs {exp_sr0}")


def main() -> int:
    with tempfile.TemporaryDirectory(prefix="vrun_selftest_") as tmp:
        test_save_artifact(tmp)
        test_paths(tmp)
        test_integrity_hash(tmp)
        test_integrity_classification(tmp)
    test_benchmark_series()
    test_ledger_wiring()
    if FAILS:
        print(f"\nSELFTEST FAILED: {len(FAILS)} -> {FAILS}")
        return 1
    print("\nALL PASS")
    return 0


if __name__ == "__main__":
    sys.exit(main())
