# Pre-registration — Klinger + Double EMA (attached Python source)

Date: 2026-12-01. Written BEFORE the first artifact of this campaign exists.
The user chose **six perps on 1h**: BTC, ETH, SOL, SUI, LINK, HYPE.

## Source and porting rule

`Downloads/klinger_ema_strategy-claude.py` is a complete Python strategy with
its own Klinger calculation, signal generator, backtest engine, `selftest()`
and metrics. It will be copied byte-identically to
`code/klinger_source.py` and **imported by identity**: no signal or execution
rule is rewritten in this campaign. The harness only supplies (a) the repo
cost regime through the source's own `Params.fee_bps/slip_bps`, (b) real
funding as the source's own `df["funding"]` column at settlement bars, and
(c) the artifact/metrics wrapper with the repo's gates.

## Declared conventions (verbatim from the source)

* LONG: EMA5 crosses above EMA20 AND Klinger crosses above its signal within
  `confirm_window` bars (default 3), both states still aligned; SHORT mirrors.
* Exit: either cross back (`exit_mode="any"`) — source default; opposite
  entry reverses; optional ATR stop is OFF in the frozen defaults.
* Signals on bar close, fills at the NEXT bar open, adverse slippage, fee on
  every fill, gap-aware ATR stop, EOD liquidation. Warmup 200 bars.
* Klinger mode `tv` (volume signed by hlc3 change), fast/slow/signal 34/55/13.

## Cost regimes and funding

* BASE = repo gate 5.0 fee + 0.5 slippage bps per side (11 bps RT), funding
  charged at the real settlement instants on open notional (positive rate =
  long pays), exactly as the source's `funding` column convention.
* Author sensitivity = source's own 5.0 + 1.0 bps per side (12 bps RT), no
  funding. Zero control = 0/0, no funding. All three on identical signals
  and the same served slice, measured inside each artifact.
* The funding file stays hash-bound in every artifact's inputs; at ZERO it is
  withheld from the engine so `funding` is zero.

## Grid and gates

Six artifacts, one per symbol on 1h, no parameter grid and no tuning. Gate:
PF > 1.2, n ≥ 100, positive OOS half, positive bootstrap lower bound, top-5
concentration < 100%, net > buy & hold. `bt`-style verdict per cell, REGLA 1
(one cell, one verdict). The source's own `selftest()` must pass BEFORE the
market run, plus a harness audit proving the imported functions are the ones
actually called and that the funding column lands only on settlement bars.
`pverify` bit-for-bit, `guard --strict` exit 0, counts in words, every number
beside its `run_id`. `code\doc_lint.py` before documentation is final.
