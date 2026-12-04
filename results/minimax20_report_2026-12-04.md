# Minimax 20 multi-pair strategies (MP-STRAT-21..40) — real-data backtest

- signal source: `code/minimax20_v3/strategies_v3.py` — byte-identical to the attachment and to `trading-engines/strategies_v3.py` (sha256 `993ed37129be…`)
- engine + helpers: `code/minimax20_v3/engine.py`, `strategies_v2.py` — byte-identical to the sibling MINIMAX multi-pair strategies folder
- DECLARED RECONSTRUCTION (absent from the attachment, no original on disk): `indicators.py`, `precompute_v3.py`, adapter `code/minimax20_engine.py`. Audit `code/minimax20_v3/_audit.py` 9/9 PASS on SYNTHETIC data (mechanics, not performance).
- data: five real 1h USDT-M klines (BTC/ETH/SOL/AVAX/LINK) on their common synchronous window, mapped to the author's `/USDC` keys; funding not charged (declared)
- costs: repo gate 5 bps fee + 0.5 bps slip per side = 11 bps round trip (the author's HTML assumed 20 bps)
- author HTML/PDF figures are author-reported, NOT evidence; no number below comes from them

## Declared defects of the byte-identical author engine (measured, not hidden)

- `close_position` omits the **entry fee** from `trade.pnl` (it leaves cash only): trade PnL overstates by `entry_price × qty × fee`. Corrected in the reporting layer as `pnl − entry_fee`; the byte-identical engine is untouched.
- `r_multiple` divides by risk × `risk_per_trade` again, inflating every R-multiple by a factor of the risk fraction — the source of the large R figures in the author's HTML. R-multiples are **not reported**.
- On **shorts**, `close_position` re-credits the sale proceeds to cash: cash accounting and the equity curve are broken. Cells holding shorts are flagged `short_accounting_broken` and excluded from the verdict; their trade-PnL profit factor (price-difference) remains valid.
- Fills at the signal bar's close (same-bar close), not the next open — the pack's own convention, declared.
- `strategies_v3` `MP-STRAT-36` calls `_open(risk_pct=...)` absent from the byte-identical helper: a declared adapter shim supplies it; source untouched.

## Verdict (REGLA 1 — each strategy judged only on its own artifacts)

**None of the twenty strategies pass the repo screen.**

No cell reaches profit factor above the gate, and none beats equal-weight buy-and-hold on the common window. The best profit factor belongs to MP-STRAT-29, the author's own top pick: it is below the gate and still loses to buy-and-hold. Two cells carry shorts with broken cash accounting and are excluded from the verdict. This is a KILL for the pack as delivered: the author's reported top results do not survive an independent run at repo costs on real data.

## Cells

| id | n | PF | ret % | B&H % | win % | exp bps | Sharpe | maxDD % | short-broken | screen | run_id |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---|---|---|
| MP-STRAT-21 | 14916 | 0.7479 | -100.00 | 925.98 | 31.45 | -48.80 | -3.922 | -100.00 | False | False | `07a2ac70a501915c` |
| MP-STRAT-22 | 12260 | 0.6507 | -100.00 | 925.98 | 25.33 | -34.64 | -5.897 | -100.00 | False | False | `25afe9a12bc2398b` |
| MP-STRAT-23 | 7936 | 0.6213 | -100.00 | 925.98 | 32.76 | -47.63 | -4.212 | -100.00 | False | False | `e5e82b0940816e42` |
| MP-STRAT-24 | 869 | 0.6951 | -62.10 | 925.98 | 36.59 | -36.50 | -0.901 | -68.49 | False | False | `ddd32c82043831e3` |
| MP-STRAT-25 | 7410 | 0.6783 | -100.00 | 925.98 | 32.62 | -50.39 | -3.931 | -100.00 | False | False | `39722b250998270a` |
| MP-STRAT-26 | 1591 | 0.5436 | -73.41 | 925.98 | 34.38 | -55.72 | -0.952 | -73.86 | True | False | `79770dd58abda564` |
| MP-STRAT-27 | 11576 | 0.8161 | -100.00 | 925.98 | 48.10 | -29.84 | -3.545 | -100.00 | False | False | `038f236a48e250ca` |
| MP-STRAT-28 | 3193 | 0.6318 | -99.57 | 925.98 | 30.32 | -48.33 | -2.318 | -99.60 | False | False | `e45572318166fdf3` |
| MP-STRAT-29 | 1918 | 1.1156 | 540.98 | 925.98 | 32.85 | 49.51 | 0.878 | -41.72 | False | False | `9765f573f1f7da00` |
| MP-STRAT-30 | 1932 | 0.6573 | -74.76 | 925.98 | 36.34 | -55.95 | -0.880 | -76.54 | True | False | `1f6ce6623a49e47f` |
| MP-STRAT-31 | 3562 | 0.8921 | -95.77 | 925.98 | 30.29 | -30.67 | -0.844 | -97.51 | False | False | `c04c3ed4120761da` |
| MP-STRAT-32 | 3132 | 0.7042 | -98.09 | 925.98 | 35.54 | -30.20 | -2.190 | -98.16 | False | False | `9fb0c6a7c2755e6c` |
| MP-STRAT-33 | 3427 | 0.6623 | -99.84 | 925.98 | 30.81 | -52.66 | -3.009 | -99.85 | False | False | `d1e28035ea5cda70` |
| MP-STRAT-34 | 3644 | 0.6316 | -99.91 | 925.98 | 31.64 | -52.54 | -3.105 | -99.92 | False | False | `5174068c78c04e05` |
| MP-STRAT-35 | 4091 | 0.6619 | -99.94 | 925.98 | 32.90 | -49.02 | -3.377 | -99.94 | False | False | `4b92e2b2020ef15d` |
| MP-STRAT-36 | 911 | 0.7390 | -50.59 | 925.98 | 36.66 | -24.08 | -0.864 | -63.96 | False | False | `dd9a57073e153575` |
| MP-STRAT-37 | 634 | 0.4952 | -77.09 | 925.98 | 29.02 | -74.46 | -1.500 | -77.46 | False | False | `3c66ac7592e16a6e` |
| MP-STRAT-38 | 667 | 0.5313 | -69.45 | 925.98 | 30.13 | -46.41 | -1.388 | -72.11 | False | False | `d423919a6549cb55` |
| MP-STRAT-39 | 633 | 0.5764 | -70.12 | 925.98 | 30.65 | -63.41 | -1.207 | -71.95 | False | False | `22b0896ddb656408` |
| MP-STRAT-40 | 834 | 0.5784 | -72.41 | 925.98 | 29.62 | -62.05 | -1.198 | -73.30 | False | False | `0d12e599317b9458` |

Artifacts: one JSON per strategy under `results/runs/<run_id>.json`; each re-verifies with `python code/vrun.py verify <run_id>`. The accounting residual (`pnl_identity_resid`) is stored in every artifact; it is ~0 for long-only books and large for the two short books, exactly as declared.

## Reading the numbers

- `PF` is the per-trade profit factor on entry-fee-corrected PnL at the engine's fixed 1%-risk sizing, net of 11 bps round-trip costs.
- `ret %` is total return on the engine's cash equity curve (unreliable for the two short-broken cells); `B&H %` is equal-weight buy-and-hold on the same window.
- `exp bps` is mean per-trade return on entry notional in basis points (not the inflated author R-multiple).
- A cell passes only if PF is above the gate, trade count meets the floor, return is positive, it beats buy-and-hold, and it has no broken short accounting.
