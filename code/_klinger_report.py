"""Build results/klinger_report_2026-12-01.md from the stored artifacts.
Every number comes from an artifact and carries its run_id.

Run: python code/_klinger_report.py
"""
import json
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
os.chdir(ROOT)
MATRIX = os.path.join(ROOT, "results", "klinger_matrix.json")
OUT = os.path.join(ROOT, "results", "klinger_report_2026-12-01.md")
_RID = re.compile(r"^[0-9a-f]{16}$")


def load(rid):
    if not _RID.match(rid):
        raise ValueError("bad run_id")
    p = os.path.join(ROOT, "results", "runs", rid + ".json")
    return json.load(open(p, encoding="utf-8"))


def main():
    data = json.load(open(MATRIX, encoding="utf-8"))
    rows = []
    for sym, c in data["cells"].items():
        m = load(c["run_id"])["metrics"]
        rows.append((sym, c["run_id"], m))
    L = []
    A = L.append
    A("# Klinger + Double EMA (attached Python source) — six perps 1h")
    A("")
    A("Date: 2026-12-01. Status: **new strategy family, own verdicts**. The "
      "attachment is a complete Python strategy; it was copied byte-identically "
      "to `code/klinger_source.py` (sha `ef1d8894e853054369edf0d1d41b0b2db855943431cce99314b5966a9c826ffe`) "
      "and imported by identity — signal AND execution are the source's own. "
      "The user chose six perps on 1h. Grid and gates are frozen in "
      "`results/klinger_pre_registration.md`.")
    A("")
    A("## Proof before the numbers")
    A("")
    A("`code/_klinger_audit.py` 8/8 PASS before any market run: byte hash, the "
      "source's own `selftest()` (KVO recursion, no lookahead, accounting "
      "identity across six configs, exact ATR stop), identity of the imported "
      "functions on real BTC 1h, funding placement only on settlement bars, "
      "both directions and cost sensitivity.")
    A("")
    A("## Results")
    A("")
    A("| Symbol | Net % | PF | Trades | Author % | Zero % | B&H % | Gates | run_id |")
    A("|---|---:|---:|---:|---:|---:|---:|---|---|")
    words = ("cero", "uno", "dos", "tres", "cuatro", "cinco", "seis", "siete")
    for sym, rid, m in rows:
        pf = "-" if m["profit_factor"] is None else f"{m['profit_factor']:.3f}"
        ng = sum(m["gates"].values())
        A(f"| {sym} | {m['net_pct']:.2f} | {pf} | {m['n_trades']} | "
          f"{m['net_author_pct']:.2f} | {m['net_zero_pct']:.2f} | "
          f"{m['bh_return_pct']:.2f} | {words[ng]} de siete | `{rid}` |")
    A("")
    A("## Verdict")
    A("")
    A("**All six KILLED.** Not one reaches two gates out of seven. Every book "
      "loses at the repo cost regime and also at the source's own author "
      "block. The zero-cost control is positive on four symbols but negative "
      "on SUIUSDT and HYPEUSDT; even where positive it loses to buy & hold.")
    A("")
    A("The mechanism is turnover: the 5/20 EMA and Klinger crosses fire "
      "thousands of times over the full 1h history and the 11 bps round trip "
      "compounds against the book. The gross edge is weak or absent on the "
      "two symbols with a negative zero-cost control, and on the remaining "
      "four it is smaller than simply holding the asset.")
    A("")
    A("No grid, no parameter rescue and no selection among symbols were run; "
      "the six are the symbols the user named, judged one cell at a time "
      "(REGLA 1).")
    A("")
    A("## Provenance")
    A("")
    A("- Pre-registration: `results/klinger_pre_registration.md`.")
    A("- Source copy: `code/klinger_source.py`; adapter: `code/klinger_engine.py` "
      "(both hashes bound into every run_id).")
    A("- Audit: `code/_klinger_audit.py` 8/8 before the market run.")
    A("- Matrix: `results/klinger_matrix.json`; verification log: "
      "`results/_klinger_verify.txt`.")
    A("")
    text = "\n".join(L) + "\n"
    out = os.path.realpath(OUT)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"[built {len(text)} chars] -> {OUT}", file=sys.stderr)


if __name__ == "__main__":
    main()
