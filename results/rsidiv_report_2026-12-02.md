# rsidiv — RSI Divergence: Out-of-Sample Optimizer [LuxAlgo] — backtest report (BTCUSDT, 1h)

Date: 2026-12-02. Verdict: **KILL** — the book fails the repo battery at repo
costs AND at zero cost. No promotion, no further tuning cell is justified by
these artifacts.

## Artifacts (REGLA 0)

- repo costs (fee 5.0 + slip 0.5 bps per side = 11.0 bps RT), run_id `765a0f87c5f23895`
- zero-cost control, run_id `57a029d05271b0d0`
- both artifacts: strategy rsidiv, BTCUSDT 1h, engine rsidiv (sha 1d3906e49ce8),
  data cut 2026-12-02T00:00:00+00:00, input BTCUSDT_1h.csv with 30720 bars
  (2023-06-01 .. 2026-12-01, sha 6ff932a5170d), params `{"cost_mode": "repo" | "zero"}`
- engine: `code/rsidiv_engine.py`; known-answer audit:
  `results/rsidiv_audit_known_answers.txt` (ALL PASS before any real-data artifact)
- standard battery report: `results/bt_one/rsidiv_BTCUSDT_1h.md` (guard --strict OK)

## What was ported (faithful to the script, limitations declared)

- RSI lengths 2..50 step 1 simulated bar-by-bar; the script's own RMA seeding
  (first-change seed, ewm-equivalent — NOT ta.rsi) and its both-RMAs-zero edge
  case (hold prior RSI, default 50)
- strict-inequality pivots on the RSI history (candidate confirmed 2 bars after
  the extremum), regular divergence within the script's bounded divergence
  lookback
- entries at the confirming bar's close (the script's disclosed zero-latency
  fill — optimistic; declared in metrics.fill_model), exits SL-first then TP
  then opposite-signal-at-close, no same-bar re-entry
- trade P&L attributed to the EXIT bar's period; walk-forward best length
  (Net Profit, min 15 in-sample trades gate) frozen at the IS end and copied to
  OOS and Forward (auto mode); additive simple returns, not compounded
- funding is NOT charged (declared, kline-only pack); the optimizer itself is
  cost-blind (Pine parity) — headline metrics below are NET of costs
- chosen length: 3 (identical in both cost modes, since selection is gross)

## Headline — chosen length, OOS + Forward book, NET of 11.0 bps RT

| metric | repo costs | zero cost |
|---|---|---|
| n_trades | 365 | 365 |
| return_pct (additive) | -74.783 | -34.633 |
| profit_factor | 0.6945 | 0.8428 |
| win_rate | 38.9041 | 39.4521 |
| max_dd_pct | 78.1842 | 51.3822 |
| expectancy per trade | -0.002 | -0.0009 |
| n_periods_green (thirds) | 1 | 1 |
| boot_ci_lo (6000 draws) | -0.0038 | -0.0027 |
| bh_return_pct (same file) | 120.5042 | 120.5042 |

The book loses even with costs set to zero: the zero-cost control still shows
-34.633 pct, PF 0.8428, and a bootstrap CI straddling zero. Costs roughly
double the loss (11.0 bps RT on 365 trades at ~-0.002 expectancy per trade).

## Period split (chosen length, NET)

| window | repo net | zero net | trades (net book) |
|---|---|---|---|
| OOS (2025-01-01 .. 2025-12-31) | 13.8808 pct, PF 1.1395 | 34.4508 pct, PF 1.3876 | 187 |
| Forward (after 2025-12-31) | -88.6638 pct, PF 0.3895 | -69.0838 pct, PF 0.4744 | 178 |

Reading: the calendar-OOS window is mildly green (and gross-positive at
+34.4508 pct), but the Forward year destroys it (-88.6638 pct net). The
walk-forward selection therefore did not generalize past its own OOS window —
the classic optimizer signature this script family exists to demonstrate.

## Pine dashboard parity (chosen length, GROSS, as the script reports it)

| period | trades | net profit | win rate | PF | max DD |
|---|---|---|---|---|---|
| In-Sample (frozen best length 3) | 209 | 15.5984 pct | 45.933 | 1.1191 | 17.5561 |
| Out-of-Sample | 187 | 34.4508 pct | 48.6631 | 1.3876 | 8.5812 |
| Forward | 178 | -69.0838 pct | 29.7753 | 0.4744 | 69.0838 |

The TradingView dashboard would show a green IS and OOS column with a red
Forward column — exactly the pattern the repo battery is built to refuse.

## Standard battery (`bt one`, repo-cost artifact)

- FAIL: pf 0.6945 (rule > 1.2), net -74.783 (rule > 0), thirds 1 (rule >= 2),
  oos_pf 1.1395 (rule > 1.2), boot_ci -0.0038 (rule > 0), v2 battery backtest_pass False
- PASS: n 365 (rule >= 30), oos_net 13.8808 (rule > 0)
- N-A (fail-closed): best5_share_pct and net_without_top5_pct are null — a
  concentration share is undefined on a net-losing book
- v2 battery G1-G11: G1, G3, G4, G5, G6, G7, G8 and G9 fail on this book; G2
  (sample size) and G11 (win-rate margin, gated off below the WR threshold) pass

## Conclusion

KILL. The strategy's own OOS Optimizer design picks RSI length 3 from the
In-Sample window; that choice is net-profitable only in the calendar-OOS year
and loses catastrophically in the Forward window, before and after costs. The
disclosed zero-latency fill makes even these numbers optimistic. No cell of
this family is promotable on this evidence.
