#!/usr/bin/env python3
"""
_corpus_integrity.py -- which stored artifacts can still be re-derived from
the bytes on disk? Read-only: prints to stdout, writes nothing.

`vrun verify` answers this one artifact at a time by RE-RUNNING the engine.
This answers it for the whole corpus (or for every run_id a report cites)
without running anything: it compares the hashes an artifact stores with the
bytes on disk today, in the order verify compares them.

Status of one artifact:
  engine_exact        the engine on disk is byte-identical to the hashed one
      with --data this class is split further:
  hash_exact          engine exact AND every other hash `verify` compares
                      without running the engine still matches: environment,
                      trial ledger, policy, the version where it is checkable
                      (see version_drift), and the inputs under the artifact's
                      own frozen cut. Only the engine re-run is left, and that
                      is `verify`'s job.
  data_stale          a gen-2 artifact whose bytes BEFORE its cut changed (an
                      edit inside the cut: verify says STALE, exit 3)
  data_stale_legacy   a legacy artifact (full-file hash) whose file changed --
                      any append does this; the museum is not migrated
  data_missing        an input file is gone
  data_unreadable     an input cannot be parsed by the cut machinery
  inputs_relisted     the adapter now resolves a different input list (verify
                      would say STALE: an added or removed input file)
  inputs_unresolvable the adapter's input resolution raised
  env_drift / ledger_drift / policy_drift
                      another hash stage verify compares moved
  version_drift       the engine_version moved -- flagged ONLY where that is
                      certain: an engine that emits its own version into its
                      provenance makes the adapter's declared one irrelevant
                      (verify uses the emitted one), and whether it emits can
                      only be known by running it. Where any source mentions
                      `engine_version` the tool says nothing about the version.
  engine_drift_code   same file list, different bytes: the engine was edited
                      after the artifact was written
  engine_drift_sources the adapter now hashes files it did not hash then
  orphaned            a declared engine source is missing from disk
  binding_broken      the stored core does not hash to its run_id
  snapshot_renamed    the core is honest but the file name is not the id (a
                      snapshot renamed on purpose; not loadable by id)
  unregistered        the strategy is no longer in vrun.ADAPTERS
  unparseable         not valid JSON (debris of an interrupted save)

`engine_exact` alone is NECESSARY, not sufficient. `hash_exact` is still not
`verify OK`: non-determinism in the engine can only be caught by running it.

The data hashes are computed WITHOUT materializing a slice: each data file is
read once, in ascending cut order, and the hasher state is cloned at every
boundary (the same bytes `vrun._slice_serve` would copy to a temp dir and
hash). `_harness_audit_selftest_20261204.py` section F proves the two agree.

Usage:
    python code/_corpus_integrity.py                 # corpus summary (engine bytes)
    python code/_corpus_integrity.py --data          # + data hashes (reads the data files)
    python code/_corpus_integrity.py --min 1         # every strategy row
    python code/_corpus_integrity.py --json          # machine-readable
    python code/_corpus_integrity.py --data --why     # + what changed, per artifact
    python code/_corpus_integrity.py --data --reports
                                                    # every results/*.md and root document:
                                                    # which ones cite artifacts that are no
                                                    # longer re-derivable (the refresh list)
    python code/_corpus_integrity.py --data --report results/foo.md
                                                    # status of every run_id the
                                                    # report cites (exit 2 if any
                                                    # cited artifact cannot be
                                                    # re-derived from disk)
"""
from __future__ import annotations

import argparse
import glob
import hashlib
import inspect
import json
import os
import re
import sys
import time
from collections import Counter, defaultdict

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrun  # noqa: E402

RUN_ID_RE = re.compile(r"\b[0-9a-fA-F]{16}\b")
ORDER = ("engine_exact", "hash_exact", "data_stale", "data_stale_legacy", "data_missing",
         "data_unreadable", "inputs_relisted", "inputs_unresolvable", "env_drift",
         "ledger_drift", "policy_drift", "version_drift", "engine_drift_code",
         "engine_drift_sources", "orphaned", "binding_broken", "snapshot_renamed",
         "unregistered", "unparseable")
# statuses a report is allowed to cite
GOOD = ("engine_exact", "hash_exact", "no_file")

_EMPTY_SHA = hashlib.sha256(b"").hexdigest()
_HASH_CACHE: dict = {}      # (realpath, cut_iso|"", size, mtime_ns) -> sha256
_HASH_FAIL: dict = {}       # same key -> why the hash could not be computed
_WORK = {"files": 0, "bytes": 0, "seconds": 0.0}


def _current_engines() -> dict:
    """adapter -> {"sha": hash of its declared sources (None if one is missing),
    "files": the sorted basenames it hashes, "adapter": the ADAPTERS entry}"""
    out = {}
    for key, a in vrun.ADAPTERS.items():
        missing = [s for s in a["sources"] if not os.path.exists(s)]
        out[key] = {
            "sha": None if missing else vrun._sha256_engine(a["sources"]),
            "files": sorted(os.path.basename(s) for s in a["sources"]),
            "adapter": a,
        }
    return out


# --------------------------------------------------------------------------- #
# data hashes: the bytes `_slice_serve` would hash, computed in place
# --------------------------------------------------------------------------- #
def _is_funding(data) -> bool:
    """The same test vrun._slice_serve makes (N6: not every JSON is a funding
    history; a static config is hashed and served as its original path)."""
    return (isinstance(data, list) and bool(data)
            and all(isinstance(x, dict) and "t" in x for x in data[:5]))


def _funding_hash(recs, cut_ms) -> str:
    """Hash of the canonical records with t < cut. Mirrors _slice_serve exactly,
    INCLUDING its one idiosyncrasy: an empty slice records the hash of ZERO
    bytes (not of the two-byte `[]` it writes) -- changing that here would
    disagree with the artifacts instead of describing them."""
    kept = [x for x, t in recs if t < cut_ms]
    if not kept:
        return _EMPTY_SHA
    return hashlib.sha256(json.dumps(kept, sort_keys=True, separators=(",", ":"))
                          .encode("utf-8")).hexdigest()


def _prefill(path: str, keys: dict) -> None:
    """Fill _HASH_CACHE for every `keys` entry ({cut_iso or None: cache_key}) by
    reading `path` ONCE. A CSV is read in ascending boundary order and the
    hasher is cloned at each boundary; a funding history is parsed once; static
    JSON and parquet are whole-file hashes for every cut."""
    st = os.stat(path)
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json":
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if not _is_funding(data):
            full = vrun._sha256_file(path)
            for k in keys.values():
                _HASH_CACHE[k] = full
            _WORK["bytes"] += st.st_size
            return
        recs = [(x, int(x["t"])) for x in data if isinstance(x, dict) and "t" in x]
        for c, k in keys.items():
            if c is None:            # legacy: full-file hash, not the canonical form
                _HASH_CACHE[k] = vrun._sha256_file(path)
                _WORK["bytes"] += st.st_size
            else:
                _HASH_CACHE[k] = _funding_hash(recs, vrun._parse_cut_ts(c))
        return
    if ext == ".parquet":
        full = vrun._sha256_file(path)
        for k in keys.values():
            _HASH_CACHE[k] = full
        _WORK["bytes"] += st.st_size
        return
    # CSV (and anything else: the cut machinery decides whether it parses).
    # One rule for every shape: the recorded hash is the hash of bytes
    # [0, boundary). With a header and a cut before the first row the boundary
    # is the header itself (the engine is served a header-only file); in a
    # file with blank lines between rows the boundary sits right after the
    # last kept row's line end, so the blank line before the first excluded
    # row is not part of the slice. Both are vrun's behaviour, measured, and
    # the served bytes always hash to the recorded value.
    bounds = {}
    for c, k in keys.items():
        if c is None:
            bounds[k] = (0, st.st_size)            # legacy == the whole file
        else:
            data_start, boundary, _size = vrun._csv_cut_boundary(path, vrun._parse_cut_ts(c))
            bounds[k] = (data_start, boundary)
    h = hashlib.sha256()
    pos = 0
    with open(path, "rb") as f:
        for k, (_data_start, boundary) in sorted(bounds.items(), key=lambda kv: kv[1][1]):
            f.seek(pos)
            remaining = boundary - pos
            while remaining > 0:
                chunk = f.read(min(1 << 20, remaining))
                if not chunk:
                    break
                h.update(chunk)
                remaining -= len(chunk)
            pos = boundary
            _HASH_CACHE[k] = h.copy().hexdigest()
    _WORK["bytes"] += pos


def _prefill_all(pairs) -> None:
    """Hash every (path, cut) pair once. `pairs` come from the artifacts' own
    input records; a file that cannot be read is remembered, not raised, so
    one bad input classifies its artifacts instead of stopping the sweep."""
    by_file = defaultdict(set)
    for p, c in pairs:
        by_file[os.path.realpath(p)].add(c)
    total, t0 = len(by_file), time.time()
    for i, (rp, cuts) in enumerate(sorted(by_file.items()), 1):
        try:
            st = os.stat(rp)
        except OSError as e:
            for c in cuts:
                _HASH_FAIL[(rp, c or "", 0, 0)] = repr(e)
            continue
        keys = {c: (rp, c or "", st.st_size, st.st_mtime_ns) for c in cuts}
        try:
            _prefill(rp, keys)
        except (ValueError, OSError, KeyError, TypeError, IndexError) as e:
            for k in keys.values():
                _HASH_FAIL[k] = f"{type(e).__name__}: {e}"
        _WORK["files"] += 1
        if i % 50 == 0 or i == total:
            sys.stderr.write(f"\r  hashing data: {i}/{total} files, "
                             f"{_WORK['bytes'] / 1e9:.2f} GB")
            sys.stderr.flush()
    _WORK["seconds"] = time.time() - t0
    if total:
        sys.stderr.write("\n")


def _input_hash(path: str, cut_iso) -> str:
    """The sha256 an artifact records for `path` under `cut_iso` (None = legacy
    whole-file hash). Raises whatever stopped the computation."""
    st = os.stat(path)
    c = cut_iso or None
    key = (os.path.realpath(path), c or "", st.st_size, st.st_mtime_ns)
    if key in _HASH_FAIL:
        raise ValueError(_HASH_FAIL[key])
    if key not in _HASH_CACHE:
        _prefill(os.path.realpath(path), {c: key})
        _WORK["files"] += 1
    return _HASH_CACHE[key]


def _resolved_paths(a: dict, ad: dict) -> list:
    """The input list make_artifact would build today for this artifact, by the
    harness's OWN resolution (vrun._resolve_inputs: one definition for runs,
    verify and this tool)."""
    return [os.path.abspath(p) for p in
            vrun._resolve_inputs(ad, a["timeframe"], a["symbol"], a.get("params") or {})]


_ENV_HASH: str | None = None
_VERSION_CHECKABLE: dict = {}


def _version_checkable(ad: dict) -> bool:
    """True only where it is CERTAIN that make_artifact falls back to the
    adapter's declared version: neither the run wrapper nor any declared
    engine source mentions `engine_version`. An engine that emits its own
    version into provenance makes the declared one irrelevant (verify uses the
    emitted one), and whether it emits can only be known by running it -- so
    where the token appears anywhere the tool stays silent on the version."""
    key = id(ad)
    if key in _VERSION_CHECKABLE:
        return _VERSION_CHECKABLE[key]
    token = "engine_version"
    ok = True
    try:
        if token in inspect.getsource(ad["run"]).lower():
            ok = False
    except (OSError, TypeError, KeyError):
        ok = False                       # no readable wrapper: nothing is certain
    for s in ad.get("sources", []) if ok else []:
        try:
            with open(s, encoding="utf-8", errors="replace") as f:
                if token in f.read().lower():      # ENGINE_VERSION too
                    ok = False
                    break
        except OSError:
            ok = False
            break
    _VERSION_CHECKABLE[key] = ok
    return ok


def _prefix_bars(path: str, cut) -> "int | None":
    """Rows a fresh run would record for this input today: the number verify
    would print on the right of `N -> M bars`. Counted in place (no slice)."""
    ext = os.path.splitext(path)[1].lower()
    if ext == ".json":
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        if not _is_funding(data):
            return 0
        return len([x for x in data if isinstance(x, dict) and "t" in x]) if cut is None else len(
            [x for x in data if isinstance(x, dict) and "t" in x and int(x["t"]) < vrun._parse_cut_ts(cut)])
    if ext == ".parquet":
        return None
    if cut is None:
        data_start, boundary = 0, os.path.getsize(path)
    else:
        data_start, boundary, _size = vrun._csv_cut_boundary(path, vrun._parse_cut_ts(cut))
    n, pos, header = 0, 0, data_start > 0
    with open(path, "rb") as f:
        while pos < boundary:
            line = f.readline()
            if not line:
                break
            pos += len(line)
            if line.strip(b"\r\n \t"):
                n += 1
    return n - (1 if header else 0)


def _input_changes(a: dict, status: str) -> list:
    """Per input that no longer hashes to the artifact: the file, the bars it
    recorded, the bars a fresh run would record today, and both hashes."""
    core = a.get("core") or {}
    cut = core.get("cut_ts") or None
    out = []
    if status not in ("data_stale", "data_stale_legacy", "data_unreadable", "data_missing"):
        return out
    for rec in core.get("inputs") or []:
        p = vrun._input_field(rec, "path", 0)
        want = vrun._input_field(rec, "sha256", 1)
        bars = vrun._input_field(rec, "bars", 2)
        if not p:
            continue
        base = os.path.basename(p)
        if not os.path.exists(p):
            out.append({"file": base, "stored_bars": bars, "now_bars": None, "problem": "file missing"})
            continue
        try:
            got = _input_hash(p, cut)
        except Exception as e:  # noqa: BLE001 -- reported, not hidden
            out.append({"file": base, "stored_bars": bars, "now_bars": None,
                        "problem": f"unreadable: {e}"})
            continue
        if got != want:
            try:
                now = _prefix_bars(p, cut)
            except Exception:  # noqa: BLE001 -- reported as unknown, not hidden
                now = None
            out.append({"file": base, "stored_bars": bars, "now_bars": now,
                        "stored_sha": str(want)[:12], "now_sha": got[:12], "cut": cut})
    return out


def _why(a: dict, ad: dict, status: str) -> dict:
    """What moved, in the words verify would use (--data --why only)."""
    core = a.get("core") or {}
    info = {"status": status}
    if status in ("data_stale", "data_stale_legacy", "data_unreadable", "data_missing"):
        info["inputs"] = _input_changes(a, status)
        info["detail"] = "; ".join(
            f"{c['file']}: {c['problem']}" if c.get("problem") else
            f"{c['file']}: {c['stored_bars']} -> {c['now_bars']} bars, "
            f"sha {c['stored_sha']} -> {c['now_sha']}"
            for c in info["inputs"]) or "no input differs"
    elif status == "inputs_relisted":
        stored_p = [vrun._input_field(r, "path", 0) for r in core.get("inputs") or []]
        now_p = _resolved_paths(a, ad)
        stored = [os.path.basename(p) for p in stored_p]
        now = [os.path.basename(p) for p in now_p]
        gone = [b for b in stored if b not in now]
        added = [b for b in now if b not in stored]
        moved = [f"{os.path.basename(x)}: {os.path.dirname(x)} -> {os.path.dirname(y)}"
                 for x, y in zip(stored_p, now_p)
                 if x != y and os.path.basename(x) == os.path.basename(y)]
        parts = []
        if moved:
            parts.append("another file: " + "; ".join(moved))
        if gone:
            parts.append(f"removed {gone}")
        if added:
            parts.append(f"added {added}")
        info.update(stored=stored, now=now, removed=gone, added=added, another_file=moved)
        info["detail"] = "; ".join(parts) or f"same files, another order: stored {stored} -> now {now}"
    elif status == "inputs_unresolvable":
        try:
            _resolved_paths(a, ad)
            info["detail"] = "resolves now"
        except Exception as e:  # noqa: BLE001 -- reported, not hidden
            info["detail"] = f"{type(e).__name__}: {e}"
    elif status == "version_drift":
        info["detail"] = (f"engine_version {core.get('engine_version')} -> adapter declares "
                          f"{ad.get('version')}")
    else:
        info["detail"] = ""
    return info


def _hash_stage_status(a: dict, ad: dict) -> str:
    """For an engine-exact artifact: every hash stage `cmd_verify` compares
    without running the engine, in its order."""
    global _ENV_HASH
    core = a.get("core") or {}
    if core.get("env_sha256"):
        if _ENV_HASH is None:
            _ENV_HASH = vrun._env_sha256()
        if core["env_sha256"] != _ENV_HASH:
            return "env_drift"
    if core.get("ledger_sha256") and core["ledger_sha256"] != vrun._ledger_sha256():
        return "ledger_drift"
    if _version_checkable(ad) and core.get("engine_version") != ad.get("version"):
        return "version_drift"
    if core.get("policy_version") == "3":
        import gates_v3 as _GV3
        if core.get("policy_hash") != _GV3.policy_hash_v3():
            return "policy_drift"
    cut = core.get("cut_ts") or None
    stored = [vrun._input_field(i, "path", 0) for i in (core.get("inputs") or [])]
    try:
        resolved = _resolved_paths(a, ad)
    except FileNotFoundError:
        return "data_missing"
    except Exception:                      # noqa: BLE001 -- classified, not hidden
        return "inputs_unresolvable"
    if resolved != stored:
        return "inputs_relisted"
    for rec in (core.get("inputs") or []):
        p, want = vrun._input_field(rec, "path", 0), vrun._input_field(rec, "sha256", 1)
        if not p or not want:
            continue
        if not os.path.exists(p):
            return "data_missing"
        try:
            got = _input_hash(p, cut)
        except Exception:                  # noqa: BLE001 -- classified, not hidden
            return "data_unreadable"
        if got != want:
            return "data_stale_legacy" if cut is None else "data_stale"
    return "hash_exact"


def _input_pairs(a: dict) -> list:
    """(path, cut) for every input of an engine-exact artifact: the pre-hash
    work list of the --data sweep."""
    core = a.get("core") or {}
    cut = core.get("cut_ts") or None
    out = []
    for rec in (core.get("inputs") or []):
        p = vrun._input_field(rec, "path", 0)
        if p and os.path.exists(p):
            out.append((p, cut))
    return out


def _load(path: str):
    rid = os.path.basename(path)[:-5]
    try:
        with open(path, encoding="utf-8") as f:
            a = json.load(f)
    except (ValueError, OSError):
        return rid, None
    if not isinstance(a, dict):
        return rid, None
    return rid, a


def classify(path: str, cur: dict, check_data: bool = False, a: dict | None = None) -> tuple:
    """(run_id, strategy, status) for one stored file. With check_data an
    engine-exact artifact is further split by the hash stages of
    `_hash_stage_status`. `a` is the already-parsed document, if the caller
    has it."""
    rid, a = (_load(path) if a is None else (os.path.basename(path)[:-5], a))
    if a is None:
        return rid, None, "unparseable"
    strat = a.get("strategy")
    core = a.get("core") or {}
    bound = hashlib.sha256(json.dumps(core, sort_keys=True, separators=(",", ":")).encode()).hexdigest()[:16]
    if strat not in cur:
        return rid, strat, "unregistered"
    if bound != a.get("run_id"):
        return rid, strat, "binding_broken"
    if bound != rid:
        # the core is honest; only the FILE NAME is not the id (a snapshot
        # renamed on purpose, e.g. <id>.COLLIDED-cardid.json). Not loadable
        # by id, not a tampering signal.
        return rid, strat, "snapshot_renamed"
    c = cur[strat]
    if c["sha"] is None:
        return rid, strat, "orphaned"
    if core.get("engine_sha256") == c["sha"]:
        return rid, strat, (_hash_stage_status(a, c["adapter"]) if check_data else "engine_exact")
    hashed_then = (a.get("provenance") or {}).get("engine_files")
    if hashed_then is None or sorted(hashed_then) != c["files"]:
        return rid, strat, "engine_drift_sources"
    return rid, strat, "engine_drift_code"


WHY_STATUSES = ("data_stale", "data_stale_legacy", "data_missing", "data_unreadable",
                "inputs_relisted", "inputs_unresolvable", "env_drift", "ledger_drift",
                "policy_drift", "version_drift")


def _sweep(paths: list, cur: dict, check_data: bool, why: bool = False):
    """Classify every file in `paths`; with check_data the engine-exact ones
    have their data hashed first (one pass per file, not one per artifact).
    Returns (rows, notes); notes[run_id] says WHAT moved (--why)."""
    rows, exact, jobs, notes = [], [], [], {}
    for p in paths:
        rid, a = _load(p)
        if a is None:
            rows.append((rid, None, "unparseable"))
            continue
        row = classify(p, cur, False, a)
        if check_data and row[2] == "engine_exact":
            exact.append((p, len(rows)))
            jobs.extend(_input_pairs(a))
        rows.append(row)
    if not check_data:
        return rows, notes
    _prefill_all(jobs)
    for p, i in exact:
        rid, a = _load(p)
        if a is None:
            continue
        row = classify(p, cur, True, a)
        rows[i] = row
        if why and row[2] in WHY_STATUSES:
            notes[rid] = _why(a, cur[row[1]]["adapter"], row[2])
    return rows, notes


def _safe_read(repo_file: str) -> str:
    """A report is only ever read from inside this repository. A relative path
    is resolved against the repository ROOT (not the caller's working
    directory), so the tool behaves the same from any directory."""
    root = os.path.realpath(vrun.ROOT)
    target = os.path.realpath(repo_file if os.path.isabs(repo_file)
                              else os.path.join(root, repo_file))
    if os.path.commonpath([target, root]) != root:
        raise SystemExit(f"refusing to read outside the repository root: {repo_file}")
    with open(target, encoding="utf-8") as f:
        return f.read()


def _work_note() -> str:
    if not _WORK["files"]:
        return ""
    return (f"data hashed: {_WORK['files']} files, {_WORK['bytes'] / 1e9:.2f} GB, "
            f"{_WORK['seconds']:.0f} s")


def _row_json(r: tuple, notes: dict) -> dict:
    out = {"run_id": r[0], "strategy": r[1], "status": r[2]}
    if r[0] in notes:
        out["why"] = notes[r[0]]
    return out


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--json", action="store_true", help="machine-readable result on stdout")
    ap.add_argument("--min", type=int, default=20, help="list strategies with at least this many artifacts")
    ap.add_argument("--report", help="classify every run_id cited in this repo-relative file")
    ap.add_argument("--reports", action="store_true",
                    help="classify the run_ids cited by every results/*.md and by the root "
                         "documents: which published files rest on artifacts that are no "
                         "longer re-derivable from disk today")
    ap.add_argument("--data", action="store_true",
                    help="also recompute the hash of every input under the artifact's own cut, "
                         "and the other hash stages verify compares (reads the data files, "
                         "runs nothing)")
    ap.add_argument("--why", action="store_true",
                    help="with --data: say WHAT moved for every artifact that is not "
                         "hash_exact (the input file, its bars then and now, both hashes)")
    args = ap.parse_args(argv)
    cur = _current_engines()
    data, why = (args.data or args.why), args.why

    if args.reports:
        docs = sorted(glob.glob(os.path.join(vrun.ROOT, "results", "*.md")))
        docs += [os.path.join(vrun.ROOT, n) for n in ("AGENTS.md", "STATUS.md", "GATES_AND_RULES.md",
                                                      "VALIDATION_PROTOCOL.md", "README.md")
                 if os.path.exists(os.path.join(vrun.ROOT, n))]
        cited_of = {}
        for f in docs:
            c = sorted(set(m.lower() for m in RUN_ID_RE.findall(_safe_read(f))), reverse=True)
            if c:
                cited_of[f] = c
        present = sorted({m for c in cited_of.values() for m in c
                          if os.path.exists(vrun.artifact_path(m))})
        swept, _notes = _sweep([vrun.artifact_path(m) for m in present], cur, data, False)
        status_of = {row[0]: row[2] for row in swept}
        table = []
        for f, c in cited_of.items():
            t = Counter(status_of.get(m, "no_file") for m in c)
            table.append({"file": os.path.relpath(f, vrun.ROOT).replace(os.sep, "/"),
                          "cited": len(c), "tally": {k: t[k] for k in ORDER + ("no_file",) if t.get(k)},
                          "clean": all(k in GOOD for k in t)})
        clean = [r for r in table if r["clean"]]
        if args.json:
            print(json.dumps({"data_check": data, "documents": len(table), "clean": len(clean),
                              "work": dict(_WORK), "reports": table}, indent=2))
            return 0
        print(f"documents that cite at least one run_id: {len(table)}   "
              f"data check: {'on' if data else 'off'}")
        print(f"  every cited artifact re-derivable by hash : {len(clean)}")
        print(f"  at least one cited artifact NOT re-derivable today: {len(table) - len(clean)}")
        if _WORK["files"]:
            print(f"  ({_work_note()})")
        print(f"\n  {'file':<58}{'cited':>6}{'ok':>5}  not re-derivable")
        for r in sorted(table, key=lambda r: (r["clean"], r["file"])):
            bad = "  ".join(f"{k}={v}" for k, v in r["tally"].items() if k not in GOOD and k != "no_file")
            ok = sum(r["tally"].get(k, 0) for k in GOOD)
            print(f"  {r['file']:<58}{r['cited']:>6}{ok:>5}  {bad if bad else '-'}")
        print("\nengine_exact is necessary, not sufficient; hash_exact still is not `verify OK`:\n"
              "only `vrun verify` re-runs the engine.")
        return 0

    if args.report:
        cited = sorted(set(m.lower() for m in RUN_ID_RE.findall(_safe_read(args.report))), reverse=True)
        present = [m for m in cited if os.path.exists(vrun.artifact_path(m))]
        swept, notes = _sweep([vrun.artifact_path(m) for m in present], cur, data, why)
        got = {row[0]: row for row in swept}
        rows = [got.get(m, (m, None, "no_file")) for m in cited]
        tally = Counter(r[2] for r in rows)
        if args.json:
            print(json.dumps({"report": args.report, "data_check": data, "tally": tally,
                              "work": dict(_WORK),
                              "rows": [_row_json(r, notes) for r in rows]}, indent=2))
            return 0
        print(f"report: {args.report}   data check: {'on' if data else 'off'}")
        print(f"16-hex tokens cited: {len(cited)}")
        for k in tally:
            print(f"  {k:<22}{tally[k]:>6}")
        if _WORK["files"]:
            print(f"  ({_work_note()})")
        for rid, strat, st in sorted((r for r in rows if r[2] == "no_file"), reverse=True):
            print(f"  {st:<22}{rid}  (no file under that id: a sha prefix of something else, "
                  "or an artifact that is gone)")
        bad = [r for r in rows if r[2] not in GOOD]
        for rid, strat, st in sorted(bad, key=lambda r: (r[2], r[0]), reverse=True):
            print(f"  {st:<22}{rid}  {strat or '-'}")
            if rid in notes:
                print(f"  {' ' * 22}{notes[rid]['detail']}")
        print("\nengine_exact is necessary, not sufficient; hash_exact still is not `verify OK`:\n"
              "only `vrun verify` re-runs the engine.")
        return 0 if not bad else 2

    files = sorted(os.path.join(vrun.RUNS, f) for f in os.listdir(vrun.RUNS) if f.endswith(".json"))
    rows, notes = _sweep(files, cur, data, why)
    tally, by = Counter(), defaultdict(Counter)
    for _rid, strat, st in rows:
        tally[st] += 1
        by[strat or "-"][st] += 1
    debris = sorted(f for f in os.listdir(vrun.RUNS) if f.startswith(".tmp_"))
    total = len(files)
    if args.json:
        print(json.dumps({"artifacts": total, "data_check": data, "tally": tally,
                          "work": dict(_WORK),
                          "by_strategy": {k: dict(v) for k, v in sorted(by.items())},
                          "temp_debris": debris,
                          "rows": [_row_json(r, notes) for r in rows]}, indent=2))
        return 0
    print(f"artifacts in results/runs: {total}   temp debris files: {len(debris)}")
    for k in ORDER:
        n = tally.get(k, 0)
        print(f"  {k:<22}{n:>6}  {n / total if total else 0:6.1%}")
    if _WORK["files"]:
        print(f"\n{_work_note()}")
    print("\nper strategy (only the statuses it has):")
    for strat, c in sorted(by.items(), key=lambda kv: -sum(kv[1].values())):
        if sum(c.values()) >= args.min:
            cells = "  ".join(f"{k}={c[k]}" for k in ORDER if c.get(k))
            print(f"  {strat:<18}{sum(c.values()):>6}  {cells}")
    if why:
        print("\nwhy -- the inputs that no longer hash to what their artifact recorded:")
        agg = defaultdict(Counter)
        for info in notes.values():
            for c in info.get("inputs", []):
                key = f"{c['stored_bars']} -> {c['now_bars']} bars" if not c.get("problem") else c["problem"]
                agg[(info["status"], c["file"])][key] += 1
        for (st, f), ctr in sorted(agg.items(), key=lambda kv: (-sum(kv[1].values()), kv[0])):
            top, _n = ctr.most_common(1)[0]
            print(f"  {st:<20}{f:<30}{sum(ctr.values()):>5} artifacts   most common: {top}"
                  + ("" if len(ctr) == 1 else f"   ({len(ctr)} distinct changes)"))
        print("\n  per artifact (data_stale_legacy is only aggregated above):")
        for rid, strat, st in sorted(rows, key=lambda r: (r[2], r[0])):
            if rid in notes and st != "data_stale_legacy":
                print(f"  {st:<20}{rid}  {strat:<12} {notes[rid]['detail']}")
    print("\nengine_exact is necessary, not sufficient; hash_exact still is not `verify OK`:\n"
          "only `vrun verify` re-runs the engine.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
