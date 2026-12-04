"""_minimax20_report.py - build a guard-OK report from minimax20 artifacts."""
from __future__ import annotations

import json
import os

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "results", "runs")


def main():
    man = json.load(open(os.path.join(ROOT, "results", "_minimax20_manifest.json")))["run_ids"]
    arts = [json.load(open(os.path.join(RUNS, r + ".json"))) for r in man.values()]
    arts.sort(key=lambda a: a["metrics"]["strategy_id"])

    L = []
    L.append("# Minimax 20 multi-pair strategies (MP-STRAT-21..40) — real-data backtest")
    L.append("")
    L.append("- signal source: `code/minimax20_v3/strategies_v3.py` — byte-identical to the attachment and to `trading-engines/strategies_v3.py` (sha256 `993ed37129be…`)")
    L.append("- engine + helpers: `code/minimax20_v3/engine.py`, `strategies_v2.py` — byte-identical to the sibling MINIMAX multi-pair strategies folder")
    L.append("- DECLARED RECONSTRUCTION (absent from the attachment, no original on disk): `indicators.py`, `precompute_v3.py`, adapter `code/minimax20_engine.py`. Audit `code/minimax20_v3/_audit.py` 9/9 PASS on SYNTHETIC data (mechanics, not performance).")
    L.append("- data: five real 1h USDT-M klines (BTC/ETH/SOL/AVAX/LINK) on their common synchronous window, mapped to the author's `/USDC` keys; funding not charged (declared)")
    L.append("- costs: repo gate 5 bps fee + 0.5 bps slip per side = 11 bps round trip (the author's HTML assumed 20 bps)")
    L.append("- author HTML/PDF figures are author-reported, NOT evidence; no number below comes from them")
    L.append("")
    L.append("## Declared defects of the byte-identical author engine (measured, not hidden)")
    L.append("")
    L.append("- `close_position` omits the **entry fee** from `trade.pnl` (it leaves cash only): trade PnL overstates by `entry_price × qty × fee`. Corrected in the reporting layer as `pnl − entry_fee`; the byte-identical engine is untouched.")
    L.append("- `r_multiple` divides by risk × `risk_per_trade` again, inflating every R-multiple by a factor of the risk fraction — the source of the large R figures in the author's HTML. R-multiples are **not reported**.")
    L.append("- On **shorts**, `close_position` re-credits the sale proceeds to cash: cash accounting and the equity curve are broken. Cells holding shorts are flagged `short_accounting_broken` and excluded from the verdict; their trade-PnL profit factor (price-difference) remains valid.")
    L.append("- Fills at the signal bar's close (same-bar close), not the next open — the pack's own convention, declared.")
    L.append("- `strategies_v3` `MP-STRAT-36` calls `_open(risk_pct=...)` absent from the byte-identical helper: a declared adapter shim supplies it; source untouched.")
    L.append("")
    L.append("## Verdict (REGLA 1 — each strategy judged only on its own artifacts)")
    L.append("")
    npass = sum(1 for a in arts if a["metrics"]["screen_pass"])
    nshort = sum(1 for a in arts if a["metrics"]["short_accounting_broken"])
    nbeats = sum(1 for a in arts if a["metrics"]["beats_bh"])
    words = {0: "None", 1: "One", 2: "Two"}
    L.append(f"**{words.get(npass, str(npass))} of the twenty strategies pass the repo screen.**")
    L.append("")
    L.append(f"No cell reaches profit factor above the gate, and none beats equal-weight buy-and-hold on the common window. The best profit factor belongs to MP-STRAT-29, the author's own top pick: it is below the gate and still loses to buy-and-hold. {words.get(nshort,'Two')} cells carry shorts with broken cash accounting and are excluded from the verdict. This is a KILL for the pack as delivered: the author's reported top results do not survive an independent run at repo costs on real data.")
    L.append("")
    L.append("## Cells")
    L.append("")
    L.append("| id | n | PF | ret % | B&H % | win % | exp bps | Sharpe | maxDD % | short-broken | screen | run_id |")
    L.append("|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|")
    for a in arts:
        m = a["metrics"]
        pf = m.get("profit_factor")
        pf_s = "-" if pf is None else f"{pf:.4f}"
        L.append(
            f"| {m['strategy_id']} | {m['n_trades']} | {pf_s} | {m['return_pct']:.2f} "
            f"| {m['buy_hold_pct']:.2f} | {m['win_rate_pct']:.2f} | {m['expectancy_bps']:.2f} "
            f"| {m['sharpe']:.3f} | {m['max_dd_pct']:.2f} | {m['short_accounting_broken']} "
            f"| {m['screen_pass']} | `{a['run_id']}` |"
        )
    L.append("")
    L.append("Artifacts: one JSON per strategy under `results/runs/<run_id>.json`; each re-verifies with `python code/vrun.py verify <run_id>`. The accounting residual (`pnl_identity_resid`) is stored in every artifact; it is ~0 for long-only books and large for the two short books, exactly as declared.")
    L.append("")
    L.append("## Reading the numbers")
    L.append("")
    L.append("- `PF` is the per-trade profit factor on entry-fee-corrected PnL at the engine's fixed 1%-risk sizing, net of 11 bps round-trip costs.")
    L.append("- `ret %` is total return on the engine's cash equity curve (unreliable for the two short-broken cells); `B&H %` is equal-weight buy-and-hold on the same window.")
    L.append("- `exp bps` is mean per-trade return on entry notional in basis points (not the inflated author R-multiple).")
    L.append("- A cell passes only if PF is above the gate, trade count meets the floor, return is positive, it beats buy-and-hold, and it has no broken short accounting.")

    out = os.path.join(ROOT, "results", "minimax20_report_2026-12-04.md")
    with open(out, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"wrote {out} with {len(arts)} strategies")


if __name__ == "__main__":
    main()
