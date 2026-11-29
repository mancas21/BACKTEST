#!/usr/bin/env python
"""doc_lint.py -- prove that documentation does not point at dead code.

Born from the 2026-11-29 audit: the README quickstart used `--strategy sax`
after its engine was deleted, `RUNBOOK.md` cited fetchers no longer on disk,
and a stray CJK token survived an LLM edit in BACKTEST_ROADMAP.md. A repo whose
whole contract is "no number without an artifact" cannot also ship commands
that cannot be run.

Checks (fail closed):
  1. every `--strategy <key>` in current docs names a key in `vrun.ADAPTERS`;
  2. every `code/<file>.py` path in current docs exists (RUNBOOK.md is exempt:
     its VPS section is explicitly marked historical/retired);
  3. no CJK characters (LLM editing artifact);
  4. no claim that the retired VPS paper books are still alive.

Usage:  python code/doc_lint.py [--root <repo>]
Exit:   0 PASS / 1 FAIL
"""
from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
import vrun  # noqa: E402  (ADAPTERS is the authority on strategy keys)

# Documents of record. STATUS.md is an append-only verdict history and older
# pre-registration files are frozen snapshots: they quote commands that were
# true when written, so they are not lint targets. RUNBOOK.md is explicitly
# marked historical/retired and is exempt from the file-existence check.
CURRENT_DOCS = (
    "README.md",
    "AGENTS.md",
    "GATES_AND_RULES.md",
    "VALIDATION_PROTOCOL.md",
    "BACKTEST_ROADMAP.md",
    "RUNBOOK.md",
    "code/MAP.md",
    "results/REPORTS.md",
    "results/gate_calibration_report.md",
    "results/auditfix6_report_2026-11-22.md",
)
EXEMPT_FILE_CHECK = {"RUNBOOK.md"}
RETIRED_CLAIM = re.compile(
    r"(neutral paper book|book paper neutral).{0,80}(runs on a VPS|corre en un VPS)",
    re.I | re.S,
)
CJK = re.compile(r"[\u4e00-\u9fff]")
STRAT = re.compile(r"--strategy\s+([a-z][A-Za-z0-9_]*)")  # lowercase real keys only
CODEPY = re.compile(r"code[\\/]+([A-Za-z0-9_]+(?:/[A-Za-z0-9_]+)*\.py)")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--root", default=str(ROOT))
    args = ap.parse_args()
    root = Path(args.root).resolve()

    errors: list[str] = []
    checked = 0

    for name in CURRENT_DOCS:
        doc = root / name
        if not doc.exists():
            errors.append(f"{name}: named as a doc of record but missing")
            continue
        checked += 1
        text = doc.read_text(encoding="utf-8", errors="replace")
        rel = name

        for i, line in enumerate(text.splitlines(), 1):
            if CJK.search(line):
                errors.append(f"{rel}:{i}: CJK token (LLM editing artifact)")

        if RETIRED_CLAIM.search(text):
            errors.append(f"{rel}: claims a retired VPS paper book is alive")

        for key in STRAT.findall(text):
            if key not in vrun.ADAPTERS:
                errors.append(f"{rel}: --strategy {key} is not in vrun.ADAPTERS")

        if rel not in EXEMPT_FILE_CHECK:
            for rel_py in CODEPY.findall(text):
                # some tools live at the repo root (_show_holdout.py), most in code/
                if not (root / "code" / rel_py).exists() and not (root / rel_py).exists():
                    errors.append(f"{rel}: code/{rel_py} does not exist")

    if errors:
        print(f"DOC-LINT: FAIL ({len(errors)} problem(s) in {checked} docs)")
        for e in errors[:60]:
            print("  -", e)
        if len(errors) > 60:
            print(f"  ... and {len(errors) - 60} more")
        return 1
    print(f"DOC-LINT: PASS — {checked} docs, strategy keys and code paths resolve")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
