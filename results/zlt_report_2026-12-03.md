# zlt — Zero Lag Trend Signals (MTF) [AlgoAlpha] — backtest report (BTCUSDT, 1h)

Date: 2026-12-03. Verdict: **KILL** — both modes lose money even with costs set
to zero; at the script's own costs the trend mode loses -74.731 pct over the
full window. No promotion, no tuning cell is justified by these artifacts.

## Artifacts (REGLA cero)

- trend mode (default, length 70, mult 1.2, leverage 1.0), run_id `a4ed3f7edc12631c`
  (verify OK, bit-for-bit)
- entry mode (`--set mode=entry`), run_id `cc4f890e4b21a375` (verify OK,
  bit-for-bit)
- both: strategy zlt, BTCUSDT 1h, engine zlt (sha 10c76e659ec1), data cut
  auto, input `BTCUSDT_1h.csv` with 30744 bars (2023-06-01 .. 2026-12-02,
  sha cb60e2d739db), three cost variants inside each artifact
- engine: `code/zlt_engine.py`; known-answer audit: ALL PASS before any
  real-data artifact — `results/zlt_audit_known_answers.txt`
  (ema/rma/true_range literals, warm-up mask, hand-computed ZLEMA
  checkpoints on a flat-then-ramp series, flip bars hand-verified with
  sticky trend, SAR round trip, per-side fee arithmetic, entry-mode
  flip-close / re-entry, ruin zeroing, harness contract)

## What was ported (faithful to the script, deviations declared)

- indicator one-to-one with Pine v5: `zlema = ema(close + (close -
  close[lag]), length)`, lag = floor((length-minus-one)/two);
  `volatility = highest(rma(tr,length), thrice-length) * mult` (SMA-seeded
  Wilder ATR); sticky trend plus-one on crossover(close, zlema+vol),
  minus-one on crossunder(close, zlema-vol); flip triangles on trend
  crossing the zero line; small-triangle pullback entries on close crossing
  zlema while trend persists
- execution: signals on the closed bar, fills at the NEXT bar open, a five
  bps fee plus one bp slippage per side (headline twelve bps round trip),
  leverage scales notional, force close at the last bar's close, equity at
  or below zero => ruined (zeroed, loop stops). Warm-up 209 bars at length
  70 (Pine `highest()` is na until its window fills); no lookahead anywhere.
- modes: "trend" = stop-and-reverse on flips (exposure 0.9928); "entry" =
  small-triangle entries, flat on the opposite trend flip (exposure 0.4431)
- declared deviations: the Pine table's MTF filter is NOT ported
  (request.security repaints on history; the harness serves one base-TF CSV
  per run — the engine refuses a non-empty mtf param); funding is NOT
  charged (kline-only)
- costs: headline = the script's own declared constants; the repo-standard
  round trip (eleven bps) and the zero-cost control run inside the same
  artifact (drag_pp measured, never derived)

## Headline — source costs (12.0 bps RT), full 2023-06-01 .. 2026-12-02 window

| metric | trend mode | entry mode |
|---|---|---|
| n_trades | 707 | 434 |
| return_pct | -74.731 | -41.986 |
| profit_factor | 0.8290 | 0.8951 |
| win_rate pct | 37.06 | 29.03 |
| sharpe | -0.65133 | -0.38186 |
| cagr_pct | -32.445 | -14.380 |
| max_dd_pct | -78.518 | -53.383 |
| expectancy per trade (USD on 10k) | -10.57 | -9.674 |
| avg_bars_held | 43.173 | 31.387 |

## Cost ladder (same artifacts)

| mode | cost | net_pct | pf | n | maxDD_pct |
|---|---|---|---|---|---|
| trend | source 12.0 bps RT | -74.731 | 0.8290 | 707 | -78.518 |
| trend | repo standard | -72.872 | 0.8370 | 707 | -76.952 |
| trend | zero | -40.837 | 0.9305 | 707 | -61.893 |
| entry | source 12.0 bps RT | -41.986 | 0.8951 | 434 | -53.383 |
| entry | repo standard | -39.403 | 0.9028 | 434 | -52.908 |
| entry | zero | -2.231 | 0.9953 | 434 | -47.360 |

## Why KILL

- trend mode: PF 0.83 NET, and even the ZERO-cost control is PF 0.9305 /
  -40.837 pct with Sharpe -0.11085 — the raw signal has no edge on BTCUSDT 1h
  at length 70 / mult 1.2; costs add 33.894 pp of drag on 707 round trips.
- entry mode: the zero-cost control is PF 0.9953 / -2.231 pct with Sharpe
  0.12463 — statistically indistinguishable from a coin at zero cost; the
  12.0 bps RT book loses -41.986 pct (drag 39.754 pp on 434 trades).
- this matches the repo's dead list ("vanilla trend crosses on any
  timeframe"): ZLEMA + ATR-band stop-and-reverse is exactly that shape. The
  verdict is built ONLY from this strategy's own artifacts above (REGLA uno);
  the kill list is history, not a pre-gate.
