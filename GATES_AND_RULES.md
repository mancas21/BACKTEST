# GATES AND RULES — the validation contract of this repo (v3 policy available)

## v3.0 (2026-12-01) — family-parametric refactor, opt-in per artifact

The v3 protocol is implemented in `code/gates_v3.py` (selftest
`code/_gates_v3_selftest.py`) and applies ONLY to artifacts whose `core`
declares `policy_version: "3"` and `edge_family: A|B|C|D|E`; those fields and
`policy_hash` are part of the hashed core, so the verdict is bound to the
exact policy. Existing artifacts keep their v2 verdicts and their run_ids;
the museum is not migrated. Without a declared family, v3 fails closed as
NO DATA (P2).

Changes versus v2.2: G2/G4/G9 thresholds are read from the family table
(`min_trades`, `min_buckets`, `worst_bucket`, `max_dd_p95`, measured
`cost_gate`); G3 adds an embargo around the purged 70/30 boundary;
G11 is a DIAGNOSTIC and never vetoes (it is mathematically implied by G1's
positive expectancy, so it reports payoff/WR health only); maker/taker is
explicit, with rebates, adverse selection and `P(fill)` still required for
maker books; slippage is size/vol/book dependent with 0.5 bps per side only
a floor. `vrun.compute_gates_v2` dispatches v3 cores to this layer; `bt one
--policy-version 3 --edge-family A` creates such an artifact. NO promotion
is claimed under v3 until the null/power curves are recalibrated under the
new policy.

### v3 calibration result (2026-12-01)

Artifacts: `results/v3_calibration_report_2026-12-01.md` (18 run_ids, guard
OK strict; `pverify` clean). Random-entry nulls on real BTCUSDT 1h taker bars,
40 sims per cell, 5000 bootstrap replicates, edges planted in t-units. The
v3 false-positive rate was zero in every null cell, the same reading as
v2.2 on the same trades, so the family thresholds are adopted for new
artifacts. Power is lower where the family floors are stricter: at 300
trades and five t-units family A cleared 0.900 of trials while B cleared
0.300 and C 0.225; at 100 trades B and C fail G2 by construction. These
cells use a trial count of one and therefore measure the raw detector: the
campaign-level Deflated Sharpe haircut measured under v2.2d still applies
to any promotion claim. No strategy was promoted from this calibration.


A single reference for the gate set and every standing rule a backtest in this
repository must pass. It consolidates `AGENTS.md` and `VALIDATION_PROTOCOL.md`;
those two remain the canonical texts.

**Scope note (so the tooling and this document cannot fight each other):** this
is a policy document, not a results report. It states rule constants and
thresholds; it quotes **no performance results** — every result in this repo
lives in `results/*.md` with its `run_id`, and those reports are the guard
targets. Measured properties of the gate set itself (false-positive rate,
power) live in `results/gate_calibration_report.md`.

**Version history.** v1 (2026-10-27) codified the six gates the pack engines
had been using. v2 (2026-10-27, same day) is the response to an external audit
of v1: the gate set gains a measured calibration, a trial ledger, and the
statistical gates G7–G10; the PF definition is corrected; the cost rule is
amended; several criteria become machine-checkable. **Existing artifacts keep
their v1 verdicts** — the gates are part of the artifact bytes and are never
retroactively re-applied. v2 applies to new campaigns, and the claude2 pack's
near-miss candidates have been re-scored under v2 (`results/gate2_scoring.md`).

**v2.2 (2026-11-29).** Five changes from the external audit, all applied to
NEW campaigns only — existing artifacts keep their verdicts and the museum is
not migrated:
1. **One canonical policy of record:** `_gates_v2`. `gate2.py` survives as a
   *differential oracle* (`code/_gate_layers_diff.py`) and as a library for
   legacy adapters, but its `policy_hash` no longer promotes a book. The
   current canonical hash is computed by `_gates_v2.policy_hash()`.
2. **G5:** directional books now need positive HAC alpha **and** to beat a
   volatility-matched buy & hold. Raw B&H is reported (`beats_raw_bh`), never
   the veto. This removes the beta gate that killed any long book in a bull
   window and waved short beta through a bear one.
3. **Bootstrap:** `boot_reps` 6000, `boot_reps_floor` 5000 (was 2000/500); a
   tail estimate below the floor fails closed. `deflated_sharpe` no longer
   falls back to `se²` when the trial ledger has no variance — it fails closed.
4. **No-loser books:** the N11 bypass is gone and `code/_gates_v2_selftest.py`
   now carries a poisoned artifact (all wins, 30% MAE at 5x) proving G9 binds
   and the book is never cleared.
5. **Funding:** gaps are data FAIL, not a new cadence; `datacheck_funding.py
   --strict --check-exchange` fails on missing settlements and on cadence
   mismatches vs `/fapi/v1/fundingInfo` (BTC 8h, JUP/HYPE 4h).

Separately, `run --env-gen3` opts into binding Python/numpy/pandas into
`core.env_sha256` (a deliberate protocol break; legacy artifacts still verify).
`code/fetch_markPrice_klines.py` supplies mark-price klines; `vrun` enriches
`trades_v2` with `mark_mae` and G9 uses the stricter of last-price and mark-price
MAE, with a declared, tiered `mmr` (1h mark resolution declared). The stop-slip
multiplier is no longer a placeholder: `3.09` from 889 stress-window gaps,
pre-registered in `results/v22_cost_and_mark_pre_registration.md`; the recorder
tape supplies the per-symbol quoted spread. Both are floors — no depth exists
for 2021/2022/2025. **Recalibration of the null/power curves under the final
v2.2 policy is pre-registered in `results/v22_calibration_pre_registration.md`
and is the last gate before any promotion claim.**

**v2.1 (2026-10-27): a second, independent implementation of the same audit
arrived (`BACKTEST AUDIT FIXES-CLAUDE.zip`) and was cross-checked against this
repo's layer.** It is adopted as the **reference layer** with two fixes, and
its ideas are merged: policy constants live in a `POLICY` dict whose hash is
written into every artifact; the artifact store is hash-chained; the trial
ledger is chained; G3 is a purged split **and** folds; G2 enforces effective
N; G4 buckets by exit month with a six-scored-bucket floor; G6 also removes
the best ISO week; G9 fails closed without declared leverage or per-trade MAE
and adds a liquidation-distance check. The cross-validation results are
measured inside the calibration artifact (`results/gate_calibration_report.md`).

---

## 1. The v2 gate set (G1–G11)

The statistical gates are **measured inside each artifact** by
`code/gate2.py` (self-audit: `code/_gate2_audit.py`), never assembled by the
reader. The **reference layer** `code/_gates_v2.py` (adopted from the second
implementation, self-test `code/_gates_v2_selftest.py`) carries the same
policy values and the auxiliary tooling. A candidate must pass **all
applicable gates**.

**ENFORCEMENT (2026-11-19 audit fix F1).** The v2 battery is now the **promotion
gate**, not advisory. `bt.py` filters every screen survivor through
`vrun.compute_gates_v2(artifact)`, which reads the artifact's `gates_v2` block (or
builds it from a `trades_v2` fixed-size schema via `_gates_v2.evaluate_gates_v2`)
and **FAILS CLOSED** when neither is present: a v1 screen pass alone is NOT
promotable. Adapters must emit `gates_v2` / `trades_v2` to be promotable; the
per-adapter v1 booleans remain a cheap screen only. Self-test of the fixes:
`code/_audit_fixes_selftest.py`.

| Gate | Name | Rule | Where implemented |
|---|---|---|---|
| **G1** | Expectancy (primary) / profit factor (secondary) | Block-bootstrap **95% lower bound of per-trade expectancy > 0 bps**, with PF > 1.2 kept as a secondary condition. Expectancy and PF are defined on **per-trade percentage returns at fixed size** (see §7). | `gate2.expectancy_lb_bps`, `gate2.profit_factor_pct` |
| **G2** | Sample size | **≥ 100 closed trades**, and **≥ 30 per symbol** for multi-symbol books; **effective N** (autocorrelation-adjusted) is reported next to the raw count. | `gate2.effective_n` |
| **G3** | Split and folds | **(a)** The purged 70/30 split on entry time: boundary-crossing trades removed from both sides, both halves PF > 1, the out-of-sample half ≥ 30 trades. **(b)** Five equal-time folds, boundary-crossers purged from both adjacent folds, **≥ 70% of scorable folds** (≥ 10 trades each) PF > 1. Both must hold. Parameters are **frozen**; any fitting happens before them. | `gate2.purged_split`, `gate2.purged_folds` |
| **G4** | Calendar buckets | Net PnL bucketed by **exit month** (declared). ≥ 5 trades per scored bucket, **at least six scored buckets** (fewer = insufficient sample = fail), **≥ 60% green**, worst bucket no worse than −15% of starting capital. | `gate2.period_buckets` |
| **G5** | Benchmark | For directional books: **beats buy & hold**. For neutral / long-short / low-exposure books: **beta-adjusted alpha with t > 2** (block-bootstrapped) against the same market series, plus a vol-matched buy & hold comparison. | `gate2.beta_alpha_t` |
| **G6** | Concentration | Net result stays **> 0 after removing the top 5% of trades** (scale-free, minimum five), **the best calendar month**, **and the best ISO week**. Clustered wins from one event are concentration too. | `gate2.top_frac_concentration`, `gate2.best_month_removal`, `gate2.best_week_removal` |
| **G7** | Multiple testing | **Deflated Sharpe Ratio** using the trial count from the ledger (`results/_trial_ledger.json`), or **PBO via CSCV**, or White's Reality Check / Hansen SPA / BH-FDR. The campaign-level DSR/PBO verdict is a campaign artifact, not a per-run one. | `gate2.deflated_sharpe`, `gate2.pbo_cscv` |
| **G8** | Cost robustness | **PF > 1 at twice the gate cost**, and the **breakeven per-side cost** (measured inside the artifact by bisection with real engine re-runs) **≥ twice the gate cost**. | `gate2.breakeven_side_cost` |
| **G9** | Drawdown / ruin | **P95 of the bootstrapped max drawdown ≤ 35%** of starting capital on the **mark-to-market** series; **fail closed** if leverage is not declared; **fail closed** if the engine does not emit per-trade MAE; **no trade whose MAE reaches the liquidation distance** (`1/leverage − maintenance margin`). The null distribution of P95 drawdown is measured (median near a third of capital), so the cap is a genuine tail gate. | `gate2.p95_max_dd`, `gate2.drawdown_stats`, engine MAE |
| **G10** | Pre-registration | The spec, grid, gates and a **locked final holdout** are committed (commit hash) **before** the run; every query of the holdout is counted. An un-pre-registered campaign carries `pre_registered: false` in its artifacts and is judged with the multiple-testing haircut of G7. | process rule; artifacts carry the flag |
| **G11** | Win-rate margin *(added 2026-11-01)* | If **win rate ≥ 75%**, it must sit **≥ 5 percentage points above the breakeven win rate** `1/(1+payoff)` (payoff = mean win / mean loss on the net series; a book with no losers passes trivially). Static fragility signature of high-win-rate negative-skew books — they die on the left tail and on fill-model optimism, not on the right tail; the killed XRP grid ran ~87% win at ~3pp margin. Adopted from the external qbt gate audit (its G7). Enforced in `_gates_v2.evaluate_gates_v2`; not yet in the G1–G9 null-calibration joint (fold in at the next recalibration). | `_gates_v2.gate_g11` |

**Cost admission (amended by the cross-check).** The repo's own cost file
measures eleven USDT-M symbols **above** the 11 bps gate round trip (XRP, SOL,
SUI, HYPE, JUP, SPX among them). The scanner rule is therefore: a thin-name
artifact must declare the **resolved** gate cost — the greater of the repo
default and the measured per-symbol round trip — not the default.
`code/_gates_v2.load_cost_model` reads the real cost-file schema and
`admit_declared_costs` enforces it.

**Data integrity and funding intervals are tooling, not prose.**
`_gates_v2.data_integrity_report` (duplicates, gaps, bad OHLC, wick outliers)
runs clean on the store's BTC 1h, ETH 5m and SPX 1m files.
`_gates_v2.infer_funding_intervals` confirmed on real funding files that the
8-hour assumption is false in this data: JUP's modal interval is four hours, so
funding must always be charged from each symbol's own settlement file, which the
pack engines do. **Correction (2026-11-29):** BTCUSDT is an eight-hour symbol
(`/fapi/v1/fundingInfo`). The "sixteen-hour intervals" previously cited here are
**missing settlement prints / millisecond jitter**, not a cadence: of 7,862
BTC settlements, 5 gaps of 16h remain after rounding to the hour. Bars inside a
gap were charged no funding. `code/datacheck_funding.py --strict --check-exchange`
now FAILS on those gaps and on any modal-cadence mismatch against the exchange;
never upgrade a gap into a "new interval".

**Tamper evidence.** The artifact store is hash-chained sidecar-first:
`results/runs/_CHAIN.jsonl` (built and verified by `code/_artifact_chain.py`)
pins the bytes of every artifact without touching `run_id`; the trial ledger
has a chained form at `results/_trial_ledger.jsonl`. Byte changes to any
chained artifact are detectable independently of the harness's bit-for-bit
re-run.

**Gate calibration is part of the contract.** The gate set itself is measured:
seeded random-entry null books on real prices, run through the same audited
execution core, give the empirical **false-positive rate** at zero edge and the
**power curve** at planted edges of a few bps per trade. The current
calibration artifact is cited in `results/gate_calibration_report.md`, and it
also records the **reference layer's** rates on the same real market from its
own null generator — the two implementations' agreement is a measurement, not
an assertion. When the gates change, the calibration is re-run. A gate change
that raises the measured false-positive rate needs an explicit justification
in this document.

**Cross-check outcome (2026-10-27), for the record.** The reference layer's
self-test passes in full. Head-to-head: the DSR implementations agree to four
decimals when fed the same across-trial Sharpe variance; PBO agrees on a
planted matrix; the null false-positive rates agree on real data. The
cross-check found two real defects in the reference layer — a silent
garbage-timestamp trap on positional indexes (fixed: it now fails loud) and a
cost-model parser that missed this repo's schema (fixed: it reads it) — and
one gap in this repo's layer (the best-week removal), closed here. Legitimate
differences that remain, declared: the reference layer's G5 uses daily
Newey-West alpha while this repo's uses bar-level block-bootstrap alpha; its
G8 breakeven is algebraic on the cost column while this repo's re-runs the
engine (exact slippage-in-price); its G9 bootstraps the trade sequence while
this repo's uses the mark-to-market bar series. Where the two layers
disagree, the stricter reading wins — **implemented, not just stated
(2026-11-21, N8/N10 audit fixes)**: `vrun.compute_gates_v2` recomputes the
battery from `trades_v2` whenever it exists and REFUSES a stored verdict that
disagrees or carries a stale `policy_hash`; `bt one` runs the v2 battery as a
required row; the neighborhood rule is the CONJUNCTION of the plan rule and
the `POLICY` rule (`nb_pass_frac` 0.70 / `nb_pf_ratio_min` 0.75); and the
cut-hash serving is now consumed by every engine (an adapter that cannot
consume the served slice must declare `cut_enforced: False`, which the
artifact records). The two layers still publish DIFFERENT `policy_hash` values,
but **v2.2 collapses acceptance to one canonical policy**: only
`_gates_v2.policy_hash()` promotes; `gate2` is a differential oracle, not a
second admission path. `gate2.pbo_cscv` is DELEGATED to the
reference implementation (the old local one divided a candidate rank by a
time-row count and returned mean omega — it read ~0 on pure noise where the
true PBO is ~0.5, so G7's PBO alternative auto-passed; N4). The bootstrap
under both layers is CHUNKED at a fixed cell budget and never shrinks the
replicate count (the F14 shrink made G9's tail a 2–6-rep coin flip on 1m
books; N3), and a tail estimate from fewer than `boot_reps_floor` (500)
replicates fails closed. The `G9` doc constant is 35% (`POLICY["g9_dd_max"]
= 0.35`) and `G8`'s is 35% (`POLICY["g8_cost_share_max"] = 0.35`); where an
older sentence here says 30%, **`POLICY` is the number of record**.

---

## 2. What v2 changed, finding by finding

- **False positives and trial count (was C1).** The v1 set was never
  calibrated and the verdict list had burned well over a hundred candidates
  with no accounting. Now: the calibration harness measures the false-positive
  rate and the power curve; the **trial ledger** (`code/_trial_ledger.py`,
  derived from the append-only run store) counts every tried candidate; G7
  deflates survivor claims by that count. The one surviving book carries a
  **program-level haircut on top of its own grid haircut** until its forward
  paper run speaks.
- **Power at small n (was C2).** G1-v1 (PF > 1.2 at 30 trades) had almost no
  power: at a fifty-percent win rate, PF 1.2 is roughly a t-stat of a half at
  thirty trades and needs hundreds to reach two. G1v2 gates on the
  bootstrap lower bound of expectancy in bps; G2v2 raises the floor to one
  hundred trades.
- **The burned holdout (was C3).** Reusing the same 30% tail to judge every
  candidate made it in-sample. G3v2 replaces the single split with purged
  folds; the **locked final holdout is the forward paper run**, and querying
  it is countable and counted. Pre-registration (G10) is now part of the
  contract.
- **Inventory blindness (was C4).** Closed-trade metrics can look perfect while
  a grid is underwater. G9v2 is a mark-to-market gate: the drawdown is computed
  on the equity series that includes open positions, and the end-of-test
  inventory is closed out with exit costs inside the engines. For grid books
  specifically: maker fills must be modeled conservatively (a fill requires
  trade-through, or a declared probabilistic fill model), because "filled on
  touch" ignores queue position and adverse selection; tick-level validation is
  a **declared limitation** until tick data exists on disk. The neutral XRP
  book's artifact already carries the margin buffer, the leverage-ceiling
  check and the long-only/short-only controls; the short-leg liquidation and
  ADL scenarios are required before any real-money promotion.
- **Sizing and the PF definition (was H2).** The v1 text was wrong: risk-based
  sizing reweights trades by stop distance, so it **changes** profit factor.
  Correct statement: PF is invariant to a *common* scaling of every trade, not
  to per-trade reweighting; under compounding, currency-PF also overweights
  late-equity trades. **v2 defines PF, expectancy and the G4/G6 sums on
  per-trade percentage returns at fixed size**; compounded currency results are
  reported separately and labeled.
- **Cost model (was H3).** The 11 bps round trip stays the default gate for
  liquid majors, with three amendments: (1) **G8** requires the book to survive
  twice the gate cost and measures its own breakeven; (2) for **thin names the
  measured per-symbol round trip (10.0–30.5 bps, `results/cost_model_2026-10-25.json`)
  is binding, not advisory** — a thin-name artifact that declares only the
  default cost is incomplete — **and since 2026-11-21 (N9 audit fix) it is
  wired into the engines, not just declared**: `p100_screen_engine` resolves
  every book's cost through the repo resolver (max of the default and the
  measured per-symbol RT, fee 5 bps, slip = rt/2 − 5) and measures the
  resolved values inside the artifact (`fee_bps_per_side`,
  `slippage_bps_per_side`, `cost_bp_roundtrip`, `cost_source`); the cost
  model file itself is a hashed input of those artifacts; (3) the cost snapshot is a single regime
  (2026-10-25) applied across years with different fee and liquidity regimes,
  and stop exits are the stress fills — engines that live by stops must declare
  a stop slippage assumption. Size-dependent impact under compounding is a
  declared caveat: breakeven cost is the honest control, and it is measured.
- **The benchmark (was H4).** Raw return versus buy & hold is unfair in both
  directions to neutral and low-exposure books. G5v2 adds the beta-adjusted
  alpha t-test and the vol-matched comparison.
- **Scale-dependent concentration (was H5).** Removing five trades is
  seventeen percent of a thirty-trade sample and a rounding error at three
  thousand. G6v2 removes the top five **percent** and the best month.
- **Crude calendar years (was H6).** G4v2 uses monthly buckets with a minimum
  trade count, a worst-bucket cap, and thin buckets reported; partial first and
  last months no longer carry equal weight.
- **Machine-checkable criteria (was M1).** Cost share is now a hard rule:
  **fees as a share of strict gross profit < 30%** (was a 30–40% range).
  Neighborhood stability is a rule for fitted-parameter engines: **≥ 70% of
  ±1-step parameter neighbors must pass G1 and G3** (not applicable to prompt
  packs whose constants are the prompt's own, and declared as such).
- **Dependence across books (was M2).** All bootstraps in `gate2.py` are
  **moving-block**, not iid, and effective N is reported. Trades pooled across
  symbols share market beta; portfolio verdicts must report effective N and
  treat the pool as correlated.
- **Look-ahead (was M3).** Beyond the existing no-look-ahead and
  no-stopless-entry audit groups, engines must pass a **truncation-invariance
  test**: signals computed on `data[:T]` equal signals computed on `data[:T+k]`
  up to `T` (this catches higher-timeframe bars merged on `open_time`), and
  entry-bar stop handling is asserted.
- **Data risks (was M4).** Declared per campaign: survivorship (delisted perps
  are absent from the store — a known, uncorrectable-today bias toward
  survivors); wick/gap cleaning rules; per-symbol funding intervals (1h/4h/8h —
  funding is charged from each symbol's own settlement file, never a global
  8-hour assumption); last-price vs mark-price for stops; explicit slippage
  assumptions for stress windows (May 2021, the 2022 exchange collapse, the
  October 2025 liquidation cascade).
- **Reproducibility (was M5).** New engines record Python/numpy/pandas
  versions, seeds and gate constants inside the artifact. **Debt, declared:**
  the `run_id` binds engine bytes, params and data bytes but not the
  environment; binding environment metadata into the hash would orphan the
  existing corpus, so it is recorded-but-not-bound until the next deliberate
  protocol break. An artifact hash chain is the same class of deferred work.

---

## 3. REGLA 0 — the artifact protocol (generation 2 run_ids since 2026-11-06)

> A number is a result only if a persisted run artifact backs it and that
> artifact verifies. Otherwise it is text and must not be reported.

- All runs go through the harness `code/vrun.py`. Never hand-write metrics.
- **Generation 2 (2026-11-06):** new artifacts freeze a data cut — `core.cut_ts`
  (UTC, default = creation day) is part of the hashed core and `inputs` hash
  only the bytes BEFORE the cut (kline CSV byte-exact prefix by `open_ts`,
  funding JSON records with `t < cut_ts` canonicalized); the engine is SERVED
  that same slice. `run_id = sha256(engine_bytes + canonical params +
  cut-hashed inputs + cut_ts)[:16]`. A later append to a data file can no
  longer stale an artifact; STALE now means an edit inside the cut, a changed
  engine, or changed params. Legacy artifacts (no `cut_ts` in core) keep the
  full-file comparison — the museum is not migrated. Details and the selftest
  pointer: AGENTS.md, "Data cuts". Reproduce an old window with
  `--cut-ts (max input end) + 1s`.
- Every results table cites its `run_id` and artifact path; `results/runs/` is
  append-only.
- `verify` before publishing — exit `0` OK · `2` REFUSED (never publish) ·
  `3` STALE (re-run) · `4` ORPHANED.
- `guard [--strict]` on any results report before it is sent. Guard is a
  **provenance** check, not completeness or correctness; it cannot back a
  derived number — the needed quantity must be **measured inside an artifact**.
- **Tallies:** new engines measure their own counts inside the artifact
  (`n_pass_gates`-style fields); derived counts in prose are written in words
  and reconciled by recomputation (`code/_assert_report_totals.py` template).
- Synthetic or illustrative scenarios are labelled, carry no `run_id`, and
  never enter a results table. (The null-calibration artifact is not synthetic
  market data: its nulls trade real prices; only the entry times are random.)

## 4. Sources of truth (unchanged)

Binance CSVs are the only market data. TradingView is eyeball only. Synthetic,
GBM and author-reported figures are not evidence until reproduced.

## 5. Porting rules (v2 additions in place)

1. Port with the source's constants and execution conventions: entry at next
   open, SL-first on ties, fees on every fill.
2. Parity / self-check ALL PASS before any market run.
3. Then `vrun.py`, then report with a `run_id`.
4. Known silent-bug classes: `ta.pivothigh` is not a rolling max; tz-aware
   `astype("int64")` is unit-dependent; **a negated-NaN gate like
   `~(ema50 > ema200)` is True during warmup and opens stopless positions**;
   higher-timeframe frames merged on `open_time` leak forward.
5. **No entry may fire on a bar whose stop level is undefined.**
6. **Truncation invariance** must be asserted (§2, M3).
7. A scored slice must state its warmup convention.
8. Audit-test failures are usually the test's fault — check data ranges, epoch
   constants, month lengths and closed-vs-open conventions before touching the
   engine.

## 6. Execution conventions (v2 additions marked)

- Signals on a closed bar; fills at the next open; signal exits one bar late;
  stops and targets intrabar; **stop fills first** on ties.
- Flat-by-time rules fire one bar late. Higher-timeframe filters use only the
  last fully closed bar.
- **PF and expectancy are per-trade percentage returns at fixed size;
  compounded currency results are reported separately and labeled** (H2).
- Pair books are dollar-neutral, half the equity per leg, costs and funding on
  both legs. **Maker fills for grid books require trade-through or a declared
  probabilistic model** (C4).
- One artifact carries the same signals at the pack's own block, the repo gate
  cost, twice the gate cost, zero cost, and (for candidate books) the measured
  breakeven (G8).

## 7. Do / Don't

**Do**
- Keep `run_id` next to every metric; keep artifacts in `results/runs/`.
- Re-fetch/extend data only with the documented scripts, then re-verify.
- Re-read files before editing (parallel sessions edit this repo); re-verify
  artifacts before publishing.
- Pre-register spec, grid and gates before the run (G10); count holdout queries.

**Don't**
- Don't overwrite or delete `results/runs/`, `data/`, `code/`, `backups/`.
- Don't present a number whose artifact fails `verify`.
- Don't cite the two fabricated SAX figures AGENTS.md warns about, or any
  number from a killed campaign re-derived by hand.
- Don't re-run a killed pack expecting a different verdict; the documented
  failures are failures of signal and sample, not of a misplaced constant.
- Don't let a rules document and a results report blur: results carry
  `run_id`s and are guard targets; this policy document is not.

## 8. Limitations register (declared, not hidden)

1. **Tick-level maker fills** do not exist on disk; grid backtests run on OHLC
   bars with conservative fill rules, and their fidelity is bounded by that.
2. **Survivorship**: delisted perps are missing from the store.
3. **Cost regime**: one live-book snapshot (2026-10-25) across all years;
   G8's breakeven is the control, not a regime model.
4. **Environment binding**: versions and seeds are recorded in new artifacts
   but not yet hashed into the `run_id` (deferred to avoid orphaning the
   corpus). Tamper evidence exists since `_CHAIN.jsonl` (§1, sidecar-first —
   it does not touch `run_id`), so this bullet no longer claims otherwise.
5. **PBO/CSCV** is implemented but a campaign-wide PBO needs the full
   candidate returns matrix; the near-miss re-scoring covers the claude2
   candidates only.
6. **G10** was introduced after every campaign to date: all current artifacts
   carry `pre_registered: false` and are judged accordingly.

## 9. Standing verdicts (summary)

Killed or rejected: SAX Scalper PRO v3.0 · FFS-v1 · XPROP-LAG / COINT-DYN ·
CVRMD (fragile/suspended) · the QUANT CRYPTO BOT ten-strategy suite ·
`cbpack` below 1h with its 1h survivors gone on concentration · `cbpackf` at
every cell once funding and concentration are measured · the Qwen
ten-strategy pack (rejected before porting) · the claude1 fifty-prompt pack ·
the claude2 fifty-prompt pack. Full reasons and run_ids: `STATUS.md` and the
campaign reports in `results/`.

Formerly the one book that had cleared every v1 gate: the **delta-neutral XRP
grid** (`xrpneutral`) — **KILLED 2026-10-31 by 1m fill resolution**: the 15m
OHLC convention credited a cover whenever the same bar's high reached the cover
level; 100% of the book's trades were such same-bar round trips, and resolving
touches on the real 1m tape took OOS PF from 1.30 to 0.93 (OOS PF < 1 = kill).
Fill-model rule adopted repo-wide: resting/limit-fill books are not certifiable
on OHLC bars at 5m or above without 1m resolution or a forward record
(`bookreplay` measured the same double-sided bias on real aggTrades). Zero
books clear every gate as of 2026-11-06; the nearest directional candidates are
TOP10 #44/#28 (selection-contaminated OOS, both lose to buy & hold OOS) and the
SMQE v1.1 SUI cell (fails the bootstrap CI). Full reasons and run_ids:
`STATUS.md` and the campaign reports in `results/`.
