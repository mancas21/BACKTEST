#!/usr/bin/env python3
"""
_sources_closure_audit.py -- does every run_id bind every repo file its engine imports?

REGLA 0: "if the engine ... changes, the id changes". `core.engine_sha256` hashes
the adapter's DECLARED `sources` list and nothing else (vrun.make_artifact). A
declared source that imports a repo module which is NOT declared is an UNBOUND
dependency: an edit to that module changes the artifact's numbers while the
run_id stays the same, and `verify` re-runs the edited code and still calls the
result identical.

What this does: the static import closure of every adapter's sources (ast:
`import X`, `from X import Y`, relative imports), resolved against the importing
file's directory first and then the code/ root. Files under code/ only.

What it does NOT do: follow dynamic loads that are not literal paths (a module
loaded through a variable, or a data file opened by a computed name).

Read-only: prints to stdout, writes nothing.

Exit code 0 = no unbound dependency outside the exempt classes, 1 = findings.

Usage:
    python code/_sources_closure_audit.py            # findings only
    python code/_sources_closure_audit.py --all      # list clean adapters too
    python code/_sources_closure_audit.py --json     # machine-readable on stdout
"""
from __future__ import annotations

import argparse
import ast
import json
import os
import sys
from collections import Counter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vrun  # noqa: E402

CODE = os.path.realpath(vrun.CODE)

# Files an engine may import whose binding is handled by another mechanism.
#   harness  : vrun.py records provenance.harness_sha256 (not in core, by the
#              original design, so a harness fix does not invalidate artifacts)
#   gate-lib : a saved gates block is CACHE, recomputed on read; the v3 policy
#              is bound through core.policy_hash
EXEMPT_CLASSES = {
    "harness": {"vrun"},
    "gate-lib": {"_gates_v2", "gates_v3", "gate2"},
}
_ALL_EXEMPT = set().union(*EXEMPT_CLASSES.values())


def _norm(p: str) -> str:
    return os.path.normcase(os.path.realpath(p))


def _is_code_file(p: str) -> bool:
    """True only for an existing regular file located INSIDE code/ (realpath)."""
    return _norm(p).startswith(_norm(CODE) + os.sep) and os.path.isfile(p)


def _resolve(module: str, cur_file: str, level: int) -> list:
    """Candidate repo files for one imported name (empty when it is not ours).

    Module names come from the AST, so every dot-part must be a plain Python
    identifier: separators and `..` can never reach the filesystem.
    """
    parts = module.split(".") if module else []
    if not all(p.isidentifier() for p in parts):
        return []
    if level:
        d = os.path.dirname(os.path.abspath(cur_file))
        for _ in range(level - 1):
            d = os.path.dirname(d)
        search_dirs = [d]
    else:
        search_dirs = [CODE]
    cands = []
    for sd in search_dirs:
        chain = os.path.join(sd, *parts) if parts else sd
        cands.append(chain + ".py")
        cands.append(os.path.join(chain, "__init__.py"))
    return [c for c in cands if _is_code_file(c)]


def _imports(cur_file: str) -> list:
    """(module, level) pairs imported by one file."""
    try:
        with open(cur_file, "rb") as f:
            tree = ast.parse(f.read(), filename=cur_file)
    except (SyntaxError, ValueError, OSError):
        return []
    out = []
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                # `import a.b.c` executes every package __init__ on the way
                parts = a.name.split(".")
                for i in range(1, len(parts) + 1):
                    out.append((".".join(parts[:i]), 0))
        elif isinstance(n, ast.ImportFrom):
            if n.module is None and not n.level:
                continue
            out.append((n.module or "", n.level))
            # `from pkg import mod` may import the SUBMODULE pkg/mod.py
            for a in n.names:
                out.append((f"{n.module}.{a.name}" if n.module else a.name, n.level))
    return out


def _closure(sources: list) -> dict:
    """Repo files reached from `sources` through imports: {file: [importers]}."""
    reached: dict = {}
    stack = []
    for s in sources:
        if s.endswith(".py") and _is_code_file(s):
            reached.setdefault(_norm(s), [])
            stack.append(s)
    while stack:
        f = stack.pop()
        for module, level in _imports(f):
            for cand in _resolve(module, f, level):
                k = _norm(cand)
                if k not in reached:
                    reached[k] = []
                    stack.append(cand)
                if _norm(f) not in reached[k]:
                    reached[k].append(_norm(f))
    return reached


def audit() -> list:
    rows = []
    for key, a in sorted(vrun.ADAPTERS.items()):
        srcs = [_norm(s) for s in a["sources"]]
        declared = set(srcs)
        missing = sorted(os.path.basename(s) for s in a["sources"] if not os.path.exists(s))
        reached = _closure(a["sources"])
        undeclared = {}
        for f, importers in reached.items():
            if f in declared:
                continue
            name = os.path.basename(f)[:-3]
            rel = os.path.relpath(f, vrun.ROOT).replace(os.sep, "/")
            by = sorted({os.path.basename(i) for i in importers})
            undeclared[name] = {"file": rel, "imported_by": by}
        rows.append({"adapter": key, "n_sources": len(srcs),
                     "missing_on_disk": missing, "undeclared": undeclared})
    return rows


def main(argv=None) -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--all", action="store_true", help="list clean adapters too")
    ap.add_argument("--json", action="store_true", help="machine-readable result on stdout")
    args = ap.parse_args(argv)
    rows = audit()

    if args.json:
        print(json.dumps(rows, indent=2, sort_keys=True))
        return 0

    exempt_hits = Counter()
    real = {}
    for r in rows:
        for name in r["undeclared"]:
            if name in _ALL_EXEMPT:
                exempt_hits[name] += 1
        rest = {k: v for k, v in r["undeclared"].items() if k not in _ALL_EXEMPT}
        if rest or r["missing_on_disk"]:
            real[r["adapter"]] = (rest, r["missing_on_disk"])

    print(f"adapters audited: {len(rows)}")
    print(f"adapters with UNBOUND repo imports (outside exempt classes): {len(real)}")
    print(f"exempt-class hits (bound elsewhere, not counted): {dict(sorted(exempt_hits.items()))}")
    for key, (rest, miss) in sorted(real.items()):
        if miss:
            print(f"  {key:<14} MISSING ON DISK: {miss}")
        for info in rest.values():
            print(f"  {key:<14} unbound: {info['file']}  <- {', '.join(info['imported_by'])}")
    if args.all:
        clean = [r["adapter"] for r in rows if r["adapter"] not in real]
        print(f"\nclean adapters ({len(clean)}): {clean}")
    freq = Counter(k for rest, _ in real.values() for k in rest)
    where = {k: v["file"] for rest, _ in real.values() for k, v in rest.items()}
    if freq:
        print("\nmost frequently unbound modules:")
        for m, k in freq.most_common(25):
            print(f"  {k:>3}  {m}  ({where[m]})")
    return 1 if real else 0


if __name__ == "__main__":
    sys.exit(main())
