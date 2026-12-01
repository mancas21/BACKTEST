# Klinger + Double EMA (attached Python source) — six perps 1h

Date: 2026-12-01. Status: **new strategy family, own verdicts**. The attachment is a complete Python strategy; it was copied byte-identically to `code/klinger_source.py` (sha `ef1d8894e853054369edf0d1d41b0b2db855943431cce99314b5966a9c826ffe`) and imported by identity — signal AND execution are the source's own. The user chose six perps on 1h. Grid and gates are frozen in `results/klinger_pre_registration.md`.

## Proof before the numbers

`code/_klinger_audit.py` 8/8 PASS before any market run: byte hash, the source's own `selftest()` (KVO recursion, no lookahead, accounting identity across six configs, exact ATR stop), identity of the imported functions on real BTC 1h, funding placement only on settlement bars, both directions and cost sensitivity.

## Results

| Symbol | Net % | PF | Trades | Author % | Zero % | B&H % | Gates | run_id |
|---|---:|---:|---:|---:|---:|---:|---|---|
| BTCUSDT | -72.70 | 0.916 | 2398 | -78.66 | 279.53 | 674.83 | dos de siete | `6ec100d3c7aa9ed7` |
| ETHUSDT | -45.46 | 0.989 | 2277 | -54.66 | 597.33 | 1456.39 | dos de siete | `6e21792a6e12f9a6` |
| SOLUSDT | -43.95 | 1.009 | 1952 | -53.36 | 385.55 | 2677.28 | dos de siete | `f2fca9ec84e197ad` |
| SUIUSDT | -86.63 | 0.861 | 1254 | -88.21 | -46.88 | -35.56 | dos de siete | `2f31a259a3351f63` |
| LINKUSDT | -86.09 | 0.933 | 2223 | -88.53 | 65.31 | 300.93 | dos de siete | `1d5b475f5500380a` |
| HYPEUSDT | -43.03 | 0.891 | 456 | -45.46 | -5.71 | 135.09 | dos de siete | `ef5aab4401d600ce` |

## Verdict

**All six KILLED.** Not one reaches two gates out of seven. Every book loses at the repo cost regime and also at the source's own author block. The zero-cost control is positive on four symbols but negative on SUIUSDT and HYPEUSDT; even where positive it loses to buy & hold.

The mechanism is turnover: the 5/20 EMA and Klinger crosses fire thousands of times over the full 1h history and the 11 bps round trip compounds against the book. The gross edge is weak or absent on the two symbols with a negative zero-cost control, and on the remaining four it is smaller than simply holding the asset.

No grid, no parameter rescue and no selection among symbols were run; the six are the symbols the user named, judged one cell at a time (REGLA 1).

## Provenance

- Pre-registration: `results/klinger_pre_registration.md`.
- Source copy: `code/klinger_source.py`; adapter: `code/klinger_engine.py` (both hashes bound into every run_id).
- Audit: `code/_klinger_audit.py` 8/8 before the market run.
- Matrix: `results/klinger_matrix.json`; verification log: `results/_klinger_verify.txt`.

