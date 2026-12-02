# QUANTPACK v3 - the 100 strategies rewritten

Rewrite of `top100_2026-11-09_con_estrategias.md` for `mancas21/backtest` (HEAD 16ec0e6). Registry hash `0bfa02f7a7344a9c`; 663 star-grid configurations; default `n_trials` for G7 = 200 (ledger lower bound) + 663 = **863**.

## 0. Status - read this first

- **Nothing in this pack has been run on real data.** There is no backtest number, no PF, no equity curve and no 'expected return' anywhere in this document. REGLA 0: a number exists only if a `run_id` artifact contains it.
- What exists: (1) an executable spec of 100 strategies (`registry.py`, mirrored in `strategies.json`), (2) the signal library, event engine, weights engine and statistics battery that run them, (3) a self-test on **synthetic** data (`selftest.py`, labelled `SYN-`) that proves causality, accounting and calibration, (4) pre-registration tooling.
- The prior from the repo is unfavourable: zero confirmed survivors from 200+ tested strategies; the only validated survivor is MP-18 (cross-sectional momentum); directional mean reversion, trend, breakout, session and scalping books went 0/N; intraday books are cost-dominated. The pack is built around that: more breadth per strategy, costs stated in R before any run, fewer free parameters, weights-mode books for cross-sectional/market-neutral ideas, and 81 of 100 strategies carry an explicit `low` prior.
- `prior` (low/med/high) is a subjective a-priori credibility label for sorting the work queue, **not** a forecast. `high` = B01-B04: the cross-sectional momentum family closest to MP-18.
- One REGLA-1 rule applies: one strategy, one verdict. Each of the 100 ids gets exactly one pre-registered verdict from its own run; templates are shared code, not shared verdicts.

## 1. What changed vs the old top-100 and why

The old list (per its own header) ranks reproducible artifacts by in-sample profit factor, ties by trade count, with n >= 30, PF > 1 and positive net return; each row is one strategy on one market. At n >= 30 per row and ranking by in-sample PF, that list mostly measures selection. The rewrite changes the unit of analysis and the evidence standard:

| Old list | New pack |
|---|---|
| one strategy x one market per row, n >= 30 | one strategy x a declared universe (BTC / CORE3 / MAJ5 / MAJ8 / LIQ12 / FLOW7), trades pooled; G2 needs n >= 100 and >= 30 per symbol |
| ranked by in-sample PF | no ranking by performance; <= 3 free parameters per strategy, a-priori round values, a one-at-a-time star grid (lo/base/hi) where every neighbour must pass |
| PF > 1 and net > 0 | cluster-bootstrap lower bound, PSR/DSR/MinTRL, PBO-CSCV, White RC, Hansen SPA, circular-shift timing null, HAC alpha, drawdown bootstrap, purged splits, concentration and cost-stress tests |

Also new:

- **Cost in R before the run:** `design_arith` states the round-trip cost in R for an assumed vol class and `max_cost_R` (default 0.25R) refuses entries whose stop is too tight for the cost.
- **No stopless entries:** the engine refuses NaN or wrong-side stops; MAE and the MTM path are recorded for G9.
- **Closed-bar HTF only:** HTF context reads the last fully closed bar (lag 1), proven by the truncation-invariance test over all 100 strategies. (D08's three source rows ran with the repo's audit-A1 early HTF exposure.)
- **Weights-mode engine** for cross-sectional / market-neutral ideas (rebalance, bands, turnover cost, funding) with the invested UTC week as the observation unit, because the repo's only validated survivor (MP-18) is cross-sectional momentum.

Composition: 81 event-mode and 19 weights-mode strategies; families A Trend / breakout = 18, B Cross-sectional & time-series momentum = 11, C Volatility regime = 14, D Market structure (SMC, formalised) = 18, E Sweeps / failed breaks / zone rejection = 7, F Mean reversion (regime-gated) & pairs = 15, G Flow & derivatives = 12, H Calendar = 5; timeframes 15m: 1, 1d: 18, 1h: 54, 4h: 27. Every old rank 1-100 is covered by at least one new strategy (section 7, asserted at build time); strategies with an empty 'replaces' list are new hypotheses added to cover mechanisms the old list lacked (cross-sectional factors, vol-managed beta, funding carry, pairs, flow divergence).

## 2. Architecture

```
registry.py   100 specs = template x filter stack x exit x sizing x universe  (+ star grid, thesis, mapping)
templates.py  28 causal signal templates (24 event, 4 weights) + filter stack
engine.py     event engine (per symbol) -> pooled portfolio  |  weights engine
stats.py      gates G1-G11 + extras  (pure functions of the trade/daily arrays)
run.py        orchestration, run_id, JSON artifact, prereg
synth.py      synthetic panels for self-tests ONLY
selftest.py   truncation invariance, known answers, identities, null calibration, planted-edge power
```

### 2.1 Execution contract (identical for all 100)

- Signals are computed on **closed** bars; fills happen at the **next bar's open**. Higher-timeframe context uses the last fully closed HTF bar only.
- Costs: fee 5 bps/side + slippage 0.5 bps/side = **11 bps round trip** (the repo default). Stop fills pay an extra 2 bps. Take-profit fills pay side slippage (conservative). Cost scenarios 11/14/22 bps are recomputed in G8.
- Same-bar tie between stop and target: **stop first**. Gap through the stop at the open: fill at the **open**, not the stop.
- Funding is charged at each symbol's own settlement instants: every settlement `s` with `ts[entry] < s <= ts[exit]` (a settlement exactly at the exit open is charged - conservative). Longs pay positive funding, shorts receive it.
- One position per symbol; `cooldown` bars after an exit; trailing stops are chandelier (extreme -/+ trail x ATR), updated on the close, effective next bar. No stopless entries; minimum risk 15 bps; entry refused if `cost_R = RT_cost / risk_fraction > max_cost_R`.
- Trade statistics (expectancy, PF, bootstrap, G1-G6, G8, G11) use **per-trade net returns at fixed size** over *all signals*, as in the repo. Equity statistics (Sharpe, DD, G5, G7, G9) use the pooled, capped portfolio: size = `risk_pct x equity / risk_fraction`, capped by `lev_cap` per trade, `max_gross` open notional / equity, `max_heat` open risk / equity (a trade that does not fit is skipped, `w = 0`). Equity is marked to market every bar.
- Default sizing: `risk_pct` 0.5% (0.75% on daily books), `lev_cap` 3, `max_gross` 3, `max_heat` 3%, maintenance margin 0.5%.

### 2.2 Weights engine

Target weights are decided on the close of bar t and traded at the open of t+1. Return over a bar = open-to-open. Turnover cost = sum |w_target - w_drifted| x (fee + slippage) = 5.5 bps per unit traded per side. A **band** suppresses re-trades smaller than `band` per asset (a position going to zero or flipping always trades). Funding is charged on held weights. The observation unit for gates G1-G6/G8/G11 is one **invested UTC week** (weekly compounded net return), independent of rebalance triggers; hence n >= 100 means >= 100 invested weeks.

## 3. Mathematics and statistics

Notation: per-trade net return `r = side x (P_exit_eff / P_entry_eff - 1) - 2 x fee - side x sum(funding)` as a fraction of entry notional; risk fraction `f = |P_entry - stop| / P_entry`; `R = r / f`; `cost_R = RT_cost / f`.

**Design arithmetic (before any run).** For a stop of `k` ATR with ATR/price = `a`, the round-trip cost in R is `cost_R = RT / (k a)`. With an assumed annual vol `sigma` for the universe, ATR14 ~ 1.25 x sigma_bar. A strategy is only worth running if its *gross* edge per trade can plausibly exceed `2 x RT` (the G8 breakeven demand): the card of each strategy prints `cost_R` at 11 and 22 bps and the minimum gross edge. These are **assumptions**; the run measures the real ATR.

**Required sample.** To detect a per-trade information ratio `IR` (mean/std of net trade return) one-sided at a = 0.05 with power 0.8: `n = ((z_{0.95} + z_{0.80}) / IR)^2`.

| per-trade IR (mean/std of net trade return) | trades needed (one-sided a=0.05, power 0.8) |
|---|---|
| 0.30 | 69 |
| 0.25 | 99 |
| 0.20 | 155 |
| 0.15 | 275 |
| 0.10 | 618 |

Trades are not independent (overlap, cross-asset clustering, regime), so the *effective* sample is smaller. The pack reports `effective_n = n / (1 + 2 sum_{k=1..K} (1 - k/(K+1)) rho_k)` (K = 10, clipped to [1, n]) and Ljung-Box (10 lags) on the trade series.

### 3.1 Gates (GATES_AND_RULES.md v2, machine-checked in `stats.gate_sheet`)

| Gate | Definition as implemented |
|---|---|
| G1 | Calendar-week **cluster stationary bootstrap** (Politis-Romano; whole entry weeks resampled in blocks of mean length round(k^(1/3)) weeks; B = 2000) of `sum(r)/count`. Pass: 5th percentile (lb95) > 0 bps **and** PF > 1.2. Needs >= 10 trades and >= 8 weekly clusters. |
| G2 | n >= 100 and >= 30 trades per symbol (multi-symbol books). Weights books: n = invested weeks. |
| G3 | (a) purged 70/30 split: train trades must *exit* before the cut, test trades *enter* after it, both PF > 1, n_oos >= 30; (b) 5 purged contiguous folds (trades fully inside a fold), folds with n >= 10 scored, >= 3 scored, >= 70% with PF > 1. |
| G4 | Exit-month buckets with >= 5 trades; >= 6 scored buckets, >= 60% positive, worst bucket (equity fraction) >= -15%. |
| G5 | HAC (Newey-West, 5 lags) regression of daily strategy returns on BTC: pass if alpha t > 2; for **directional** books (|net exposure| / gross > 0.25) pass if total return beats the vol-matched BTC buy-and-hold. |
| G6 | Net result stays > 0 after removing the top max(5, ceil(5%)) trades, the best calendar month, and the best ISO week. |
| G7 | Deflated Sharpe: `DSR = PSR(SR_hat; SR0)`, `SR0 = sqrt(V) x ((1-g) Phi^-1(1-1/N) + g Phi^-1(1-1/(N e)))`, g = Euler-Mascheroni, N = n_trials (ledger + registry configs), V = cross-configuration variance of daily Sharpe over the star grid (else 1/T). **Gating: DSR > 0.95.** Reported alongside: PSR(0), MinTRL, CSCV-PBO, White RC and Hansen SPA p-values, and `alt_route_ok` (PBO < 0.5 and SPA p < 0.05 - the repo's alternative route). |
| G8 | `r_rt = mid_return - funding - cost x (rt / rt_base)` at rt = 11, 14, 22 and 2x gate; breakeven `rt* = rt_base x mean(mid - funding) / mean(cost)`. Pass: PF > 1 at 2x gate cost **and** rt* >= 2 x gate (22 bps RT). (Cost components are scaled proportionally; self-test checks the rt=11 reproduction against the engine to < 2 bps.) |
| G9 | P95 of the stationary-bootstrap max drawdown of the daily MTM equity <= 35%; leverage declared; engine emits MAE; no taken trade with `MAE >= 1/w - maintenance_margin` (w = notional/equity at entry). |
| G10 | `PREREG.json` committed before the run and the holdout locked (flags false by default: **every pre-commit run is a research run, not a verdict**). |
| G11 | If win rate >= 75% it must exceed the breakeven win rate `1/(1+payoff)` by >= 5 pp. |

### 3.2 Metrics reported in every artifact

- **Trade level:** n, win rate, expectancy (bps), median, PF, payoff, skew, kurtosis, top-5% share, best-5 share, effective N, Ljung-Box p, R-multiples, MAE/MFE (and MAE in R), exit reasons, hold bars.
- **Equity level (daily, 365 d/yr):** total return, CAGR, annualised vol, Sharpe, Sortino (downside deviation about 0), max drawdown, Calmar, Ulcer index, CVaR 95/99, tail ratio, skew, kurtosis, drawdown bootstrap (P95, median).
- **Inference:** PSR, DSR, MinTRL (days), n_required, cluster-bootstrap CI, HAC alpha/beta/t, circular-shift **timing null** (400 shifts of the position matrix against asset returns, `p = (1 + #{null >= obs}) / (1 + 400)`), CSCV-PBO (S = 16 blocks, <= 3000 combinations, `PBO = P(logit(rank_oos(best_is)/(N+1)) <= 0)`), White RC and Hansen SPA (stationary bootstrap, B = 1000, SPA recentred at `-sigma sqrt(2 ln ln T / T)`).
- **Robustness:** star-grid neighbours (every +/-1 step), cost stress, breakeven cost, concentration removals, month buckets, purged folds.

### 3.3 Template mechanism cards

Each template states a counterparty, why it is paid, the implementation caveat, a placebo and an ablation. A strategy is only credible if **its placebo fails and its ablation hurts** (`--grid` plus the timing null cover the former; the ablation is a one-line override).

## 4. Template catalogue (28)

### `donchian_trend` - used by A01, A02, A03, A04, A05, A06, A07, A15, G04
- **Logic:** Long when close > max(high[t-N..t-1]) (first bar of the break if `fresh`), optional ER(er_n) >= er_min and volume > vol_mult x SMA20(volume). Mirror for shorts. Stop = close -/+ stop_atr x ATR14 (or opposite side of the box / exit channel, capped at stop_cap_atr). Signal exit = close beyond the N_exit-bar opposite channel.
- **Free parameters (star grid):** `N`, `N_exit`, `stop_atr`
- **Counterparty:** traders who must de-risk or fade moves (stop-outs, funding-paying crowd, liquidation engines feed the move).
- **Why paid:** paid for supplying liquidity to forced sellers/buyers; payoff is right-skewed, win rate low.
- **Implementation caveat:** edge concentrated when path efficiency (ER) is high; absent in ER<0.15 regime.
- **Placebo:** entry signal shifted by +/-N bars; random-side entries with identical stop/trail. **Ablation:** remove ER filter or trail: expectancy must fall. **Expected skew:** positive.

### `breakout_retest` - used by A08
- **Logic:** Arms on the first close beyond the N-bar channel (level L = channel edge). Within W bars, entry on a bar that touches L +/- tol_atr x ATR, closes back on the breakout side and is a bullish/bearish candle. Disarms if close < L - tol x ATR. Stop = min(low since break, L) - stop_buf x ATR.
- **Free parameters (star grid):** `N`, `W`, `tol_atr`
- **Counterparty:** breakout chasers who bought the first print and sell the retest.
- **Why paid:** retest entry has a tighter stop than the raw breakout, so the same drift costs fewer R.
- **Implementation caveat:** gain over plain breakout comes from lower cost_R, not from higher gross edge.
- **Placebo:** retest entry at a random bar inside the W window. **Ablation:** drop the retest requirement -> falls back to donchian_trend. **Expected skew:** positive.

### `ema_pullback` - used by A12, A13, A17
- **Logic:** Trend = EMA(fast) > EMA(slow) and EMA(slow) rising over slope_n bars. Entry on close crossing back above EMA(fast) after a pb-bar low that stayed >= EMA(slow) and dipped >= dip_atr x ATR below EMA(fast). Stop = pullback low - stop_buf x ATR clipped to [stop_min_atr, stop_max_atr]. Exit: close < EMA(slow).
- **Free parameters (star grid):** `fast`, `slow`, `dip_atr`
- **Counterparty:** counter-trend dip-buyers/sellers inside an established trend.
- **Why paid:** pullbacks in persistent trends are cheap entries; stop sits at structure.
- **Implementation caveat:** works only with slope persistence (slope filter on); fails when ER of slow EMA < 0.2.
- **Placebo:** reclaim trigger at random bars inside the trend state. **Ablation:** remove slope/trend state -> sign of edge must vanish. **Expected skew:** positive.

### `keltner_burst` - used by A09, A16
- **Logic:** Close crosses above EMA(n) + k x ATR(n) with ER >= er_min and ATR14/ATR100 >= ar_min (volatility expanding). Stop = stop_atr x ATR. Exit: close back through the EMA midline.
- **Free parameters (star grid):** `n`, `k`, `er_min`
- **Counterparty:** range traders fading the first volatility burst.
- **Why paid:** volatility expansion with high path efficiency tends to continue (vol clustering x autocorrelated flow).
- **Implementation caveat:** stronger when ATR(14)/ATR(100) is high and ER high; zero otherwise.
- **Placebo:** burst signal with ER/ATR conditions shuffled across bars. **Ablation:** remove ER: false-burst losses return. **Expected skew:** positive.

### `trend_tstat` - used by A10, A11, A18
- **Logic:** t-statistic of the OLS slope of log-price over L bars. Enter when t crosses thr_in (2.0-2.5) from below, exit when t < thr_out (hysteresis limits turnover). Stop = stop_atr x ATR.
- **Free parameters (star grid):** `L`, `thr_in`, `thr_out`
- **Counterparty:** slow capital reallocating on lagging information.
- **Why paid:** time-series momentum: a t-stat on the log-price slope is a noise-robust trend measure with hysteresis (2.5 in / 0.5 out) that limits turnover.
- **Implementation caveat:** signal strength monotone in |t|; short side weaker in bull regimes.
- **Placebo:** t-stat computed on permuted (block-shuffled) returns. **Ablation:** drop hysteresis -> turnover up, net down. **Expected skew:** positive.

### `ha_trend` - used by A14
- **Logic:** Heikin-Ashi bars; entry on the m-th consecutive flat-bottom green HA bar (low >= HA-open - tol x ATR). Exit when HA colour flips. Stop = stop_atr x ATR.
- **Free parameters (star grid):** `m`, `stop_atr`
- **Counterparty:** traders selling every pullback in a strong trend.
- **Why paid:** flat-bottom Heikin-Ashi streaks identify one-sided order flow with low noise.
- **Implementation caveat:** requires ER>=0.3 gate; expect negative edge without it.
- **Placebo:** streak counted on shuffled candle colours. **Ablation:** remove ER gate. **Expected skew:** positive.

### `squeeze_release` - used by C04, C05, C06, C14
- **Logic:** Squeeze = Bollinger(n,k_bb) inside Keltner(n,k_kc) ('ttm') or BB width in the bottom q percentile of pct_win bars ('pct'). On release after >= min_len squeeze bars (within `grace` bars), enter in the direction of rising/falling (close - SMA(n)). Stop = stop_atr x ATR.
- **Free parameters (star grid):** `n`, `min_len`, `stop_atr`
- **Counterparty:** vol sellers/market makers short gamma-equivalent exposure into compression.
- **Why paid:** realised-vol compression precedes expansion (vol mean reversion + clustering); direction from momentum at release.
- **Implementation caveat:** effect confined to min_len>=6 squeezes; no effect on short squeezes.
- **Placebo:** release flag shifted in time. **Ablation:** remove momentum direction (random side) -> expectancy ~ -cost. **Expected skew:** positive.

### `compression_break` - used by C07, C08, C09
- **Logic:** Box of the last m bars <= box_atr x ATR(t-1) (optionally ATR14/ATR100 <= ratio_max); box sits in the upper/lower `third` of the prior R-bar range; entry on close beyond the box with close-location >= close_frac. Stop = opposite box edge -/+ stop_buf x ATR.
- **Free parameters (star grid):** `m`, `box_atr`, `R`
- **Counterparty:** range traders and mean-reversion bots inside the box.
- **Why paid:** tight box within the upper/lower third of a prior range = absorption before continuation.
- **Implementation caveat:** location filter (third) must matter; breaks from box centre ~ 0.
- **Placebo:** same break with location filter inverted. **Ablation:** remove location condition. **Expected skew:** positive.

### `vol_expansion_break` - used by C01, C02, C03, C12
- **Logic:** Volatility-regime change + channel break. 'rv_cross': realised-vol percentile >= p_hi after being <= p_lo within k bars; 'atr_expand': ATR up by exp_min vs k bars ago and percentile >= min_rank; 'range_exp': bar range >= rng_atr x ATR with close-location >= clv_min. Entry on close beyond the N-bar channel (first bar only). Stop = stop_atr x ATR.
- **Free parameters (star grid):** `N`, `stop_atr`
- **Counterparty:** liquidity providers priced for the previous low-vol regime.
- **Why paid:** vol regime shift + channel break marks informed flow arriving into thin books.
- **Implementation caveat:** needs percentile cross from <p_lo to >p_hi; effect gone when cross is not required.
- **Placebo:** vol-regime flag circularly shifted. **Ablation:** remove the vol condition -> plain donchian. **Expected skew:** positive.

### `displacement_hold` - used by D13, D14, D18
- **Logic:** Displacement bar: body >= disp_atr x ATR(t-1) and body >= body_frac x range. Its midpoint must hold on closes for hold_min..hold_max bars; entry on a close beyond the micro-consolidation's high/low. Stop = min(midpoint, consolidation low) - stop_buf x ATR.
- **Free parameters (star grid):** `disp_atr`, `hold_max`, `body_frac`
- **Counterparty:** fade-the-impulse traders who sell the displacement bar.
- **Why paid:** a dominant-body bar whose midpoint holds for 1-3 bars signals unfilled demand; entry on break of the micro-consolidation.
- **Implementation caveat:** midpoint-hold must be informative: failures (close below mid) should show negative follow-through.
- **Placebo:** entry after a non-holding displacement. **Ablation:** remove midpoint-hold. **Expected skew:** positive.

### `choch_retest` - used by D01, D02, D03, D04, D16
- **Logic:** Swings confirmed with lag k. Prior up-structure (HH+HL) then a close through the last swing low = bearish CHoCH (optionally with volume-z >= brk_vz and ER <= er_max). Within W bars enter short on a retest of the broken level (touch within tol_atr x ATR, close below it, bearish candle); abort if price reclaims by inv_atr x ATR. Stop = highest high since the break (or swing high) + stop_buf x ATR, capped at stop_cap_atr. Mirror for longs.
- **Free parameters (star grid):** `k`, `W`, `tol_atr`
- **Counterparty:** late participants positioned with the old structure (stops cluster behind the swing).
- **Why paid:** a close through the last opposing swing + retest of the broken level gives a structural stop and a shorter risk than momentum entries.
- **Implementation caveat:** effect should rise when the broken swing has volume (brk_vz) and fall when ER is high.
- **Placebo:** random retest bar inside W after a random swing break. **Ablation:** remove retest (enter on break) -> cost_R rises, edge must fall. **Expected skew:** symmetric.

### `bos_continuation` - used by D05, D06, D07, D15
- **Logic:** 'bos': in confirmed trend structure, close beyond the last swing extreme by dist_atr x ATR(t-1) (first bar only); stop under the last swing low. 'fib': inside the latest leg (>= leg_min_atr x ATR), a bar that dips into the fib_lo..fib_hi retracement zone and closes back with the trend. Exit: close beyond the opposite swing.
- **Free parameters (star grid):** `k`, `dist_atr`, `stop_cap_atr`
- **Counterparty:** traders fading new swing extremes in an established structure.
- **Why paid:** break of structure in trend direction (or fib pullback inside the last leg) continues with stop at the last swing.
- **Implementation caveat:** HTF-aligned entries beat counter-HTF entries.
- **Placebo:** BOS defined on shuffled pivots. **Ablation:** drop HTF alignment. **Expected skew:** positive.

### `fvg_retrace` - used by D08, D09, D10
- **Logic:** 3-bar imbalance (gap >= gap_atr x ATR, middle bar body >= mid_body_atr x ATR), optionally only if a prior-day H/L was swept within sw_lb bars. Entry within W bars when price retraces into the gap and closes back through its midpoint with a confirming candle; zone dies if the bar closes through the far edge. Stop = far edge -/+ stop_buf x ATR.
- **Free parameters (star grid):** `gap_atr`, `W`, `mid_body_atr`
- **Counterparty:** momentum traders who left an imbalance and passive liquidity that re-fills it.
- **Why paid:** 3-bar gap = one-sided aggression; retrace to the gap midpoint with a close back through it filters failed fills.
- **Implementation caveat:** gap size in ATR monotone with outcome; sweep requirement improves expectancy only if the swept level is real (prior-day H/L, lag-1).
- **Placebo:** FVG zones with random location. **Ablation:** remove sweep condition / HTF bias. **Expected skew:** symmetric.

### `order_block_retest` - used by D11, D12, D17
- **Logic:** Displacement bar (body >= disp_atr x ATR and close beyond the lb-bar extreme) marks the last opposite candle within ob_lb bars as the order block. Entry within W bars on a retest of the block that closes back through its midpoint; invalid if close < block low. Stop = block extreme -/+ stop_buf x ATR.
- **Free parameters (star grid):** `disp_atr`, `W`, `ob_lb`
- **Counterparty:** traders who sold/bought the last opposite candle before the displacement.
- **Why paid:** last opposite candle before a structure-breaking displacement marks the zone where the impulse started.
- **Implementation caveat:** requires the displacement to break the lb-bar extreme; fails without it.
- **Placebo:** OB defined as a random candle in the prior ob_lb bars. **Ablation:** remove displacement/BOS requirement. **Expected skew:** symmetric.

### `range_sweep_reversal` - used by E01, E02, E03, E04, E05, E06, E07
- **Logic:** Modes: 'wick' (stop-run beyond the N-bar extreme by >= min_sweep_atr x ATR, close back inside, close-location >= clv_min, >= `touches` prior tests of the level, volume-z >= vz_min), 'failed_break' (close beyond the channel that closes back inside within fb_bars), 'zone' (equal swing highs/lows within zone_tol_atr x ATR with a rejection wick >= wick_min), 'session' (prior-day high/low sweep). Target = range midpoint (or opposite swing). Stop = sweep extreme +/- stop_buf x ATR.
- **Free parameters (star grid):** `N`, `touches`, `vz_min`
- **Counterparty:** breakout traders and stop orders resting beyond equal highs/lows.
- **Why paid:** sweeps of resting liquidity that close back inside leave the sweepers trapped; target = range midpoint.
- **Implementation caveat:** touch count >=2 and volume z>=1 matter; single-touch levels show no effect.
- **Placebo:** sweep defined on levels with <2 touches. **Ablation:** remove close-location/volume condition. **Expected skew:** negative.

### `zscore_fade` - used by F01, F02, F03, F11, F12, F15
- **Logic:** z = (close - ref) / rolling_std(close - ref, z_win) with ref = daily-anchored VWAP, EMA(ref_n) or the ref_n-bar midpoint. Fade when |z| >= z_in and efficiency ratio <= er_max (non-trending regime), optionally with rejection candle and volume-z. Target = ref, signal exit at |z| <= z_out, stop = stop_atr x ATR.
- **Free parameters (star grid):** `z_in`, `z_win`, `er_max`
- **Counterparty:** momentum chasers buying a stretched move.
- **Why paid:** only in low-efficiency regimes (ER<=er_max) deviations from VWAP/EMA mean-revert; elsewhere they are trends.
- **Implementation caveat:** edge present only when ER<=er_max; sign flips above it.
- **Placebo:** same entries with ER gate inverted. **Ablation:** remove ER gate (known to kill: repo 0/N MR). **Expected skew:** negative.

### `rsi_snap` - used by F04, F05, F06
- **Logic:** RSI(rsi_n, default 2) <= lo (or crosses back above lo if `snap`), long only above EMA(trend_n); mirrored for shorts. Exit when RSI >= exit_hi (shorts: <= exit_lo). Stop = stop_atr x ATR.
- **Free parameters (star grid):** `lo`, `trend_n`, `rsi_n`
- **Counterparty:** panic sellers/buyers into short-term extremes inside a long-term trend.
- **Why paid:** Connors-style short-RSI snap-back in the direction of the 100/200-bar trend; negative skew, high win rate.
- **Implementation caveat:** trend-gate on vs off must separate positive from negative.
- **Placebo:** RSI extreme with opposite trend sign. **Ablation:** remove trend gate. **Expected skew:** negative.

### `exhaustion_fade` - used by F07, F08, F13
- **Logic:** k consecutive same-colour candles with shrinking body (and volume); fade at the next close. Target = SMA(mean_n). Stop = k-bar extreme +/- stop_buf x ATR.
- **Free parameters (star grid):** `k`, `mean_n`
- **Counterparty:** late trend followers entering after k same-sign bars.
- **Why paid:** deceleration (shrinking body and volume) after a k-bar streak signals exhaustion; target the 20-bar mean.
- **Implementation caveat:** effect needs deceleration; streaks without it continue.
- **Placebo:** fade streaks without deceleration. **Ablation:** remove deceleration. **Expected skew:** negative.

### `calendar_window` - used by H01, H02, H03, H04, H05
- **Logic:** Entries only at the closing hour / day-of-week / end-of-month windows declared; mode 'fade'/'follow' conditions on the preceding ref_h-hour move normalised by realised vol (|z| >= thr_z), 'long'/'short' are unconditional. Stop = stop_atr x ATR; exits are max_hold / trail only.
- **Free parameters (star grid):** `thr_z`, `ref_h`
- **Counterparty:** thin-liquidity weekend/session flows.
- **Why paid:** scheduled liquidity/volatility regimes (weekend, session opens, month end) shift the sign/size of flow.
- **Implementation caveat:** effect should localise in the declared window and vanish at shifted hours.
- **Placebo:** same rule at hour+/-6 and other weekdays. **Ablation:** remove the window. **Expected skew:** symmetric.

### `funding_fade` - used by G01, G02
- **Logic:** Crowded positioning: funding z-score >= z_in and last funding >= f_min (crowded longs) after a price extension >= ext_atr x ATR above EMA(n_ext) within ext_lb bars, then a cross back under EMA(n_roll). Short (mirror for longs). Target = EMA(n_ext). Stop = extension extreme + stop_buf x ATR, capped.
- **Free parameters (star grid):** `z_in`, `ext_atr`, `n_ext`
- **Counterparty:** crowded perp positioning paying funding.
- **Why paid:** extreme funding z + extended price + rollover below fast EMA = crowd unwinding; funding received on the fade side.
- **Implementation caveat:** effect larger when funding z extreme, smaller on BTC/ETH.
- **Placebo:** funding series circularly shifted. **Ablation:** remove funding condition -> plain extension fade (dead). **Expected skew:** negative.

### `flow_drift` - used by G03, G12
- **Logic:** EMA of taker-buy imbalance, z-scored over z_win; long when z crosses +band from below, price above daily VWAP and no recent opposite cross (guard). Exit when z falls below exit_band. Stop = stop_atr x ATR.
- **Free parameters (star grid):** `n`, `band`, `guard`
- **Counterparty:** passive liquidity absorbing persistent aggressors.
- **Why paid:** persistent taker imbalance (z of EMA) above a band with price above VWAP signals informed aggression; anti-whipsaw guard.
- **Implementation caveat:** HTF-aligned only; imbalance computed on shuffled bars gives ~0.
- **Placebo:** imbalance series circularly shifted. **Ablation:** remove VWAP/guard. **Expected skew:** symmetric.

### `flow_divergence` - used by G05, G06
- **Logic:** Price makes an N-bar high while the rolling CVD (taker imbalance x volume / SMA50(volume)) fails to confirm by >= div_min x its 200-bar std -> short (mirror for longs). Stop = 3-bar extreme +/- stop_buf x ATR.
- **Free parameters (star grid):** `N`, `cvd_win`, `div_min`
- **Counterparty:** breakout buyers into non-confirmed highs (price up, CVD not confirming).
- **Why paid:** price N-bar extreme not confirmed by taker-delta = weak participation.
- **Implementation caveat:** divergence magnitude (div_min) monotone with reversal size.
- **Placebo:** CVD shifted in time. **Ablation:** set div_min=0. **Expected skew:** negative.

### `absorption_reversal` - used by G07
- **Logic:** High-volume (vol-z >= vz_min) narrow bar (range <= rng_max x ATR) with heavy one-sided taker flow (|imbalance| >= imb_min) but the close located against the flow (close-location opposite by >= clv_min) = absorption; trade against the flow. Stop = bar extreme +/- stop_buf x ATR.
- **Free parameters (star grid):** `vz_min`, `rng_max`, `imb_min`
- **Counterparty:** aggressors hitting resting passive size.
- **Why paid:** high volume + narrow range + one-sided taker imbalance with close against the imbalance = absorption.
- **Implementation caveat:** requires vz>=2 and narrow range; imbalance alone is noise.
- **Placebo:** same without narrow-range condition. **Ablation:** remove vz/range condition. **Expected skew:** negative.

### `lead_lag` - used by G08, G09
- **Logic:** BTC moves m bars by >= thr_z sigma; the follower's beta-expected move minus its realised move, normalised by its own sigma, >= gap_min -> trade the follower in BTC's direction (first bar only). Stop = stop_atr x ATR.
- **Free parameters (star grid):** `m`, `thr_z`, `gap_min`
- **Counterparty:** slower alt market makers re-quoting after BTC moves.
- **Why paid:** BTC impulse transmits to beta-adjusted laggards with delay of a few bars.
- **Implementation caveat:** effect decays with m and with asset liquidity (larger for smaller alts).
- **Placebo:** lead series circularly shifted. **Ablation:** set gap_min=0. **Expected skew:** symmetric.

### `xs_factor` - used by B01, B02, B03, B04, B05, B06, B07, B08, B09, C13, G10, G11
- **Logic:** Weights-mode. At each rebalance (every `reb` bars) rank eligible assets by a factor (mom, mom_ra, resid_mom, high_prox, lowvol, lowbeta, max_eff, reversal, carry, taker_flow, vol_trend, vol_surprise); long top-k / short bottom-k (or long-only), inverse-vol or equal weights per leg, optional beta-neutral leg scaling (clip 0.5-2), optional absolute/symmetric momentum gate, optional vol target (correlation-adjusted) and gross cap. Trade only moves of >= `band` weight (absolute weight difference).
- **Free parameters (star grid):** `L`, `k`, `reb`
- **Counterparty:** the other side of the cross-sectional rank (investors anchored on absolute not relative performance).
- **Why paid:** relative rank factors are low-beta by construction; the only validated survivor in the repo (MP-18) is of this class.
- **Implementation caveat:** long-leg minus short-leg spread monotone across rank buckets; effect not concentrated in one asset.
- **Placebo:** ranks shuffled across assets each rebalance. **Ablation:** remove beta-neutralisation / vol weighting. **Expected skew:** symmetric.

### `tsmom_vt` - used by B10, B11
- **Logic:** Weights-mode. Per-asset time-series momentum z = ROC(L) / (sigma x sqrt(L)); long when z >= thr_in, short when z <= -thr_in (unless long-only), flat when it falls back through thr_out. Position = sign x min(w_max, asset_vol_target / sigma), equal-risk across assets, gross-capped.
- **Free parameters (star grid):** `L`, `thr_in`, `asset_vt`
- **Counterparty:** slow reallocators and vol-insensitive leverage.
- **Why paid:** time-series momentum with volatility targeting stabilises risk and cuts crash exposure.
- **Implementation caveat:** sign of |z| entry matters; outcomes monotone in z bucket.
- **Placebo:** signal sign randomised per asset. **Ablation:** remove vol targeting / hysteresis. **Expected skew:** positive.

### `pairs_spread` - used by F09, F10, F14
- **Logic:** Weights-mode. Rolling level regression log A on log B (beta_win); z of the residual; enter at |z| >= z_in only if the AR(1) half-life is within [hl_min, hl_max] bars and beta > 0.2; exit at |z| <= z_out, stop at |z| >= z_stop, time stop t_mult x half-life. Beta-weighted legs, equal pair gross.
- **Free parameters (star grid):** `z_in`, `beta_win`, `hl_max`
- **Counterparty:** relative-value flows that over-extend one leg.
- **Why paid:** residual of a rolling level regression with finite half-life mean-reverts; half-life gate removes non-stationary pairs.
- **Implementation caveat:** edge confined to pairs passing the HL gate; cointegration was 0/15 in the repo, so this must be proven pair by pair.
- **Placebo:** pair partners shuffled. **Ablation:** remove HL gate. **Expected skew:** negative.

### `managed_beta` - used by C10, C11
- **Logic:** Weights-mode. Per-asset long exposure = clip(target_vol / realised_vol(vol_win), 0, cap) if close > EMA(trend_n) else 0; equal split across assets. A volatility-managed, trend-gated beta book, not an alpha claim.
- **Free parameters (star grid):** `target_vol`, `trend_n`, `vol_win`
- **Counterparty:** investors who hold constant exposure through vol spikes.
- **Why paid:** inverse-vol scaling plus 200-bar trend gate lowers drawdown for the same average beta (vol-managed portfolio).
- **Implementation caveat:** benefit appears in drawdown/CVaR, not in mean; G5 is vs vol-matched buy and hold.
- **Placebo:** vol estimate shifted forward (look-ahead control, must NOT be used live). **Ablation:** remove trend gate. **Expected skew:** positive.

### 4.1 Filter stack

- `htf`: closed-bar higher-timeframe EMA trend sign (long needs close > EMA, short needs <); optional slope agreement. Lag-1 closed HTF bar only (audit A1 class).
- `regime`: market-regime asset(s) (default BTC daily EMA200): modes with / bull_only / bear_only.
- `atr_pct`: ATR/price percentile (rolling win bars) within [lo, hi] - avoids dead and panic volatility.
- `er`: Kaufman efficiency ratio (n) within [lo, hi] - trend vs chop gate.
- `vol_z`: volume z-score (n) >= min.
- `flow`: taker-imbalance EMA z-score agrees with the trade side (>= z_min).
- `funding`: blocks entries into crowded funding (long blocked if funding z > z_max; short blocked if z < -z_max).
- `hours`: entry only when the bar's closing UTC hour is in the list.
- `dow`: entry only on listed UTC weekdays (Mon=0).

## 5. Universes

| name | symbols | members | assumed annual vol (design only) | assumed effective breadth |
|---|---|---|---|---|
| BTC | 1 | BTC | 0.5 | 1.0 |
| CORE3 | 3 | BTC, ETH, SOL | 0.6 | 1.5 |
| MAJ5 | 5 | BTC, ETH, SOL, XRP, BNB | 0.6 | 2.0 |
| MAJ8 | 8 | BTC, ETH, SOL, XRP, BNB, ADA, DOGE, AVAX | 0.7 | 2.5 |
| LIQ12 | 12 | BTC, ETH, SOL, XRP, BNB, ADA, DOGE, AVAX, LINK, NEAR, SUI, HYPE | 0.8 | 3.0 |
| FLOW7 | 7 | BTC, ETH, SOL, XRP, SUI, HYPE, JUP | 0.8 | 2.5 |

Effective breadth is the number of independent bets the universe plausibly gives (crypto cross-correlation is high), used only to size expectations: `n_effective ~ n / breadth_overlap`. FLOW7 = names with funding and taker-flow history.

## 6. Index of the 100

| id | name | template | tf | universe | side | configs | prior |
|---|---|---|---|---|---|---|---|
| A01 | Donchian-120 slow trend, 4h pooled | `donchian_trend` | 4h | MAJ8 | both | 7 | med |
| A02 | Donchian-168/72 1h pooled (168-bar breakout rewrite) | `donchian_trend` | 1h | LIQ12 | both | 7 | med |
| A03 | Turtle 55/20 daily | `donchian_trend` | 1d | MAJ8 | both | 7 | med |
| A04 | Donchian-48 + volume thrust, HTF-slope aligned | `donchian_trend` | 1h | LIQ12 | both | 7 | low |
| A05 | Donchian-48 with 1d trend and BTC regime | `donchian_trend` | 1h | LIQ12 | both | 7 | low |
| A06 | Cross-asset confirmed Donchian-36 (BTC and ETH bullish) | `donchian_trend` | 1h | LIQ12 | long | 7 | low |
| A07 | Box breakout-48, structural stop, fixed 2R | `donchian_trend` | 1h | LIQ12 | both | 5 | low |
| A08 | Breakout then retest continuation | `breakout_retest` | 1h | LIQ12 | both | 7 | low |
| A09 | Keltner burst with efficiency gate | `keltner_burst` | 1h | LIQ12 | both | 7 | low |
| A10 | t-stat trend 4h (hysteresis) | `trend_tstat` | 4h | MAJ8 | both | 7 | low |
| A11 | t-stat trend daily | `trend_tstat` | 1d | LIQ12 | both | 5 | med |
| A12 | EMA20/100 pullback reclaim, 1h | `ema_pullback` | 1h | MAJ8 | both | 7 | low |
| A13 | EMA21/89 pullback reclaim, 4h | `ema_pullback` | 4h | LIQ12 | both | 7 | low |
| A14 | Heikin-Ashi flat-bottom x3, 4h | `ha_trend` | 4h | LIQ12 | both | 5 | low |
| A15 | Bear-regime short breakouts, 4h | `donchian_trend` | 4h | LIQ12 | short | 7 | med |
| A16 | Keltner burst 4h, funding-gated | `keltner_burst` | 4h | FLOW7 | both | 7 | low |
| A17 | Daily EMA10/50 pullback | `ema_pullback` | 1d | MAJ8 | both | 7 | low |
| A18 | High-threshold t-stat 1h, low turnover | `trend_tstat` | 1h | LIQ12 | both | 7 | low |
| B01 | XS momentum, MP-18 lineage (beta-neutral, inverse-vol) | `xs_factor` | 1h | LIQ12 | both | 7 | high |
| B02 | XS risk-adjusted momentum, 4h | `xs_factor` | 4h | LIQ12 | both | 7 | high |
| B03 | XS 30-day momentum skip-1d, daily | `xs_factor` | 1d | LIQ12 | both | 7 | high |
| B04 | XS residual momentum (BTC-beta removed) | `xs_factor` | 1d | LIQ12 | both | 7 | high |
| B05 | XS proximity to 90-day high | `xs_factor` | 1d | LIQ12 | both | 7 | med |
| B06 | BAB-style low-beta minus high-beta (beta-neutral) | `xs_factor` | 1d | LIQ12 | both | 7 | med |
| B07 | XS lottery (MAX) effect | `xs_factor` | 1d | LIQ12 | both | 7 | med |
| B08 | XS funding carry gated by momentum | `xs_factor` | 4h | FLOW7 | both | 7 | med |
| B09 | Volume-conditioned short-term reversal | `xs_factor` | 1h | LIQ12 | both | 7 | low |
| B10 | TSMOM daily, vol-targeted (40% per asset) | `tsmom_vt` | 1d | MAJ8 | both | 7 | med |
| B11 | TSMOM 168h vol-targeted, BTC/ETH/SOL | `tsmom_vt` | 1h | CORE3 | both | 7 | med |
| C01 | ATR-expansion Donchian-96, rank-gated | `vol_expansion_break` | 1h | LIQ12 | both | 7 | low |
| C02 | RV-regime cross + Donchian-30, 1h | `vol_expansion_break` | 1h | LIQ12 | both | 7 | low |
| C03 | RV-regime cross + Donchian-20, 4h | `vol_expansion_break` | 4h | LIQ12 | both | 7 | low |
| C04 | TTM squeeze release, 1h | `squeeze_release` | 1h | LIQ12 | both | 7 | low |
| C05 | BB-width decile squeeze, 4h | `squeeze_release` | 4h | LIQ12 | both | 7 | low |
| C06 | Squeeze rank-breakout with EMA exit, 1h | `squeeze_release` | 1h | LIQ12 | both | 7 | low |
| C07 | Compression box inside prior range, 1h | `compression_break` | 1h | LIQ12 | both | 7 | low |
| C08 | ATR compression -> expansion bar, 1h | `compression_break` | 1h | LIQ12 | both | 7 | low |
| C09 | Compression box, 4h | `compression_break` | 4h | LIQ12 | both | 7 | low |
| C10 | Vol-managed BTC beta with 200-day filter | `managed_beta` | 1d | BTC | both | 7 | med |
| C11 | Vol-managed majors basket | `managed_beta` | 1d | MAJ5 | both | 7 | med |
| C12 | Range-expansion bar with 10-bar break | `vol_expansion_break` | 1h | LIQ12 | both | 7 | low |
| C13 | XS vol-expansion (vol-trend) factor | `xs_factor` | 1d | LIQ12 | both | 5 | low |
| C14 | Daily macro squeeze release | `squeeze_release` | 1d | MAJ5 | both | 7 | low |
| D01 | CHoCH retest with ATR-percentile band, 1h pooled | `choch_retest` | 1h | LIQ12 | both | 7 | low |
| D02 | CHoCH retest, 4h pooled | `choch_retest` | 4h | LIQ12 | both | 7 | low |
| D03 | CHoCH retest with volume and ER bounds | `choch_retest` | 1h | LIQ12 | both | 7 | low |
| D04 | Bullish CHoCH retest, long-only, BTC bull regime | `choch_retest` | 1h | LIQ12 | long | 7 | low |
| D05 | Break of structure continuation (BOS), 1h | `bos_continuation` | 1h | LIQ12 | both | 7 | low |
| D06 | Fib pullback inside last leg (38-62%), 1h | `bos_continuation` | 1h | LIQ12 | both | 7 | low |
| D07 | MTF-aligned BOS (1h trigger, 4h slope, 1d BTC) | `bos_continuation` | 1h | LIQ12 | both | 7 | low |
| D08 | Sweep + FVG retrace, HTF-level, 1h | `fvg_retrace` | 1h | LIQ12 | both | 7 | low |
| D09 | Sweep + FVG retrace, 15m (cost-gate test) | `fvg_retrace` | 15m | MAJ5 | both | 7 | low |
| D10 | FVG retrace, 4h with 1d trend | `fvg_retrace` | 4h | LIQ12 | both | 7 | low |
| D11 | Order-block retest, 1h | `order_block_retest` | 1h | LIQ12 | both | 7 | low |
| D12 | Order-block retest, 4h | `order_block_retest` | 4h | LIQ12 | both | 7 | low |
| D13 | Displacement + midpoint hold + consolidation break, 1h | `displacement_hold` | 1h | LIQ12 | both | 7 | low |
| D14 | Displacement + midpoint hold, 4h | `displacement_hold` | 4h | LIQ12 | both | 7 | low |
| D15 | BOS continuation 4h, BTC-regime aligned | `bos_continuation` | 4h | LIQ12 | both | 7 | low |
| D16 | CHoCH retest, daily majors | `choch_retest` | 1d | MAJ8 | both | 7 | low |
| D17 | Order-block retest, funding-gated | `order_block_retest` | 1h | FLOW7 | both | 7 | low |
| D18 | Displacement hold, long-only in BTC bull regime | `displacement_hold` | 1h | LIQ12 | long | 7 | low |
| E01 | Two-touch range sweep, 1h | `range_sweep_reversal` | 1h | LIQ12 | both | 6 | low |
| E02 | Failed breakout reversal, 1h | `range_sweep_reversal` | 1h | LIQ12 | both | 5 | low |
| E03 | Zone rejection (two close pivots + wick), 1h | `range_sweep_reversal` | 1h | LIQ12 | both | 7 | low |
| E04 | Prior-day high/low sweep in the London/US window | `range_sweep_reversal` | 1h | LIQ12 | both | 5 | low |
| E05 | Wick sweep, 4h | `range_sweep_reversal` | 4h | LIQ12 | both | 7 | low |
| E06 | Failed breakout reversal, 4h majors | `range_sweep_reversal` | 4h | MAJ8 | both | 3 | low |
| E07 | Wick sweep confirmed by taker flow | `range_sweep_reversal` | 1h | FLOW7 | both | 7 | low |
| F01 | VWAP z-fade in low-efficiency regimes, 1h | `zscore_fade` | 1h | MAJ8 | both | 7 | low |
| F02 | EMA50 z-fade, 4h | `zscore_fade` | 4h | LIQ12 | both | 7 | low |
| F03 | VWAP z-fade, funding-aware | `zscore_fade` | 1h | FLOW7 | both | 7 | low |
| F04 | RSI-2 / EMA200 snap-back, daily | `rsi_snap` | 1d | MAJ8 | both | 7 | low |
| F05 | RSI-3 snap-back, 4h | `rsi_snap` | 4h | LIQ12 | both | 7 | low |
| F06 | RSI-14 30/70 in range regimes, 1h | `rsi_snap` | 1h | MAJ5 | both | 7 | low |
| F07 | Streak exhaustion fade, 1h | `exhaustion_fade` | 1h | LIQ12 | both | 5 | low |
| F08 | Streak exhaustion fade, 4h | `exhaustion_fade` | 4h | LIQ12 | both | 5 | low |
| F09 | Pairs spread (6 pairs), 1h | `pairs_spread` | 1h | LIQ12 | both | 7 | low |
| F10 | Pairs spread (6 pairs), 4h | `pairs_spread` | 4h | LIQ12 | both | 7 | low |
| F11 | Range-midpoint fade at ER<0.25, 1h | `zscore_fade` | 1h | LIQ12 | both | 7 | low |
| F12 | EMA20 z-fade with rejection, 1h | `zscore_fade` | 1h | LIQ12 | both | 7 | low |
| F13 | Streak exhaustion fade, daily | `exhaustion_fade` | 1d | MAJ8 | both | 5 | low |
| F14 | Pairs spread (6 pairs), daily | `pairs_spread` | 1d | LIQ12 | both | 7 | low |
| F15 | Capitulation fade (volume climax), 1h | `zscore_fade` | 1h | LIQ12 | both | 7 | low |
| G01 | Funding-extreme fade with rollover, 1h | `funding_fade` | 1h | FLOW7 | both | 7 | med |
| G02 | Funding-extreme fade, 4h | `funding_fade` | 4h | FLOW7 | both | 7 | med |
| G03 | Taker-flow drift bands, 1h | `flow_drift` | 1h | FLOW7 | both | 7 | low |
| G04 | Donchian-48 with taker-flow confirmation | `donchian_trend` | 1h | FLOW7 | both | 7 | low |
| G05 | Price/CVD divergence, 1h | `flow_divergence` | 1h | FLOW7 | both | 7 | low |
| G06 | Price/CVD divergence, 4h | `flow_divergence` | 4h | FLOW7 | both | 7 | low |
| G07 | Absorption reversal, 1h | `absorption_reversal` | 1h | FLOW7 | both | 7 | low |
| G08 | BTC->alt lead-lag, 1h | `lead_lag` | 1h | LIQ12 | both | 7 | low |
| G09 | BTC->alt lead-lag, 4h | `lead_lag` | 4h | LIQ12 | both | 7 | low |
| G10 | XS taker-flow rank, 4h | `xs_factor` | 4h | FLOW7 | both | 7 | low |
| G11 | XS volume-surprise (attention) rank, daily | `xs_factor` | 1d | LIQ12 | both | 7 | low |
| G12 | Taker-flow drift, 4h | `flow_drift` | 4h | FLOW7 | both | 7 | low |
| H01 | Weekend move fade (Sun 22:00 UTC) | `calendar_window` | 1h | MAJ8 | both | 5 | low |
| H02 | Sunday-night reversal, long-only | `calendar_window` | 1h | MAJ8 | long | 5 | low |
| H03 | US cash-open impulse follow | `calendar_window` | 1h | LIQ12 | both | 5 | low |
| H04 | Turn-of-month long bias | `calendar_window` | 1h | MAJ5 | both | 1 | low |
| H05 | UTC-daily-open drift follow | `calendar_window` | 1h | LIQ12 | both | 5 | low |

## 7. Old rank -> new strategies (coverage asserted)

Old figures are the legacy in-sample artifact numbers (selection-biased, n shown); they are context for what was replaced, **not** evidence for the new strategies.

| old # | old strategy | market | old n | old PF (IS) | rewritten as |
|---|---|---|---|---|---|
| 1 | botstrat | SPXUSDT 1h | 31 | 3.079 | A07 |
| 2 | qs096 | HYPEUSDT 1h | 68 | 2.609 | D01, D04 |
| 3 | 168-bar breakout | BTCUSDT 1h | 161 | 2.545 | A01, A02 |
| 4 | QS-040 Price displacement with continuation | SUIUSDT 1h | 50 | 2.389 | D13, D14, D18 |
| 5 | S02 Donchian + Flow Breakout | QQQ 1d | 39 | 2.192 | G04 |
| 6 | S10 Vol-Targeted Time-Series Momentum | XRPUSDT 1h | 173 | 1.755 | B11 |
| 7 | QS-037 Compression inside a prior range | ETHUSDT 1h | 122 | 1.728 | C07, C09 |
| 8 | QS-023 Realized-volatility regime breakout | ETHUSDT 1h | 50 | 1.688 | C02, C03 |
| 9 | smqe11 | SUIUSDT 1h | 53 | 1.675 | G05, G06 |
| 10 | Keltner con RSI | HYPEUSDT 1h | 128 | 1.602 | A09, A16 |
| 11 | QS-040 Price displacement with continuation | ETHUSDT 1h | 57 | 1.597 | D13, D14 |
| 12 | S10 Vol-Targeted Time-Series Momentum | SOLUSDT 1h | 176 | 1.59 | B11 |
| 13 | 17_atr_vol_breakout | ETHUSDT 1h | 388 | 1.586 | C01 |
| 14 | S02 Donchian + Flow Breakout | XRPUSDT 1h | 227 | 1.584 | G04 |
| 15 | QS-022 Bollinger Band squeeze breakout | HYPEUSDT 1h | 121 | 1.569 | C05 |
| 16 | qs096 | SUIUSDT 1h | 148 | 1.497 | D01, D04 |
| 17 | Sunday-to-Monday reversion | ETHUSDT 1h | 128 | 1.453 | H02 |
| 18 | QS-030 Breakout filtered by higher-timeframe regime | ETHUSDT 1h | 118 | 1.448 | A05 |
| 19 | S01 Taker-Flow Drift Bands | QQQ 1d | 81 | 1.427 | G03, G12 |
| 20 | smqe11 | SOLUSDT 1h | 84 | 1.424 | G05 |
| 21 | S05 HTF Trend Pullback (RSI-2) | QQQ 1d | 99 | 1.411 | A12, A17, F04 |
| 22 | QS-021 ATR compression followed by expansion | BTCUSDT 1h | 85 | 1.402 | C08 |
| 23 | QS-025 Donchian breakout with volume confirmation | SOLUSDT 1h | 240 | 1.399 | A04 |
| 24 | QS-033 Confirmed change-of-character reversal | SOLUSDT 1h | 180 | 1.399 | D03, D16 |
| 25 | QS-021 ATR compression followed by expansion | SOLUSDT 1h | 51 | 1.392 | C08 |
| 26 | QS-029 Breakout with retest confirmation | SOLUSDT 1h | 351 | 1.389 | A08 |
| 27 | Donchian breakout | BTCUSDT 1h | 430 | 1.371 | A01, A03 |
| 28 | EMA cross | ETHUSDT 1h | 1134 | 1.358 | A10, A11, A12, A13 |
| 29 | QS-030 Breakout filtered by higher-timeframe regime | SOLUSDT 1h | 138 | 1.347 | A05 |
| 30 | 1 01_liq_fvg | SOLUSDT 15m | 61 | 1.332 | D08, D09, D10 |
| 31 | qs096 | DOGEUSDT 1h | 241 | 1.318 | D01 |
| 32 | QS-039 Multi-timeframe structural alignment | ETHUSDT 1h | 210 | 1.307 | D07, D15 |
| 33 | S46 weekend-gap fade | BTCUSDT 1h | 60 | 1.303 | H01 |
| 34 | QS-033 Confirmed change-of-character reversal | HYPEUSDT 1h | 117 | 1.298 | D03 |
| 35 | QS-033 Confirmed change-of-character reversal | SUIUSDT 1h | 155 | 1.29 | D03 |
| 36 | QS-035 Range sweep and reversal | SOLUSDT 1h | 137 | 1.29 | E01, E05, E07 |
| 37 | qs096 | XRPUSDT 1h | 286 | 1.275 | D01 |
| 38 | qs096 | SOLUSDT 1h | 269 | 1.273 | D01 |
| 39 | Hour-of-day filter | JUPUSDT 1h | 97 | 1.265 | H03, H05 |
| 40 | Regression slope | SOLUSDT 1h | 1096 | 1.258 | A10, A18 |
| 41 | QS-038 Momentum exhaustion reversal | SUIUSDT 5m | 33 | 1.253 | F07, F08, F13 |
| 42 | Range expansion | SOLUSDT 1h | 533 | 1.249 | C12 |
| 43 | QS-023 Realized-volatility regime breakout | SUIUSDT 1h | 48 | 1.243 | C02, C03 |
| 44 | card=ETHUSDT | ETHUSDT 1h | 306 | 1.234 | A06 |
| 45 | QS-025 Donchian breakout with volume confirmation | SUIUSDT 1h | 226 | 1.226 | A04 |
| 46 | S10 Vol-Targeted Time-Series Momentum | ETHUSDT 1h | 181 | 1.224 | B11 |
| 47 | QS-022 Bollinger Band squeeze breakout | SOLUSDT 1h | 177 | 1.22 | C05 |
| 48 | rsimr | SOLUSDC 1h | 60 | 1.217 | F02, F06, F12 |
| 49 | 17_atr_vol_breakout | XRPUSDT 1h | 361 | 1.209 | C01 |
| 50 | QS-023 Realized-volatility regime breakout | ETHUSDT 5m | 161 | 1.207 | C02 |
| 51 | card=SUIUSDT | SUIUSDT 1h | 295 | 1.192 | A06 |
| 52 | S02 Donchian + Flow Breakout | SUIUSDT 1h | 240 | 1.191 | G04 |
| 53 | S03 Squeeze Release | XRPUSDT 1h | 196 | 1.188 | C04 |
| 54 | card=HYPEUSDT | HYPEUSDT 1h | 162 | 1.181 | A06 |
| 55 | qs096 | ETHUSDT 1h | 309 | 1.176 | D01 |
| 56 | qs096 | NEARUSDT 1h | 279 | 1.173 | D01 |
| 57 | QS-025 Donchian breakout with volume confirmation | HYPEUSDT 1h | 144 | 1.171 | A04 |
| 58 | QS-023 Realized-volatility regime breakout | SOLUSDT 1h | 44 | 1.16 | C02 |
| 59 | ds1 | HYPEUSDT 1h | 407 | 1.15 | B10 |
| 60 | S02 Donchian + Flow Breakout | ETHUSDT 1h | 249 | 1.15 | G04 |
| 61 | QS-039 Multi-timeframe structural alignment | SUIUSDT 1h | 234 | 1.136 | D07 |
| 62 | S10 Vol-Targeted Time-Series Momentum | SUIUSDT 1h | 167 | 1.133 | B11 |
| 63 | S10 Vol-Targeted Time-Series Momentum | HYPEUSDT 1h | 121 | 1.13 | B11 |
| 64 | S07 Funding Extreme Fade | ETHUSDT 1h | 34 | 1.126 | G01, G02 |
| 65 | qs096 | NVDAUSDT 15m | 85 | 1.116 | D02 |
| 66 | S02 Donchian + Flow Breakout | HYPEUSDT 1h | 177 | 1.109 | G04 |
| 67 | ds7 | SPXUSDT 1h | 296 | 1.108 | F04, F05 |
| 68 | QS-025 Donchian breakout with volume confirmation | ETHUSDT 1h | 277 | 1.106 | A04 |
| 69 | QS-030 Breakout filtered by higher-timeframe regime | SOLUSDT 15m | 595 | 1.097 | A05 |
| 70 | S02 Donchian + Flow Breakout | JUPUSDT 1h | 243 | 1.096 | G04 |
| 71 | 1 01_liq_fvg | XRPUSDT 1h | 172 | 1.094 | D08 |
| 72 | S03 Squeeze Release | HYPEUSDT 1h | 111 | 1.092 | C04 |
| 73 | QS-030 Breakout filtered by higher-timeframe regime | SUIUSDT 1h | 134 | 1.091 | A05 |
| 74 | QS-030 Breakout filtered by higher-timeframe regime | HYPEUSDT 15m | 221 | 1.089 | A05 |
| 75 | 13_vwap_fade | SOLUSDT 15m | 17850 | 1.077 | F01, F02, F03, F15 |
| 76 | S5 Heikin-Ashi trend | SUIUSDT 4h | 110 | 1.077 | A14 |
| 77 | QS-032 Trend structure continuation | SUIUSDT 1h | 199 | 1.077 | D06 |
| 78 | 15_squeeze_rank_breakout | SOLUSDT 1h | 684 | 1.076 | C06 |
| 79 | QS-030 Breakout filtered by higher-timeframe regime | SUIUSDT 5m | 431 | 1.075 | A05 |
| 80 | QS-028 Failed breakout reversal | ETHUSDT 1h | 403 | 1.07 | E02, E06 |
| 81 | QS-023 Realized-volatility regime breakout | HYPEUSDT 15m | 108 | 1.065 | C02 |
| 82 | 17_atr_vol_breakout | BTCUSDT 1h | 434 | 1.063 | C01 |
| 83 | QS-037 Compression inside a prior range | ETHUSDT 15m | 359 | 1.062 | C07 |
| 84 | cvrmd | XRPUSDT 1h | 99 | 1.06 | G05 |
| 85 | QS-034 Support/resistance rejection | SUIUSDT 1h | 197 | 1.06 | E03 |
| 86 | QS-039 Multi-timeframe structural alignment | HYPEUSDT 1h | 149 | 1.058 | D07 |
| 87 | S03 Squeeze Release | JUPUSDT 1h | 172 | 1.056 | C04 |
| 88 | QS-028 Failed breakout reversal | BTCUSDT 5m | 248 | 1.055 | E02 |
| 89 | QS-040 Price displacement with continuation | SUIUSDT 15m | 165 | 1.052 | D13 |
| 90 | QS-031 Confirmed swing-high/swing-low breakout | SOLUSDT 1h | 384 | 1.052 | D05, D15 |
| 91 | S02 Donchian + Flow Breakout | SOLUSDT 1h | 269 | 1.051 | G04 |
| 92 | qs096 | AVAXUSDT 1h | 255 | 1.049 | D01 |
| 93 | 16_ttm_squeeze | XRPUSDT 1h | 3396 | 1.048 | C04, C14 |
| 94 | 1 01_liq_fvg | SOLUSDT 1h | 36 | 1.046 | D08 |
| 95 | S01 Taker-Flow Drift Bands | SUIUSDT 1h | 292 | 1.045 | G03, G12 |
| 96 | S07 Funding Extreme Fade | SUIUSDT 1h | 40 | 1.036 | G01, G02 |
| 97 | QS-025 Donchian breakout with volume confirmation | SUIUSDT 5m | 311 | 1.035 | A04 |
| 98 | QS-025 Donchian breakout with volume confirmation | SUIUSDT 15m | 510 | 1.03 | A04 |
| 99 | QS-028 Failed breakout reversal | SUIUSDT 1h | 152 | 1.029 | E02 |
| 100 | QS-037 Compression inside a prior range | SUIUSDT 1h | 145 | 1.029 | C07 |

## 8. The 100 strategy cards

Standard kill rule for every card: *Drop the hypothesis if, on DEV, G1 lower bound <= 0 bps, or any +/-1-step neighbour has PF < 1, or G8 fails at 2x cost, or the circular-shift timing null gives p > 0.10.*  Standard sizing: `risk_pct=0.005`, `lev_cap=3`, `max_gross=3`, `max_heat=0.03`, `maint_margin=0.005` (cards list only deviations). `Design arithmetic` uses assumed vol and is not a result.

### Family A - Trend / breakout (18)

#### A01 - Donchian-120 slow trend, 4h pooled
`donchian_trend` | 4h | MAJ8 (8 symbols) | side both | event-mode | prior **med**
- **Thesis:** 20-day closing-high breaks on 4h, kept only when path efficiency is high; slow channel + chandelier trail puts cost under 0.1R and keeps positive skew.
- **Parameters:** `N=120`, `N_exit=40`, `stop_atr=3`, `er_min=0.25`, `er_n=30`
- **Exits / entry guards:** `cooldown=6`, `max_cost_R=0.25`, `trail_atr=3.5`
- **Star grid (7 configs):** `N` in [90,120,160]; `N_exit` in [30,40,53]; `stop_atr` in [2.25,3,3.99]
- **Design arithmetic:** assumed ATR ~ 187.0 bps, stop ~ 560.9 bps -> cost 0.02R at 11 bps RT, 0.039R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #3 (168-bar breakout, BTCUSDT 1h), #27 (Donchian breakout, BTCUSDT 1h)
- **Change:** 168/72 single-asset 1h and 55/20 -> 120/40 on 4h pooled over MAJ8; adds ER gate, chandelier trail, cost gate; stop 2.5/3.0 -> 3.0 ATR.

#### A02 - Donchian-168/72 1h pooled (168-bar breakout rewrite)
`donchian_trend` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **med**
- **Thesis:** The repo's nearest candidate (168-bar BTC 1h breakout) re-posed on 12 names so n>=100 and >=30/symbol are reachable, with ER and ATR-percentile gates instead of a single-market fit.
- **Parameters:** `N=168`, `N_exit=72`, `stop_atr=3`, `er_min=0.2`, `er_n=48`
- **Filters:** `atr_pct` `n=14`, `win=720`, `lo=0.25`, `hi=0.9`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`
- **Star grid (7 configs):** `N` in [126,168,223]; `N_exit` in [54,72,96]; `stop_atr` in [2.25,3,3.99]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 320.5 bps -> cost 0.034R at 11 bps RT, 0.069R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #3 (168-bar breakout, BTCUSDT 1h)
- **Change:** BTC-only (selection-contaminated) -> pooled LIQ12; stop 2.5 -> 3.0 ATR; ER>=0.2 and ATR percentile in [0.25,0.9]; neighbours must all pass.

#### A03 - Turtle 55/20 daily
`donchian_trend` | 1d | MAJ8 (8 symbols) | side both | event-mode | prior **med**
- **Thesis:** Daily 55/20 channel is the lowest-turnover trend rule available; cost is negligible relative to the move, the binding constraint is sample size and breadth (~2.5).
- **Parameters:** `N=55`, `N_exit=20`, `stop_atr=2`
- **Exits / entry guards:** `cooldown=2`, `max_cost_R=0.25`
- **Sizing:** `risk_pct=0.0075`
- **Star grid (7 configs):** `N` in [41,55,73]; `N_exit` in [15,20,27]; `stop_atr` in [1.5,2,2.66]
- **Design arithmetic:** assumed ATR ~ 458.0 bps, stop ~ 916.0 bps -> cost 0.012R at 11 bps RT, 0.024R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #27 (Donchian breakout, BTCUSDT 1h)
- **Change:** 1h 55/20 (cost-dominated) -> daily bars; ATR stop 3 -> 2 daily ATR; risk 0.75% per trade.
- **Note:** n will be small: MinTRL must be read before any verdict.

#### A04 - Donchian-48 + volume thrust, HTF-slope aligned
`donchian_trend` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Breakouts accompanied by >1.5x average volume and a rising 4h EMA50 carry participation that plain breaks lack.
- **Parameters:** `N=48`, `N_exit=16`, `stop_atr=2`, `vol_mult=1.5`
- **Filters:** `htf` `tf=4h`, `ema=50`, `slope=True`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`
- **Star grid (7 configs):** `N` in [36,48,64]; `N_exit` in [12,16,21]; `stop_atr` in [1.5,2,2.66]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #23 (QS-025 Donchian breakout with volume confirmation, SOLUSDT 1h), #45 (QS-025 Donchian breakout with volume confirmation, SUIUSDT 1h), #57 (QS-025 Donchian breakout with volume confirmation, HYPEUSDT 1h), #68 (QS-025 Donchian breakout with volume confirmation, ETHUSDT 1h), #97 (QS-025 Donchian breakout with volume confirmation, SUIUSDT 5m), #98 (QS-025 Donchian breakout with volume confirmation, SUIUSDT 15m)
- **Change:** 2.0x volume on 20-bar mean -> 1.5x prior-20 mean (excludes current bar); adds 4h slope filter and trail; 5m/15m rows retired (7-14 bps RT vs ATR).

#### A05 - Donchian-48 with 1d trend and BTC regime
`donchian_trend` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Trade breakouts only when the asset's own daily trend and BTC's daily regime agree; removes counter-regime breakouts that dominate false-break losses.
- **Parameters:** `N=48`, `N_exit=16`, `stop_atr=2`
- **Filters:** `htf` `tf=1d`, `ema=50`, `slope=True`; `regime` `assets=[BTCUSDT]`, `tf=1d`, `ema=100`, `mode=with`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`
- **Star grid (7 configs):** `N` in [36,48,64]; `N_exit` in [12,16,21]; `stop_atr` in [1.5,2,2.66]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #18 (QS-030 Breakout filtered by higher-timeframe regime, ETHUSDT 1h), #29 (QS-030 Breakout filtered by higher-timeframe regime, SOLUSDT 1h), #69 (QS-030 Breakout filtered by higher-timeframe regime, SOLUSDT 15m), #73 (QS-030 Breakout filtered by higher-timeframe regime, SUIUSDT 1h), #74 (QS-030 Breakout filtered by higher-timeframe regime, HYPEUSDT 15m), #79 (QS-030 Breakout filtered by higher-timeframe regime, SUIUSDT 5m)
- **Change:** HTF read from the last FULLY CLOSED daily bar (lag 1) - no early exposure (audit A1 class); adds BTC regime; 5m/15m rows retired.

#### A06 - Cross-asset confirmed Donchian-36 (BTC and ETH bullish)
`donchian_trend` | 1h | LIQ12 (12 symbols) | side long | event-mode | prior **low**
- **Thesis:** Long-only breakouts of any liquid name when both anchors (BTC, ETH) trade above their 4h EMA50: beta-regime gating instead of per-market curve fitting.
- **Parameters:** `N=36`, `N_exit=12`, `stop_atr=2`
- **Filters:** `regime` `assets=[BTCUSDT,ETHUSDT]`, `tf=4h`, `ema=50`, `mode=bull_only`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`
- **Star grid (7 configs):** `N` in [27,36,48]; `N_exit` in [9,12,16]; `stop_atr` in [1.5,2,2.66]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #44 (card=ETHUSDT, ETHUSDT 1h), #51 (card=SUIUSDT, SUIUSDT 1h), #54 (card=HYPEUSDT, HYPEUSDT 1h)
- **Change:** qs097 per-market (ETH/SUI/HYPE) -> one pooled book; 20 -> 36 bars; 1h EMA50 -> 4h EMA50 (less noise); chandelier trail added.

#### A07 - Box breakout-48, structural stop, fixed 2R
`donchian_trend` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Stop at the opposite side of the 48-bar box (structure, capped at 4 ATR) with a fixed 2R target and 72-bar time stop: a bounded-payoff variant of the same breakout for payoff-shape diversification.
- **Parameters:** `N=48`, `N_exit=16`, `stop_mode=box`, `stop_cap_atr=4`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2`, `max_hold=72`
- **Star grid (5 configs):** `N` in [36,48,64]; `stop_cap_atr` in [3,4,5.3]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #1 (botstrat, SPXUSDT 1h)
- **Change:** 49-bar pivot box (per-SPX rule) -> 48-bar Donchian box pooled; stop capped; 2R target + time stop.

#### A08 - Breakout then retest continuation
`breakout_retest` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Enter the retest of a broken 48-bar level (not the break): shorter stop, same drift, lower cost in R.
- **Parameters:** `N=48`, `W=10`, `tol_atr=0.25`, `stop_buf=0.25`
- **Filters:** `htf` `tf=4h`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=48`
- **Star grid (7 configs):** `N` in [36,48,64]; `W` in [8,10,13]; `tol_atr` in [0.1875,0.25,0.3325]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #26 (QS-029 Breakout with retest confirmation, SOLUSDT 1h)
- **Change:** 20-bar -> 48-bar level; retest tolerance 0.25 ATR, window 10 bars; 4h HTF filter; 2.5R target.

#### A09 - Keltner burst with efficiency gate
`keltner_burst` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Close above EMA20+2ATR is traded only when path efficiency >= 0.35 and ATR(14)/ATR(100) >= 1.05, i.e. a real burst, not a wick.
- **Parameters:** `n=20`, `k=2`, `er_min=0.35`, `ar_min=1.05`, `stop_atr=2`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`
- **Star grid (7 configs):** `n` in [15,20,27]; `k` in [1.5,2,2.66]; `er_min` in [0.2625,0.35,0.4655]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #10 (Keltner con RSI, HYPEUSDT 1h)
- **Change:** RSI>60 confirmation replaced by ER and ATR-expansion; exit below EMA20 kept; chandelier added.

#### A10 - t-stat trend 4h (hysteresis)
`trend_tstat` | 4h | MAJ8 (8 symbols) | side both | event-mode | prior **low**
- **Thesis:** Log-price slope t-statistic over 10 days with 2.5-in/0.5-out hysteresis: noise-robust time-series momentum at low turnover.
- **Parameters:** `L=60`, `thr_in=2.5`, `thr_out=0.5`, `stop_atr=3`
- **Exits / entry guards:** `cooldown=3`, `max_cost_R=0.25`
- **Star grid (7 configs):** `L` in [45,60,80]; `thr_in` in [1.875,2.5,3.325]; `thr_out` in [0.375,0.5,0.665]
- **Design arithmetic:** assumed ATR ~ 187.0 bps, stop ~ 560.9 bps -> cost 0.02R at 11 bps RT, 0.039R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #40 (Regression slope, SOLUSDT 1h), #28 (EMA cross, ETHUSDT 1h)
- **Change:** zero-cross of a 50-bar regression slope and EMA20/50 cross -> t-stat with hysteresis, pooled, 4h.

#### A11 - t-stat trend daily
`trend_tstat` | 1d | LIQ12 (12 symbols) | side both | event-mode | prior **med**
- **Thesis:** Same estimator at 90 days on 12 names: slowest trend book in the pack; tests whether low turnover plus breadth beats the cost drag.
- **Parameters:** `L=90`, `thr_in=2`, `thr_out=0`, `stop_atr=3`
- **Exits / entry guards:** `cooldown=2`, `max_cost_R=0.25`
- **Sizing:** `risk_pct=0.0075`
- **Star grid (5 configs):** `L` in [68,90,120]; `thr_in` in [1.5,2,2.66]; `thr_out` in [0,0,0]
- **Design arithmetic:** assumed ATR ~ 523.4 bps, stop ~ 1570.3 bps -> cost 0.007R at 11 bps RT, 0.014R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #28 (EMA cross, ETHUSDT 1h)
- **Change:** EMA20/50 cross on 1h -> daily t-stat.

#### A12 - EMA20/100 pullback reclaim, 1h
`ema_pullback` | 1h | MAJ8 (8 symbols) | side both | event-mode | prior **low**
- **Thesis:** Buy the reclaim of EMA20 after a dip of >=0.5 ATR that held EMA100 inside a rising 4h trend; structural stop under the pullback low.
- **Parameters:** `fast=20`, `slow=100`, `slope_n=10`, `pb=8`, `dip_atr=0.5`
- **Filters:** `htf` `tf=4h`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=96`, `trail_atr=3`
- **Star grid (7 configs):** `fast` in [15,20,27]; `slow` in [75,100,133]; `dip_atr` in [0.375,0.5,0.665]
- **Design arithmetic:** assumed ATR ~ 93.5 bps, stop ~ 187.0 bps -> cost 0.059R at 11 bps RT, 0.118R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #28 (EMA cross, ETHUSDT 1h), #21 (S05 HTF Trend Pullback (RSI-2), QQQ 1d)
- **Change:** EMA cross entries (lagging) -> pullback reclaim entries (leading) with structure stop.

#### A13 - EMA21/89 pullback reclaim, 4h
`ema_pullback` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Same mechanism on 4h where cost_R is smaller; Fibonacci-length EMAs are structural, not tuned.
- **Parameters:** `fast=21`, `slow=89`, `slope_n=8`, `pb=6`, `dip_atr=0.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=60`, `trail_atr=3`
- **Star grid (7 configs):** `fast` in [16,21,28]; `slow` in [67,89,118]; `dip_atr` in [0.375,0.5,0.665]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #28 (EMA cross, ETHUSDT 1h)
- **Change:** 1h cross -> 4h pullback.

#### A14 - Heikin-Ashi flat-bottom x3, 4h
`ha_trend` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Three consecutive flat-bottom HA candles on 4h in a high-efficiency window; exits on the first opposite HA candle.
- **Parameters:** `m=3`, `tol_atr=0.05`, `stop_atr=2.5`
- **Filters:** `er` `n=20`, `lo=0.3`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`
- **Star grid (5 configs):** `m` in [2,3,4]; `stop_atr` in [1.875,2.5,3.325]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 534.2 bps -> cost 0.021R at 11 bps RT, 0.041R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #76 (S5 Heikin-Ashi trend, SUIUSDT 4h)
- **Change:** single SUI 4h row -> pooled LIQ12; ER>=0.3 gate; stop 2.5 ATR kept.

#### A15 - Bear-regime short breakouts, 4h
`donchian_trend` | 4h | LIQ12 (12 symbols) | side short | event-mode | prior **med**
- **Thesis:** Short-only continuation of Donchian-60 lows while BTC is below its 100-day EMA: liquidation cascades make downside trends faster than upside trends.
- **Parameters:** `N=60`, `N_exit=20`, `stop_atr=3`
- **Filters:** `regime` `assets=[BTCUSDT]`, `tf=1d`, `ema=100`, `mode=bear_only`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`
- **Star grid (7 configs):** `N` in [45,60,80]; `N_exit` in [15,20,27]; `stop_atr` in [2.25,3,3.99]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 641.1 bps -> cost 0.017R at 11 bps RT, 0.034R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Change:** NEW (side-asymmetric trend).

#### A16 - Keltner burst 4h, funding-gated
`keltner_burst` | 4h | FLOW7 (7 symbols) | side both | event-mode | prior **low**
- **Thesis:** Burst continuation that refuses to pay carry: longs skipped when funding z>1.5, shorts when z<-1.5.
- **Parameters:** `n=20`, `k=2`, `er_min=0.3`, `ar_min=1`, `stop_atr=2.5`
- **Filters:** `funding` `z_max=1.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3.5`
- **Star grid (7 configs):** `n` in [15,20,27]; `k` in [1.5,2,2.66]; `er_min` in [0.225,0.3,0.399]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 534.2 bps -> cost 0.021R at 11 bps RT, 0.041R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #10 (Keltner con RSI, HYPEUSDT 1h)
- **Change:** adds funding gate; 4h; FLOW7 universe (funding available).

#### A17 - Daily EMA10/50 pullback
`ema_pullback` | 1d | MAJ8 (8 symbols) | side both | event-mode | prior **low**
- **Thesis:** Daily pullback inside a trend; lowest cost_R of the pullback family.
- **Parameters:** `fast=10`, `slow=50`, `slope_n=5`, `pb=5`, `dip_atr=0.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=30`, `trail_atr=3`
- **Sizing:** `risk_pct=0.0075`
- **Star grid (7 configs):** `fast` in [8,10,13]; `slow` in [38,50,66]; `dip_atr` in [0.375,0.5,0.665]
- **Design arithmetic:** assumed ATR ~ 458.0 bps, stop ~ 916.0 bps -> cost 0.012R at 11 bps RT, 0.024R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #21 (S05 HTF Trend Pullback (RSI-2), QQQ 1d)
- **Change:** RSI-2 pullback (QQQ 1d) -> price-structure pullback on crypto 1d.

#### A18 - High-threshold t-stat 1h, low turnover
`trend_tstat` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Only |t|>=3.5 on a 10-day window is traded: fewer, higher-conviction entries so that cost_R stays small on the 1h grid.
- **Parameters:** `L=240`, `thr_in=3.5`, `thr_out=1`, `stop_atr=3.5`
- **Exits / entry guards:** `cooldown=24`, `max_cost_R=0.25`
- **Star grid (7 configs):** `L` in [180,240,319]; `thr_in` in [2.625,3.5,4.655]; `thr_out` in [0.75,1,1.33]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 374.0 bps -> cost 0.029R at 11 bps RT, 0.059R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #40 (Regression slope, SOLUSDT 1h)
- **Change:** regression-slope zero-cross (high turnover) -> 3.5 sigma entry with 24-bar cooldown.

### Family B - Cross-sectional & time-series momentum (11)

#### B01 - XS momentum, MP-18 lineage (beta-neutral, inverse-vol)
`xs_factor` | 1h | LIQ12 (12 symbols) | side both | weights-mode | prior **high**
- **Thesis:** Rank 12 perps by 7-day ROC, only names with positive 14-day ROC (MP-18 absolute gate), long top-3 / short bottom-3, inverse-vol, beta-neutral to BTC, weekly.
- **Parameters:** `factor=mom`, `L=168`, `skip=0`, `gate=pos`, `gate_L=336`, `k=3`, `reb=168`, `side=ls`, `weights=inv_vol`, `vol_n=168`, `beta_neutral=True`, `beta_win=720`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [126,168,223]; `k` in [2,3,4]; `reb` in [126,168,223]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** MP-18 (equal weight, top/bottom-2) generalised to k=3, inverse-vol, explicit beta-neutralisation, 5% band.

#### B02 - XS risk-adjusted momentum, 4h
`xs_factor` | 4h | LIQ12 (12 symbols) | side both | weights-mode | prior **high**
- **Thesis:** Rank by return/vol (30-day, skip last day) so high-vol names do not dominate; long needs ROC>0, short needs ROC<0.
- **Parameters:** `factor=mom_ra`, `L=180`, `skip=6`, `gate=sym`, `gate_L=180`, `k=3`, `reb=42`, `side=ls`, `weights=inv_vol`, `vol_n=180`, `beta_neutral=True`, `beta_win=540`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [135,180,239]; `k` in [2,3,4]; `reb` in [32,42,56]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW (vol-scaled rank).

#### B03 - XS 30-day momentum skip-1d, daily
`xs_factor` | 1d | LIQ12 (12 symbols) | side both | weights-mode | prior **high**
- **Thesis:** Classic 12-1 style momentum shrunk to crypto horizons (30d, skip 1d), weekly rebalance.
- **Parameters:** `factor=mom`, `L=30`, `skip=1`, `k=3`, `reb=7`, `side=ls`, `weights=inv_vol`, `vol_n=30`, `beta_neutral=True`, `beta_win=90`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [22,30,40]; `k` in [2,3,4]; `reb` in [5,7,9]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW.

#### B04 - XS residual momentum (BTC-beta removed)
`xs_factor` | 1d | LIQ12 (12 symbols) | side both | weights-mode | prior **high**
- **Thesis:** Rank on cumulative BTC-residual return, which strips the common factor and leaves idiosyncratic persistence.
- **Parameters:** `factor=resid_mom`, `L=30`, `skip=1`, `k=3`, `reb=7`, `side=ls`, `weights=inv_vol`, `vol_n=30`, `beta_win=90`, `bench=BTCUSDT`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [22,30,40]; `k` in [2,3,4]; `reb` in [5,7,9]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW.

#### B05 - XS proximity to 90-day high
`xs_factor` | 1d | LIQ12 (12 symbols) | side both | weights-mode | prior **med**
- **Thesis:** George-Hwang anchoring: names nearest their 90-day high continue, names far below keep lagging.
- **Parameters:** `factor=high_prox`, `L=90`, `k=3`, `reb=7`, `side=ls`, `weights=inv_vol`, `vol_n=30`, `beta_neutral=True`, `beta_win=90`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [68,90,120]; `k` in [2,3,4]; `reb` in [5,7,9]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW.

#### B06 - BAB-style low-beta minus high-beta (beta-neutral)
`xs_factor` | 1d | LIQ12 (12 symbols) | side both | weights-mode | prior **med**
- **Thesis:** Leverage-constrained investors overpay for high-beta alts; long low-beta / short high-beta, scaled to zero net beta.
- **Parameters:** `factor=lowbeta`, `L=90`, `k=3`, `reb=14`, `side=ls`, `weights=inv_vol`, `vol_n=60`, `beta_neutral=True`, `beta_win=90`, `bench=BTCUSDT`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [68,90,120]; `k` in [2,3,4]; `reb` in [10,14,19]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW.

#### B07 - XS lottery (MAX) effect
`xs_factor` | 1d | LIQ12 (12 symbols) | side both | weights-mode | prior **med**
- **Thesis:** Short names with the largest single-day pop in 30 days (lottery demand), long the least; beta-neutral.
- **Parameters:** `factor=max_eff`, `L=30`, `k=3`, `reb=7`, `side=ls`, `weights=inv_vol`, `vol_n=30`, `beta_neutral=True`, `beta_win=90`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [22,30,40]; `k` in [2,3,4]; `reb` in [5,7,9]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW.

#### B08 - XS funding carry gated by momentum
`xs_factor` | 4h | FLOW7 (7 symbols) | side both | weights-mode | prior **med**
- **Thesis:** Long lowest funding / short highest funding among 7 names, only where 30-day ROC agrees in sign; funding is collected on the short leg.
- **Parameters:** `factor=carry`, `L=90`, `gate=sym`, `gate_L=180`, `k=2`, `reb=42`, `side=ls`, `weights=inv_vol`, `vol_n=180`, `beta_neutral=True`, `beta_win=540`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [68,90,120]; `k` in [1,2,3]; `reb` in [32,42,56]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 2.5.
- **Change:** NEW (the repo's directional carry died at -76.9%; this is relative and momentum-gated).

#### B09 - Volume-conditioned short-term reversal
`xs_factor` | 1h | LIQ12 (12 symbols) | side both | weights-mode | prior **low**
- **Thesis:** 24h losers beat winners only when the move came on ordinary volume (z<=0.5): liquidity-driven, not information-driven.
- **Parameters:** `factor=reversal`, `L=24`, `vz_cap=0.5`, `k=3`, `reb=24`, `side=ls`, `weights=inv_vol`, `vol_n=168`, `beta_neutral=True`, `beta_win=720`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [18,24,32]; `k` in [2,3,4]; `reb` in [18,24,32]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW.

#### B10 - TSMOM daily, vol-targeted (40% per asset)
`tsmom_vt` | 1d | MAJ8 (8 symbols) | side both | weights-mode | prior **med**
- **Thesis:** Moskowitz-style time-series momentum per asset, 90-day z with hysteresis, each asset scaled to 40% vol and averaged; 2%-of-equity per-asset weight band against churn.
- **Parameters:** `L=90`, `thr_in=0.5`, `thr_out=0`, `asset_vt=0.4`, `w_max=1`, `reb=1`, `vol_n=60`, `long_only=False`
- **Sizing:** `band=0.02`, `gross_cap=1.5`, `lev_cap=1.5`
- **Star grid (7 configs):** `L` in [68,90,120]; `thr_in` in [0.375,0.5,0.665]; `asset_vt` in [0.3,0.4,0.532]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 2.5.
- **Replaces old:** #59 (ds1, HYPEUSDT 1h)
- **Change:** 168h/1h TSMOM -> daily; sizing from vol (not full-equity compounding).

#### B11 - TSMOM 168h vol-targeted, BTC/ETH/SOL
`tsmom_vt` | 1h | CORE3 (3 symbols) | side both | weights-mode | prior **med**
- **Thesis:** Weekly-lookback TSMOM on the three deepest books with daily rebalance and a 4%-of-equity per-asset band; turnover is the binding cost.
- **Parameters:** `L=168`, `thr_in=0.5`, `thr_out=0`, `asset_vt=0.4`, `w_max=1`, `reb=24`, `vol_n=336`, `long_only=False`
- **Sizing:** `band=0.04`, `gross_cap=1.5`, `lev_cap=1.5`
- **Star grid (7 configs):** `L` in [126,168,223]; `thr_in` in [0.375,0.5,0.665]; `asset_vt` in [0.3,0.4,0.532]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 1.5.
- **Replaces old:** #6 (S10 Vol-Targeted Time-Series Momentum, XRPUSDT 1h), #12 (S10 Vol-Targeted Time-Series Momentum, SOLUSDT 1h), #46 (S10 Vol-Targeted Time-Series Momentum, ETHUSDT 1h), #62 (S10 Vol-Targeted Time-Series Momentum, SUIUSDT 1h), #63 (S10 Vol-Targeted Time-Series Momentum, HYPEUSDT 1h)
- **Change:** S10 per-market bundles (one run_id per market) -> one pooled vol-targeted book with explicit z-entry/exit and a weight band.

### Family C - Volatility regime (14)

#### C01 - ATR-expansion Donchian-96, rank-gated
`vol_expansion_break` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** 96-bar break while ATR is rising >=10% over 12 bars and sits above its 50th percentile of 30 days.
- **Parameters:** `N=96`, `mode=atr_expand`, `atr_n=14`, `k=12`, `exp_min=0.1`, `min_rank=0.5`, `pct_win=720`, `stop_atr=2`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=2.5`
- **Star grid (7 configs):** `N` in [72,96,128]; `min_rank` in [0.4,0.5,0.6]; `stop_atr` in [1.5,2,2.7]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #13 (17_atr_vol_breakout, ETHUSDT 1h), #49 (17_atr_vol_breakout, XRPUSDT 1h), #82 (17_atr_vol_breakout, BTCUSDT 1h)
- **Change:** 3 rows (ETH/XRP/BTC) -> one pooled book; ATR rank window 500 -> 720; trail 2.5 kept.

#### C02 - RV-regime cross + Donchian-30, 1h
`vol_expansion_break` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** 24-bar realised vol crosses from below its 30th to above its 80th percentile within 24 bars while price breaks the 30-bar channel, aligned with the 4h EMA50.
- **Parameters:** `N=30`, `mode=rv_cross`, `rv_n=24`, `pct_win=720`, `p_lo=0.3`, `p_hi=0.8`, `k=24`, `stop_atr=2`
- **Filters:** `htf` `tf=4h`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`
- **Star grid (7 configs):** `N` in [24,30,40]; `p_hi` in [0.7,0.8,0.9]; `p_lo` in [0.2,0.3,0.4]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #8 (QS-023 Realized-volatility regime breakout, ETHUSDT 1h), #43 (QS-023 Realized-volatility regime breakout, SUIUSDT 1h), #50 (QS-023 Realized-volatility regime breakout, ETHUSDT 5m), #58 (QS-023 Realized-volatility regime breakout, SOLUSDT 1h), #81 (QS-023 Realized-volatility regime breakout, HYPEUSDT 15m)
- **Change:** per-market rows incl. 5m/15m -> pooled 1h; percentile bands made explicit grid; HTF filter added; trail 3 ATR.

#### C03 - RV-regime cross + Donchian-20, 4h
`vol_expansion_break` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Same regime transition on 4h bars where cost_R is ~half that of 1h.
- **Parameters:** `N=20`, `mode=rv_cross`, `rv_n=12`, `pct_win=360`, `p_lo=0.3`, `p_hi=0.8`, `k=12`, `stop_atr=2.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`
- **Star grid (7 configs):** `N` in [15,20,27]; `p_hi` in [0.7,0.8,0.9]; `p_lo` in [0.2,0.3,0.4]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 534.2 bps -> cost 0.021R at 11 bps RT, 0.041R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #8 (QS-023 Realized-volatility regime breakout, ETHUSDT 1h), #43 (QS-023 Realized-volatility regime breakout, SUIUSDT 1h)
- **Change:** NEW timeframe.

#### C04 - TTM squeeze release, 1h
`squeeze_release` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Bollinger inside Keltner for >=6 bars, then release with momentum sign; stop 1.5 ATR, 3R target, 48-bar time stop.
- **Parameters:** `n=20`, `mode=ttm`, `k_bb=2`, `k_kc=1.5`, `min_len=6`, `grace=2`, `stop_atr=1.5`
- **Filters:** `htf` `tf=4h`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=3`, `max_hold=48`
- **Star grid (7 configs):** `n` in [15,20,27]; `min_len` in [4,6,8]; `stop_atr` in [1.125,1.5,1.995]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 160.3 bps -> cost 0.069R at 11 bps RT, 0.137R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #93 (16_ttm_squeeze, XRPUSDT 1h), #53 (S03 Squeeze Release, XRPUSDT 1h), #72 (S03 Squeeze Release, HYPEUSDT 1h), #87 (S03 Squeeze Release, JUPUSDT 1h)
- **Change:** min squeeze length 6 (was implicit 1); 4h HTF agreement; fixed target+time stop; pooled (the single XRP row had 3,396 trades at PF 1.048).

#### C05 - BB-width decile squeeze, 4h
`squeeze_release` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Width in the bottom decile of the last 200 bars for >=3 bars, then release with momentum; trailing exit.
- **Parameters:** `n=20`, `mode=pct`, `q=0.1`, `pct_win=200`, `min_len=3`, `grace=2`, `stop_atr=2`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`
- **Star grid (7 configs):** `n` in [15,20,27]; `min_len` in [2,3,4]; `stop_atr` in [1.5,2,2.66]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #15 (QS-022 Bollinger Band squeeze breakout, HYPEUSDT 1h), #47 (QS-022 Bollinger Band squeeze breakout, SOLUSDT 1h)
- **Change:** 1h -> 4h; min length 3; trail.

#### C06 - Squeeze rank-breakout with EMA exit, 1h
`squeeze_release` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Rank-based squeeze (decile of 300 bars) with exit on EMA20 loss: tests whether signal-exit beats fixed targets on the same trigger family.
- **Parameters:** `n=20`, `mode=pct`, `q=0.1`, `pct_win=300`, `min_len=4`, `grace=3`, `stop_atr=1.5`, `ema_exit=True`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=36`
- **Star grid (7 configs):** `n` in [15,20,27]; `min_len` in [3,4,5]; `stop_atr` in [1.125,1.5,1.995]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 160.3 bps -> cost 0.069R at 11 bps RT, 0.137R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #78 (15_squeeze_rank_breakout, SOLUSDT 1h)
- **Change:** exit on ROC/rank decay -> EMA20 loss; 36-bar time stop.

#### C07 - Compression box inside prior range, 1h
`compression_break` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** 8-bar box narrower than 2.5 ATR sitting in the upper/lower third of the prior 60-bar range; trade the break in that direction.
- **Parameters:** `m=8`, `R=60`, `box_atr=2.5`, `third=0.333`, `close_frac=0.6`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=36`
- **Star grid (7 configs):** `m` in [6,8,11]; `box_atr` in [1.875,2.5,3.325]; `R` in [45,60,80]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #7 (QS-037 Compression inside a prior range, ETHUSDT 1h), #83 (QS-037 Compression inside a prior range, ETHUSDT 15m), #100 (QS-037 Compression inside a prior range, SUIUSDT 1h)
- **Change:** 3 per-market rows (+15m) -> one pooled 1h book; box width defined in ATR; close-location requirement.

#### C08 - ATR compression -> expansion bar, 1h
`compression_break` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Fast ATR <= 0.7x slow ATR, then a break of the 6-bar box with the close in the top third of the bar.
- **Parameters:** `m=6`, `R=60`, `box_atr=3`, `third=0`, `ratio_max=0.7`, `close_frac=0.67`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=2.5`
- **Star grid (7 configs):** `m` in [5,6,8]; `box_atr` in [2.25,3,4]; `ratio_max` in [0.5,0.7,0.9]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #22 (QS-021 ATR compression followed by expansion, BTCUSDT 1h), #25 (QS-021 ATR compression followed by expansion, SOLUSDT 1h)
- **Change:** relative compression defined on lagged ATR; location condition on the break bar.

#### C09 - Compression box, 4h
`compression_break` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Same structure on 4h with a tighter box.
- **Parameters:** `m=6`, `R=40`, `box_atr=2`, `third=0.333`, `close_frac=0.6`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=3`, `max_hold=24`
- **Star grid (7 configs):** `m` in [4,6,8]; `box_atr` in [1.5,2,2.66]; `R` in [30,40,53]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #7 (QS-037 Compression inside a prior range, ETHUSDT 1h)
- **Change:** NEW timeframe.

#### C10 - Vol-managed BTC beta with 200-day filter
`managed_beta` | 1d | BTC (1 symbols) | side both | weights-mode | prior **med**
- **Thesis:** Long BTC only above its 200-day EMA, scaled to 30% target vol (cap 1x); the value is drawdown, so G5 is read vs vol-matched buy and hold.
- **Parameters:** `target_vol=0.3`, `cap=1`, `trend_n=200`, `vol_win=30`, `reb=1`
- **Sizing:** `band=0.1`, `gross_cap=1`, `lev_cap=1`
- **Star grid (7 configs):** `target_vol` in [0.225,0.3,0.399]; `trend_n` in [150,200,266]; `vol_win` in [22,30,40]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 1.0.
- **Change:** NEW (benchmark-aware baseline).

#### C11 - Vol-managed majors basket
`managed_beta` | 1d | MAJ5 (5 symbols) | side both | weights-mode | prior **med**
- **Thesis:** Equal-weight majors, each leg trend-gated and vol-scaled; diversification across 5 names lowers the vol-targeting noise.
- **Parameters:** `target_vol=0.35`, `cap=1`, `trend_n=150`, `vol_win=30`, `reb=1`
- **Sizing:** `band=0.03`, `gross_cap=1`, `lev_cap=1`
- **Star grid (7 configs):** `target_vol` in [0.2625,0.35,0.4655]; `trend_n` in [112,150,200]; `vol_win` in [22,30,40]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 2.0.
- **Change:** NEW.

#### C12 - Range-expansion bar with 10-bar break
`vol_expansion_break` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Bar range >=2 ATR(prior) closing in the outer half and breaking the 10-bar extreme: a pure impulse entry with trail.
- **Parameters:** `N=10`, `mode=range_exp`, `rng_atr=2`, `clv_min=0.5`, `stop_atr=2`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`, `trail_atr=2`
- **Star grid (7 configs):** `N` in [8,10,14]; `rng_atr` in [1.5,2,2.7]; `stop_atr` in [1.5,2,2.7]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #42 (Range expansion, SOLUSDT 1h)
- **Change:** body-based stop -> ATR stop; 24-bar time stop.

#### C13 - XS vol-expansion (vol-trend) factor
`xs_factor` | 1d | LIQ12 (12 symbols) | side both | weights-mode | prior **low**
- **Thesis:** Long names whose 5-day vol is expanding vs their 30-day vol, short contracting names: attention/volatility-expansion cross-section.
- **Parameters:** `factor=vol_trend`, `L_s=5`, `L_l=30`, `k=3`, `reb=7`, `side=ls`, `weights=inv_vol`, `vol_n=30`, `beta_neutral=True`, `beta_win=90`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (5 configs):** `k` in [2,3,4]; `reb` in [5,7,10]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW (v1 prompt category D).

#### C14 - Daily macro squeeze release
`squeeze_release` | 1d | MAJ5 (5 symbols) | side both | event-mode | prior **low**
- **Thesis:** Daily TTM squeeze (>=5 bars) release; very low turnover, tests whether compression works at macro scale.
- **Parameters:** `n=20`, `mode=ttm`, `k_bb=2`, `k_kc=1.5`, `min_len=5`, `grace=3`, `stop_atr=2`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`
- **Sizing:** `risk_pct=0.0075`
- **Star grid (7 configs):** `n` in [15,20,27]; `min_len` in [4,5,7]; `stop_atr` in [1.5,2,2.66]
- **Design arithmetic:** assumed ATR ~ 392.6 bps, stop ~ 785.1 bps -> cost 0.014R at 11 bps RT, 0.028R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.0.
- **Replaces old:** #93 (16_ttm_squeeze, XRPUSDT 1h)
- **Change:** 1h -> 1d.

### Family D - Market structure (SMC, formalised) (18)

#### D01 - CHoCH retest with ATR-percentile band, 1h pooled
`choch_retest` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Close through the last opposing swing (pivots confirmed after 3 bars) then rejection at the broken level, taken only when ATR percentile is in the 30-80 band; structural stop capped at 4 ATR.
- **Parameters:** `k=3`, `W=12`, `tol_atr=0.3`, `inv_atr=0.5`, `stop_buf=0.25`, `stop_cap_atr=4`
- **Filters:** `atr_pct` `n=14`, `win=500`, `lo=0.3`, `hi=0.8`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=60`
- **Star grid (7 configs):** `k` in [2,3,4]; `tol_atr` in [0.2,0.3,0.4]; `W` in [9,12,16]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #2 (qs096, HYPEUSDT 1h), #16 (qs096, SUIUSDT 1h), #31 (qs096, DOGEUSDT 1h), #37 (qs096, XRPUSDT 1h), #38 (qs096, SOLUSDT 1h), #55 (qs096, ETHUSDT 1h), #56 (qs096, NEARUSDT 1h), #92 (qs096, AVAXUSDT 1h)
- **Change:** 9 per-market rows -> ONE pooled book (one verdict); band 30/80 and percentile window 500 kept as a-priori values and exposed to the neighbourhood test; stop capped; target 2.5R + 60-bar time stop.

#### D02 - CHoCH retest, 4h pooled
`choch_retest` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Same structure on 4h: pivots span days, cost_R roughly halves.
- **Parameters:** `k=3`, `W=10`, `tol_atr=0.3`, `inv_atr=0.5`, `stop_buf=0.25`, `stop_cap_atr=4`
- **Filters:** `atr_pct` `n=14`, `win=250`, `lo=0.3`, `hi=0.8`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=30`
- **Star grid (7 configs):** `k` in [2,3,4]; `W` in [8,10,13]; `tol_atr` in [0.225,0.3,0.399]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 854.7 bps -> cost 0.013R at 11 bps RT, 0.026R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #65 (qs096, NVDAUSDT 15m)
- **Change:** NVDAUSDT 15m row -> crypto 4h (equity-linked 15m dropped).

#### D03 - CHoCH retest with volume and ER bounds
`choch_retest` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Break bar must carry volume z>=1 and the 20-bar efficiency must be <=0.5 (structure change inside chop, not a trend leg); stop at the opposing swing.
- **Parameters:** `k=3`, `W=12`, `tol_atr=0.3`, `inv_atr=0.5`, `stop_mode=swing`, `stop_buf=0.25`, `stop_cap_atr=4`, `brk_vz=1`, `er_max=0.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2`, `max_hold=48`
- **Star grid (7 configs):** `k` in [2,3,4]; `brk_vz` in [0.5,1,1.4]; `er_max` in [0.4,0.5,0.65]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #24 (QS-033 Confirmed change-of-character reversal, SOLUSDT 1h), #34 (QS-033 Confirmed change-of-character reversal, HYPEUSDT 1h), #35 (QS-033 Confirmed change-of-character reversal, SUIUSDT 1h)
- **Change:** ADX-bounded rule -> ER-bounded (ADX lags); swing stop vs retest stop.

#### D04 - Bullish CHoCH retest, long-only, BTC bull regime
`choch_retest` | 1h | LIQ12 (12 symbols) | side long | event-mode | prior **low**
- **Thesis:** Only reversals up inside a BTC bull regime: aligns with the dominant factor instead of fighting it.
- **Parameters:** `k=3`, `W=12`, `tol_atr=0.3`, `inv_atr=0.5`, `stop_buf=0.25`, `stop_cap_atr=4`
- **Filters:** `regime` `assets=[BTCUSDT]`, `tf=1d`, `ema=100`, `mode=bull_only`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=60`
- **Star grid (7 configs):** `k` in [2,3,4]; `W` in [9,12,16]; `tol_atr` in [0.225,0.3,0.399]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #2 (qs096, HYPEUSDT 1h), #16 (qs096, SUIUSDT 1h)
- **Change:** NEW asymmetry (long-only).

#### D05 - Break of structure continuation (BOS), 1h
`bos_continuation` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Close beyond the last confirmed swing by >=0.5 ATR in an HH/HL (LH/LL) structure, stop at the last opposing swing, chandelier trail.
- **Parameters:** `k=3`, `mode=bos`, `dist_atr=0.5`, `stop_buf=0.25`, `stop_cap_atr=4`
- **Filters:** `htf` `tf=4h`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`, `max_hold=96`
- **Star grid (7 configs):** `k` in [2,3,4]; `dist_atr` in [0.375,0.5,0.665]; `stop_cap_atr` in [3,4,5.32]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #90 (QS-031 Confirmed swing-high/swing-low breakout, SOLUSDT 1h)
- **Change:** distance 0.5 ATR kept; HTF alignment; trail + time stop; pooled.

#### D06 - Fib pullback inside last leg (38-62%), 1h
`bos_continuation` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Pullback into the 38.2-61.8% zone of the last swing leg (leg >=3 ATR) with a bullish/bearish bar, stop beyond the leg origin.
- **Parameters:** `k=4`, `mode=fib`, `fib_lo=0.382`, `fib_hi=0.618`, `leg_min_atr=3`, `stop_buf=0.25`, `stop_cap_atr=4`
- **Filters:** `htf` `tf=4h`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2`, `max_hold=48`
- **Star grid (7 configs):** `k` in [3,4,5]; `leg_min_atr` in [2.25,3,4]; `stop_cap_atr` in [3,4,5.3]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #77 (QS-032 Trend structure continuation, SUIUSDT 1h)
- **Change:** 62%/38% bands kept as structural constants; leg size gate; HTF filter.

#### D07 - MTF-aligned BOS (1h trigger, 4h slope, 1d BTC)
`bos_continuation` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** 1h BOS only when the 4h EMA50 slope and BTC 1d EMA50 point the same way: a strict three-timeframe alignment test.
- **Parameters:** `k=3`, `mode=bos`, `dist_atr=0.5`, `stop_buf=0.25`, `stop_cap_atr=4`
- **Filters:** `htf` `tf=4h`, `ema=50`, `slope=True`; `regime` `assets=[BTCUSDT]`, `tf=1d`, `ema=50`, `mode=with`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`, `max_hold=96`
- **Star grid (7 configs):** `k` in [2,3,4]; `dist_atr` in [0.375,0.5,0.665]; `stop_cap_atr` in [3,4,5.32]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #32 (QS-039 Multi-timeframe structural alignment, ETHUSDT 1h), #61 (QS-039 Multi-timeframe structural alignment, SUIUSDT 1h), #86 (QS-039 Multi-timeframe structural alignment, HYPEUSDT 1h)
- **Change:** HTF structure pivots (early-exposure risk) -> HTF EMA trend read from the last closed bar.

#### D08 - Sweep + FVG retrace, HTF-level, 1h
`fvg_retrace` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Prior-day high/low swept within 12 bars, followed by a 3-bar FVG >=0.5 ATR; entry on retrace to the gap midpoint with a close back through it.
- **Parameters:** `gap_atr=0.5`, `W=12`, `mid_body_atr=0.5`, `sweep=True`, `sw_lb=12`, `stop_buf=0.25`
- **Filters:** `htf` `tf=4h`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2`, `max_hold=36`
- **Star grid (7 configs):** `gap_atr` in [0.375,0.5,0.665]; `W` in [9,12,16]; `mid_body_atr` in [0.375,0.5,0.665]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #30 (1 01_liq_fvg, SOLUSDT 15m), #71 (1 01_liq_fvg, XRPUSDT 1h), #94 (1 01_liq_fvg, SOLUSDT 1h)
- **Change:** HTF level = last CLOSED daily H/L (lag 1): fixes the repo's audit finding A1 (HTF pivot exposed one bar early); 15m -> 1h; target 2R.
- **Note:** The three source rows ran with the A1 inflation; verdicts need a clean re-run.

#### D09 - Sweep + FVG retrace, 15m (cost-gate test)
`fvg_retrace` | 15m | MAJ5 (5 symbols) | side both | event-mode | prior **low**
- **Thesis:** Kept only to test the cost gate: with cost_R capped at 0.20 most 15m setups are refused; expected to fail G8 if any survive.
- **Parameters:** `gap_atr=0.8`, `W=16`, `mid_body_atr=0.5`, `sweep=True`, `sw_lb=16`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.2`, `target_r=2`, `max_hold=32`
- **Star grid (7 configs):** `gap_atr` in [0.6,0.8,1.064]; `W` in [12,16,21]; `mid_body_atr` in [0.375,0.5,0.665]
- **Design arithmetic:** assumed ATR ~ 40.1 bps, stop ~ 80.1 bps -> cost 0.137R at 11 bps RT, 0.275R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.0.
- **Replaces old:** #30 (1 01_liq_fvg, SOLUSDT 15m)
- **Change:** 15m row retained with a stricter gate.
- **Note:** Expected outcome documented before the run: cost-dominated.

#### D10 - FVG retrace, 4h with 1d trend
`fvg_retrace` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** FVG retrace without the sweep condition on 4h inside the daily trend.
- **Parameters:** `gap_atr=0.4`, `W=8`, `mid_body_atr=0.5`, `sweep=False`, `stop_buf=0.25`
- **Filters:** `htf` `tf=1d`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=18`
- **Star grid (7 configs):** `gap_atr` in [0.3,0.4,0.532]; `W` in [6,8,11]; `mid_body_atr` in [0.375,0.5,0.665]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #30 (1 01_liq_fvg, SOLUSDT 15m)
- **Change:** NEW timeframe; sweep removed (ablation partner of D08).

#### D11 - Order-block retest, 1h
`order_block_retest` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Last opposite candle before a structure-breaking displacement; enter the retest if price closes through the zone midpoint.
- **Parameters:** `disp_atr=1.5`, `W=15`, `lb=10`, `ob_lb=5`, `stop_buf=0.25`
- **Filters:** `htf` `tf=4h`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=48`
- **Star grid (7 configs):** `disp_atr` in [1.125,1.5,1.995]; `W` in [11,15,20]; `ob_lb` in [4,5,7]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Change:** NEW formalisation of order blocks.

#### D12 - Order-block retest, 4h
`order_block_retest` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Same on 4h.
- **Parameters:** `disp_atr=1.2`, `W=8`, `lb=8`, `ob_lb=4`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=24`
- **Star grid (7 configs):** `disp_atr` in [0.9,1.2,1.596]; `W` in [6,8,11]; `ob_lb` in [3,4,5]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Change:** NEW timeframe.

#### D13 - Displacement + midpoint hold + consolidation break, 1h
`displacement_hold` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Dominant-body bar (>=1.5 ATR, body>=60% range), midpoint held 1-3 bars, entry on break of the post-impulse micro-range.
- **Parameters:** `disp_atr=1.5`, `hold_min=1`, `hold_max=3`, `body_frac=0.6`, `stop_buf=0.25`
- **Filters:** `vol_z` `n=50`, `min=0.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=36`
- **Star grid (7 configs):** `disp_atr` in [1.125,1.5,1.995]; `hold_max` in [2,3,4]; `body_frac` in [0.45,0.6,0.798]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #4 (QS-040 Price displacement with continuation, SUIUSDT 1h), #11 (QS-040 Price displacement with continuation, ETHUSDT 1h), #89 (QS-040 Price displacement with continuation, SUIUSDT 15m)
- **Change:** per-market rows (SUI/ETH/15m) -> pooled 1h; volume filter z>=0.5; 2.5R + time stop.

#### D14 - Displacement + midpoint hold, 4h
`displacement_hold` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Same on 4h with trailing exit.
- **Parameters:** `disp_atr=1.3`, `hold_min=1`, `hold_max=2`, `body_frac=0.6`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=2.5`, `max_hold=24`
- **Star grid (7 configs):** `disp_atr` in [0.975,1.3,1.729]; `hold_max` in [1,2,3]; `body_frac` in [0.45,0.6,0.798]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #4 (QS-040 Price displacement with continuation, SUIUSDT 1h), #11 (QS-040 Price displacement with continuation, ETHUSDT 1h)
- **Change:** NEW timeframe.

#### D15 - BOS continuation 4h, BTC-regime aligned
`bos_continuation` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** 4h BOS in the direction of BTC's daily regime.
- **Parameters:** `k=3`, `mode=bos`, `dist_atr=0.5`, `stop_buf=0.25`, `stop_cap_atr=4`
- **Filters:** `regime` `assets=[BTCUSDT]`, `tf=1d`, `ema=100`, `mode=with`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`, `max_hold=48`
- **Star grid (7 configs):** `k` in [2,3,4]; `dist_atr` in [0.375,0.5,0.665]; `stop_cap_atr` in [3,4,5.32]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 854.7 bps -> cost 0.013R at 11 bps RT, 0.026R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #90 (QS-031 Confirmed swing-high/swing-low breakout, SOLUSDT 1h), #32 (QS-039 Multi-timeframe structural alignment, ETHUSDT 1h)
- **Change:** NEW timeframe/regime.

#### D16 - CHoCH retest, daily majors
`choch_retest` | 1d | MAJ8 (8 symbols) | side both | event-mode | prior **low**
- **Thesis:** Daily structure shifts on 8 majors; sparse, cost-negligible.
- **Parameters:** `k=3`, `W=8`, `tol_atr=0.3`, `inv_atr=0.5`, `stop_buf=0.25`, `stop_cap_atr=4`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=3`, `max_hold=20`
- **Sizing:** `risk_pct=0.0075`
- **Star grid (7 configs):** `k` in [2,3,4]; `W` in [6,8,11]; `tol_atr` in [0.225,0.3,0.399]
- **Design arithmetic:** assumed ATR ~ 458.0 bps, stop ~ 1832.0 bps -> cost 0.006R at 11 bps RT, 0.012R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #24 (QS-033 Confirmed change-of-character reversal, SOLUSDT 1h)
- **Change:** NEW timeframe.
- **Note:** Expect n<100 for years: informational unless MinTRL allows.

#### D17 - Order-block retest, funding-gated
`order_block_retest` | 1h | FLOW7 (7 symbols) | side both | event-mode | prior **low**
- **Thesis:** Order-block retests that do not pay crowded funding.
- **Parameters:** `disp_atr=1.5`, `W=15`, `lb=10`, `ob_lb=5`, `stop_buf=0.25`
- **Filters:** `htf` `tf=4h`, `ema=50`; `funding` `z_max=1.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=48`
- **Star grid (7 configs):** `disp_atr` in [1.125,1.5,1.995]; `W` in [11,15,20]; `ob_lb` in [4,5,7]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Change:** NEW (derivative-aware).

#### D18 - Displacement hold, long-only in BTC bull regime
`displacement_hold` | 1h | LIQ12 (12 symbols) | side long | event-mode | prior **low**
- **Thesis:** Bullish displacements only, only while BTC is above its 100d EMA.
- **Parameters:** `disp_atr=1.5`, `hold_min=1`, `hold_max=3`, `body_frac=0.6`, `stop_buf=0.25`
- **Filters:** `regime` `assets=[BTCUSDT]`, `tf=1d`, `ema=100`, `mode=bull_only`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2.5`, `max_hold=36`
- **Star grid (7 configs):** `disp_atr` in [1.125,1.5,1.995]; `hold_max` in [2,3,4]; `body_frac` in [0.45,0.6,0.798]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #4 (QS-040 Price displacement with continuation, SUIUSDT 1h)
- **Change:** NEW asymmetry.

### Family E - Sweeps / failed breaks / zone rejection (7)

#### E01 - Two-touch range sweep, 1h
`range_sweep_reversal` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Both sides of a 48-bar range tested >=2 times; a wick through one side that closes back inside on volume z>=1; target = range midpoint, 24-bar time stop.
- **Parameters:** `mode=wick`, `N=48`, `touches=2`, `tol_atr=0.3`, `min_sweep_atr=0.1`, `clv_min=0.2`, `vz_min=1`, `both_touch=True`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`
- **Star grid (6 configs):** `N` in [36,48,64]; `touches` in [2,3]; `vz_min` in [0.5,1,1.4]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #36 (QS-035 Range sweep and reversal, SOLUSDT 1h)
- **Change:** old rule: range with two touches each extreme + sweep to midpoint; now tolerance in ATR, volume and close-location conditions, stop beyond sweep extreme +0.25 ATR.

#### E02 - Failed breakout reversal, 1h
`range_sweep_reversal` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Close beyond the 20-bar level, then a close back inside within 3 bars: trapped breakout traders; target = range midpoint.
- **Parameters:** `mode=failed_break`, `N=20`, `fb_bars=3`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`
- **Star grid (5 configs):** `N` in [15,20,27]; `fb_bars` in [2,3,4]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #80 (QS-028 Failed breakout reversal, ETHUSDT 1h), #88 (QS-028 Failed breakout reversal, BTCUSDT 5m), #99 (QS-028 Failed breakout reversal, SUIUSDT 1h)
- **Change:** per-market (ETH/SUI/BTC 5m) -> pooled 1h; stop beyond extreme; midpoint target.

#### E03 - Zone rejection (two close pivots + wick), 1h
`range_sweep_reversal` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Two confirmed pivot highs within 0.5 ATR define resistance; a >=50% wick rejection closing back below it is faded to the last swing low.
- **Parameters:** `mode=zone`, `k=3`, `zone_tol_atr=0.5`, `wick_min=0.5`, `tol_atr=0.2`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=36`
- **Star grid (7 configs):** `k` in [2,3,4]; `zone_tol_atr` in [0.4,0.5,0.7]; `wick_min` in [0.4,0.5,0.65]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #85 (QS-034 Support/resistance rejection, SUIUSDT 1h)
- **Change:** pivot confirmation lag explicit; target = last opposing swing.

#### E04 - Prior-day high/low sweep in the London/US window
`range_sweep_reversal` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Sweep of the previous UTC day's high/low during 07-16 UTC that closes back inside, faded to the previous-day midpoint.
- **Parameters:** `mode=session`, `min_sweep_atr=0.1`, `clv_min=0.2`, `stop_buf=0.25`
- **Filters:** `hours` `[7,8,9,10,11,12,13,14,15,16]`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=12`
- **Star grid (5 configs):** `clv_min` in [0.15,0.2,0.27]; `min_sweep_atr` in [0.075,0.1,0.13]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Change:** NEW (calendar-aware sweep).

#### E05 - Wick sweep, 4h
`range_sweep_reversal` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Equal-high/low sweep on 4h bars with moderate volume.
- **Parameters:** `mode=wick`, `N=30`, `touches=2`, `tol_atr=0.3`, `min_sweep_atr=0.1`, `clv_min=0.2`, `vz_min=0.5`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=12`
- **Star grid (7 configs):** `N` in [22,30,40]; `touches` in [1,2,3]; `vz_min` in [0.375,0.5,0.665]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #36 (QS-035 Range sweep and reversal, SOLUSDT 1h)
- **Change:** NEW timeframe.

#### E06 - Failed breakout reversal, 4h majors
`range_sweep_reversal` | 4h | MAJ8 (8 symbols) | side both | event-mode | prior **low**
- **Thesis:** Failed 30-bar break reversals on 4h for the 8 deepest books.
- **Parameters:** `mode=failed_break`, `N=30`, `fb_bars=2`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=12`
- **Star grid (3 configs):** `N` in [22,30,40]
- **Design arithmetic:** assumed ATR ~ 187.0 bps, stop ~ 374.0 bps -> cost 0.029R at 11 bps RT, 0.059R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #80 (QS-028 Failed breakout reversal, ETHUSDT 1h)
- **Change:** NEW timeframe/universe.

#### E07 - Wick sweep confirmed by taker flow
`range_sweep_reversal` | 1h | FLOW7 (7 symbols) | side both | event-mode | prior **low**
- **Thesis:** Sweep reversals taken only when short-window taker imbalance already points in the reversal direction.
- **Parameters:** `mode=wick`, `N=48`, `touches=2`, `tol_atr=0.3`, `min_sweep_atr=0.1`, `clv_min=0.2`, `vz_min=1`, `stop_buf=0.25`
- **Filters:** `flow` `n=3`, `z_min=0`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`
- **Star grid (7 configs):** `N` in [36,48,64]; `touches` in [1,2,3]; `vz_min` in [0.75,1,1.33]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #36 (QS-035 Range sweep and reversal, SOLUSDT 1h)
- **Change:** NEW (flow-confirmed).

### Family F - Mean reversion (regime-gated) & pairs (15)

#### F01 - VWAP z-fade in low-efficiency regimes, 1h
`zscore_fade` | 1h | MAJ8 (8 symbols) | side both | event-mode | prior **low**
- **Thesis:** Fade >=2.5 sigma deviations from the UTC-day VWAP only when 20-bar efficiency <=0.3 and the bar closes off its extreme; target VWAP.
- **Parameters:** `ref=vwap`, `z_win=100`, `z_in=2.5`, `z_out=0.3`, `er_n=20`, `er_max=0.3`, `rej=0.2`, `stop_atr=3`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`
- **Star grid (7 configs):** `z_in` in [1.875,2.5,3.325]; `z_win` in [75,100,133]; `er_max` in [0.225,0.3,0.399]
- **Design arithmetic:** assumed ATR ~ 93.5 bps, stop ~ 280.5 bps -> cost 0.039R at 11 bps RT, 0.078R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #75 (13_vwap_fade, SOLUSDT 15m)
- **Change:** old row compounded full equity over 17,850 trades (DD -76.3%, SIN VEREDICTO) -> risk-based sizing, ER regime gate, cost gate, time stop.

#### F02 - EMA50 z-fade, 4h
`zscore_fade` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** 4h deviations from EMA50 faded only in low-ER regimes; fewer, larger, cost-light trades.
- **Parameters:** `ref=ema`, `ref_n=50`, `z_win=60`, `z_in=2.2`, `z_out=0.3`, `er_n=20`, `er_max=0.35`, `rej=0`, `stop_atr=3`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=18`
- **Star grid (7 configs):** `z_in` in [1.65,2.2,2.926]; `z_win` in [45,60,80]; `er_max` in [0.2625,0.35,0.4655]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 641.1 bps -> cost 0.017R at 11 bps RT, 0.034R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #48 (rsimr, SOLUSDC 1h), #75 (13_vwap_fade, SOLUSDT 15m)
- **Change:** 1h/15m -> 4h pooled.

#### F03 - VWAP z-fade, funding-aware
`zscore_fade` | 1h | FLOW7 (7 symbols) | side both | event-mode | prior **low**
- **Thesis:** F01 with a crowding veto: no long reversion when funding z>1, no short when z<-1.
- **Parameters:** `ref=vwap`, `z_win=100`, `z_in=2.5`, `z_out=0.3`, `er_n=20`, `er_max=0.3`, `rej=0.2`, `stop_atr=3`
- **Filters:** `funding` `z_max=1`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`
- **Star grid (7 configs):** `z_in` in [1.875,2.5,3.325]; `z_win` in [75,100,133]; `er_max` in [0.225,0.3,0.399]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 320.5 bps -> cost 0.034R at 11 bps RT, 0.069R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #75 (13_vwap_fade, SOLUSDT 15m)
- **Change:** adds funding veto.

#### F04 - RSI-2 / EMA200 snap-back, daily
`rsi_snap` | 1d | MAJ8 (8 symbols) | side both | event-mode | prior **low**
- **Thesis:** Connors RSI-2 extremes in the direction of the 200-day trend, exit when RSI normalises.
- **Parameters:** `rsi_n=2`, `lo=10`, `hi=90`, `exit_hi=60`, `exit_lo=40`, `trend_n=200`, `snap=False`, `stop_atr=2.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=10`
- **Star grid (7 configs):** `lo` in [8,10,13]; `trend_n` in [150,200,266]; `rsi_n` in [1,2,3]
- **Design arithmetic:** assumed ATR ~ 458.0 bps, stop ~ 1145.0 bps -> cost 0.01R at 11 bps RT, 0.019R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #21 (S05 HTF Trend Pullback (RSI-2), QQQ 1d), #67 (ds7, SPXUSDT 1h)
- **Change:** QQQ 1d / SPX 1h -> crypto 1d pooled MAJ8.

#### F05 - RSI-3 snap-back, 4h
`rsi_snap` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Entry on the first bar RSI exits the extreme (snap), trend-gated by EMA100.
- **Parameters:** `rsi_n=3`, `lo=15`, `hi=85`, `exit_hi=60`, `exit_lo=40`, `trend_n=100`, `snap=True`, `stop_atr=2.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=12`
- **Star grid (7 configs):** `lo` in [11,15,20]; `trend_n` in [75,100,133]; `rsi_n` in [2,3,4]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 534.2 bps -> cost 0.021R at 11 bps RT, 0.041R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #67 (ds7, SPXUSDT 1h)
- **Change:** NEW timeframe, snap entry.

#### F06 - RSI-14 30/70 in range regimes, 1h
`rsi_snap` | 1h | MAJ5 (5 symbols) | side both | event-mode | prior **low**
- **Thesis:** RSI-14 extremes only when efficiency <=0.3 (no trend gate): tests whether the regime gate rescues the textbook rule.
- **Parameters:** `rsi_n=14`, `lo=25`, `hi=75`, `exit_hi=50`, `exit_lo=50`, `trend_n=200`, `trend_gate=False`, `snap=False`, `stop_atr=3`
- **Filters:** `er` `n=20`, `hi=0.3`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`
- **Star grid (7 configs):** `lo` in [19,25,33]; `trend_n` in [150,200,266]; `rsi_n` in [10,14,19]
- **Design arithmetic:** assumed ATR ~ 80.1 bps, stop ~ 240.4 bps -> cost 0.046R at 11 bps RT, 0.092R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.0.
- **Replaces old:** #48 (rsimr, SOLUSDC 1h)
- **Change:** SOLUSDC single-market -> pooled MAJ5; ER regime gate; exit at RSI 50.

#### F07 - Streak exhaustion fade, 1h
`exhaustion_fade` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** 5 same-colour bars with shrinking body and falling volume; fade toward the 20-bar mean.
- **Parameters:** `k=5`, `vol_fall=True`, `mean_n=20`, `stop_buf=0.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=12`
- **Star grid (5 configs):** `k` in [4,5,7]; `mean_n` in [15,20,27]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #41 (QS-038 Momentum exhaustion reversal, SUIUSDT 5m)
- **Change:** 5m -> 1h (cost); deceleration defined on body and volume.

#### F08 - Streak exhaustion fade, 4h
`exhaustion_fade` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Same on 4h.
- **Parameters:** `k=4`, `vol_fall=True`, `mean_n=20`, `stop_buf=0.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=8`
- **Star grid (5 configs):** `k` in [3,4,5]; `mean_n` in [15,20,27]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #41 (QS-038 Momentum exhaustion reversal, SUIUSDT 5m)
- **Change:** NEW timeframe.

#### F09 - Pairs spread (6 pairs), 1h
`pairs_spread` | 1h | LIQ12 (12 symbols) | side both | weights-mode | prior **low**
- **Thesis:** Rolling level regression residual z>=2 with AR(1) half-life between 4 and 120 bars; exit at |z|<=0.5, stop |z|>=4, time stop 3 half-lives; dollar- and beta-weighted legs.
- **Parameters:** `pairs=[[ETHUSDT,BTCUSDT],[SOLUSDT,ETHUSDT],[LINKUSDT,ETHUSDT],[AVAXUSDT,SOLUSDT],[XRPUSDT,ADAUSDT],[DOGEUSDT,XRPUSDT]]`, `beta_win=720`, `hl_win=720`, `z_in=2`, `z_out=0.5`, `z_stop=4`, `hl_min=4`, `hl_max=120`, `t_mult=3`, `pair_gross=1`
- **Sizing:** `band=0`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `z_in` in [1.5,2,2.66]; `beta_win` in [540,720,958]; `hl_max` in [90,120,160]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW (the repo's cointegration rows were 0/15: HL gate and pair-by-pair attribution are the new safeguards).

#### F10 - Pairs spread (6 pairs), 4h
`pairs_spread` | 4h | LIQ12 (12 symbols) | side both | weights-mode | prior **low**
- **Thesis:** Same on 4h bars (half-life in bars of 4h).
- **Parameters:** `pairs=[[ETHUSDT,BTCUSDT],[SOLUSDT,ETHUSDT],[LINKUSDT,ETHUSDT],[AVAXUSDT,SOLUSDT],[XRPUSDT,ADAUSDT],[DOGEUSDT,XRPUSDT]]`, `beta_win=360`, `hl_win=360`, `z_in=2`, `z_out=0.5`, `z_stop=4`, `hl_min=2`, `hl_max=60`, `t_mult=3`, `pair_gross=1`
- **Sizing:** `band=0`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `z_in` in [1.5,2,2.66]; `beta_win` in [270,360,479]; `hl_max` in [45,60,80]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW timeframe.

#### F11 - Range-midpoint fade at ER<0.25, 1h
`zscore_fade` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Deviation from the 48-bar range midpoint in ER<0.25 regimes with a rejecting close; target midpoint.
- **Parameters:** `ref=mid`, `ref_n=48`, `z_win=100`, `z_in=2`, `z_out=0.3`, `er_n=20`, `er_max=0.25`, `rej=0.3`, `stop_atr=2.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`
- **Star grid (7 configs):** `z_in` in [1.5,2,2.66]; `z_win` in [75,100,133]; `er_max` in [0.1875,0.25,0.3325]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 267.1 bps -> cost 0.041R at 11 bps RT, 0.082R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Change:** NEW (range reference instead of VWAP).

#### F12 - EMA20 z-fade with rejection, 1h
`zscore_fade` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Bollinger-style stretch from EMA20 with a rejection close in a low-ER regime.
- **Parameters:** `ref=ema`, `ref_n=20`, `z_win=20`, `z_in=2.2`, `z_out=0.3`, `er_n=20`, `er_max=0.3`, `rej=0.4`, `stop_atr=2.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=16`
- **Star grid (7 configs):** `z_in` in [1.65,2.2,2.926]; `z_win` in [15,20,27]; `er_max` in [0.225,0.3,0.399]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 267.1 bps -> cost 0.041R at 11 bps RT, 0.082R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #48 (rsimr, SOLUSDC 1h)
- **Change:** NEW.

#### F13 - Streak exhaustion fade, daily
`exhaustion_fade` | 1d | MAJ8 (8 symbols) | side both | event-mode | prior **low**
- **Thesis:** 4 same-sign daily bars with deceleration; low turnover, cost-light.
- **Parameters:** `k=4`, `vol_fall=True`, `mean_n=10`, `stop_buf=0.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=5`
- **Sizing:** `risk_pct=0.0075`
- **Star grid (5 configs):** `k` in [3,4,5]; `mean_n` in [8,10,13]
- **Design arithmetic:** assumed ATR ~ 458.0 bps, stop ~ 916.0 bps -> cost 0.012R at 11 bps RT, 0.024R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #41 (QS-038 Momentum exhaustion reversal, SUIUSDT 5m)
- **Change:** NEW timeframe.

#### F14 - Pairs spread (6 pairs), daily
`pairs_spread` | 1d | LIQ12 (12 symbols) | side both | weights-mode | prior **low**
- **Thesis:** Daily pairs, slowest and cheapest variant.
- **Parameters:** `pairs=[[ETHUSDT,BTCUSDT],[SOLUSDT,ETHUSDT],[LINKUSDT,ETHUSDT],[AVAXUSDT,SOLUSDT],[XRPUSDT,ADAUSDT],[DOGEUSDT,XRPUSDT]]`, `beta_win=180`, `hl_win=180`, `z_in=2`, `z_out=0.5`, `z_stop=4`, `hl_min=2`, `hl_max=30`, `t_mult=3`, `pair_gross=1`
- **Sizing:** `band=0`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `z_in` in [1.5,2,2.66]; `beta_win` in [135,180,239]; `hl_max` in [22,30,40]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW timeframe.

#### F15 - Capitulation fade (volume climax), 1h
`zscore_fade` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** No regime gate: the condition is a volume z>=2.5 climax at a >=2.5 sigma deviation with a rejecting close.
- **Parameters:** `ref=vwap`, `z_win=100`, `z_in=2.5`, `z_out=0.3`, `er_n=20`, `er_max=1`, `rej=0.3`, `vz_min=2.5`, `stop_atr=3`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`
- **Star grid (7 configs):** `z_in` in [1.875,2.5,3.325]; `z_win` in [75,100,133]; `er_max` in [0.75,1,1.33]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 320.5 bps -> cost 0.034R at 11 bps RT, 0.069R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #75 (13_vwap_fade, SOLUSDT 15m)
- **Change:** NEW (climax variant).

### Family G - Flow & derivatives (12)

#### G01 - Funding-extreme fade with rollover, 1h
`funding_fade` | 1h | FLOW7 (7 symbols) | side both | event-mode | prior **med**
- **Thesis:** Funding z>=2 and above 0.01%/8h, price stretched >=2 ATR over EMA48 in the last 24 bars and rolling over through EMA12: crowd unwinding; funding received on the fade side.
- **Parameters:** `z_in=2`, `f_min=0.0001`, `n_ext=48`, `n_roll=12`, `ext_lb=24`, `ext_atr=2`, `stop_buf=0.5`, `stop_cap_atr=4`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=48`
- **Star grid (7 configs):** `z_in` in [1.5,2,2.66]; `ext_atr` in [1.5,2,2.66]; `n_ext` in [36,48,64]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #64 (S07 Funding Extreme Fade, ETHUSDT 1h), #96 (S07 Funding Extreme Fade, SUIUSDT 1h)
- **Change:** per-market rows (ETH/SUI) -> pooled FLOW7; z and absolute floor both required; stop beyond the extension high; 48-bar time stop.

#### G02 - Funding-extreme fade, 4h
`funding_fade` | 4h | FLOW7 (7 symbols) | side both | event-mode | prior **med**
- **Thesis:** Same on 4h with a stricter funding threshold.
- **Parameters:** `z_in=2.5`, `f_min=0.00015`, `n_ext=30`, `n_roll=6`, `ext_lb=12`, `ext_atr=1.5`, `stop_buf=0.5`, `stop_cap_atr=4`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=18`
- **Star grid (7 configs):** `z_in` in [1.875,2.5,3.325]; `ext_atr` in [1.125,1.5,1.995]; `n_ext` in [22,30,40]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #64 (S07 Funding Extreme Fade, ETHUSDT 1h), #96 (S07 Funding Extreme Fade, SUIUSDT 1h)
- **Change:** NEW timeframe.

#### G03 - Taker-flow drift bands, 1h
`flow_drift` | 1h | FLOW7 (7 symbols) | side both | event-mode | prior **low**
- **Thesis:** EWMA of taker imbalance crosses +1 sigma with price above day VWAP and no opposite cross in the last 6 bars; exit when it crosses zero.
- **Parameters:** `n=24`, `z_win=200`, `band=1`, `guard=6`, `exit_band=0`, `stop_atr=2.5`
- **Filters:** `htf` `tf=4h`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=72`
- **Star grid (7 configs):** `n` in [18,24,32]; `band` in [0.75,1,1.33]; `guard` in [4,6,8]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 267.1 bps -> cost 0.041R at 11 bps RT, 0.082R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #19 (S01 Taker-Flow Drift Bands, QQQ 1d), #95 (S01 Taker-Flow Drift Bands, SUIUSDT 1h)
- **Change:** QQQ 1d row dropped (no taker data on equities); crypto 1h pooled FLOW7; anti-whipsaw guard parametrised.

#### G04 - Donchian-48 with taker-flow confirmation
`donchian_trend` | 1h | FLOW7 (7 symbols) | side both | event-mode | prior **low**
- **Thesis:** Breakouts confirmed by aggressive same-side flow (imbalance EWMA z>=0.5) and 4h trend; unconfirmed breakouts are the false-break pool.
- **Parameters:** `N=48`, `N_exit=16`, `stop_atr=2`
- **Filters:** `flow` `n=24`, `z_min=0.5`; `htf` `tf=4h`, `ema=50`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `trail_atr=3`
- **Star grid (7 configs):** `N` in [36,48,64]; `N_exit` in [12,16,21]; `stop_atr` in [1.5,2,2.66]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #5 (S02 Donchian + Flow Breakout, QQQ 1d), #14 (S02 Donchian + Flow Breakout, XRPUSDT 1h), #52 (S02 Donchian + Flow Breakout, SUIUSDT 1h), #60 (S02 Donchian + Flow Breakout, ETHUSDT 1h), #66 (S02 Donchian + Flow Breakout, HYPEUSDT 1h), #70 (S02 Donchian + Flow Breakout, JUPUSDT 1h), #91 (S02 Donchian + Flow Breakout, SOLUSDT 1h)
- **Change:** S02 per-market bundles (7 rows) -> one pooled book; flow confirmation made explicit and tested by ablation against A04/A05.

#### G05 - Price/CVD divergence, 1h
`flow_divergence` | 1h | FLOW7 (7 symbols) | side both | event-mode | prior **low**
- **Thesis:** New 24-bar closing high not confirmed by 24-bar taker delta (>=0.75 sigma below its 24-bar peak): weak-participation fade.
- **Parameters:** `N=24`, `cvd_win=24`, `div_min=0.75`, `stop_buf=0.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2`, `max_hold=24`
- **Star grid (7 configs):** `N` in [18,24,32]; `cvd_win` in [18,24,32]; `div_min` in [0.5625,0.75,0.9975]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #9 (smqe11, SUIUSDT 1h), #20 (smqe11, SOLUSDT 1h), #84 (cvrmd, XRPUSDT 1h)
- **Change:** CVRMD/SMQE composite (VWAP band + RSI + MACD + CVD slope) reduced to the single testable divergence; composite stacking removed.

#### G06 - Price/CVD divergence, 4h
`flow_divergence` | 4h | FLOW7 (7 symbols) | side both | event-mode | prior **low**
- **Thesis:** Same on 4h.
- **Parameters:** `N=20`, `cvd_win=12`, `div_min=0.75`, `stop_buf=0.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=2`, `max_hold=12`
- **Star grid (7 configs):** `N` in [15,20,27]; `cvd_win` in [9,12,16]; `div_min` in [0.5625,0.75,0.9975]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 427.4 bps -> cost 0.026R at 11 bps RT, 0.051R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #9 (smqe11, SUIUSDT 1h)
- **Change:** NEW timeframe.

#### G07 - Absorption reversal, 1h
`absorption_reversal` | 1h | FLOW7 (7 symbols) | side both | event-mode | prior **low**
- **Thesis:** High volume, narrow range and one-sided taker imbalance with the close against it: aggressors absorbed.
- **Parameters:** `vz_min=2`, `rng_max=0.8`, `imb_min=0.15`, `clv_min=0.2`, `stop_buf=0.25`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `target_r=1.5`, `max_hold=12`
- **Star grid (7 configs):** `vz_min` in [1.5,2,2.66]; `rng_max` in [0.6,0.8,1.064]; `imb_min` in [0.1125,0.15,0.1995]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Change:** NEW.

#### G08 - BTC->alt lead-lag, 1h
`lead_lag` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** BTC 4-bar move >=1.5 sigma; the alt has covered less than the beta-implied part (gap>=0.5 sigma): enter the alt in BTC's direction for up to 8 bars.
- **Parameters:** `m=4`, `thr_z=1.5`, `gap_min=0.5`, `beta_win=500`, `stop_atr=2.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=8`
- **Star grid (7 configs):** `m` in [3,4,5]; `thr_z` in [1.125,1.5,1.995]; `gap_min` in [0.375,0.5,0.665]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 267.1 bps -> cost 0.041R at 11 bps RT, 0.082R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Change:** NEW (v1 prompt category G).

#### G09 - BTC->alt lead-lag, 4h
`lead_lag` | 4h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Same on 4h bars (12h impulse, 24h hold).
- **Parameters:** `m=3`, `thr_z=1.5`, `gap_min=0.5`, `beta_win=300`, `stop_atr=2.5`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=6`
- **Star grid (7 configs):** `m` in [2,3,4]; `thr_z` in [1.125,1.5,1.995]; `gap_min` in [0.375,0.5,0.665]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 534.2 bps -> cost 0.021R at 11 bps RT, 0.041R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Change:** NEW timeframe.

#### G10 - XS taker-flow rank, 4h
`xs_factor` | 4h | FLOW7 (7 symbols) | side both | weights-mode | prior **low**
- **Thesis:** Rank 7 names by 3-day mean taker imbalance, long top-2 / short bottom-2, beta-neutral.
- **Parameters:** `factor=taker_flow`, `L=18`, `k=2`, `reb=18`, `side=ls`, `weights=inv_vol`, `vol_n=180`, `beta_neutral=True`, `beta_win=540`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [14,18,24]; `k` in [1,2,3]; `reb` in [14,18,24]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 2.5.
- **Change:** NEW (v1 prompt category F).

#### G11 - XS volume-surprise (attention) rank, daily
`xs_factor` | 1d | LIQ12 (12 symbols) | side both | weights-mode | prior **low**
- **Thesis:** Names with the largest 7-day average volume z-score vs their 30-day history are bought, the quietest sold (attention effect).
- **Parameters:** `factor=vol_surprise`, `L=7`, `vz_n=30`, `k=3`, `reb=7`, `side=ls`, `weights=inv_vol`, `vol_n=30`, `beta_neutral=True`, `beta_win=90`, `gross=1`
- **Sizing:** `band=0.05`, `gross_cap=2`, `lev_cap=2`
- **Star grid (7 configs):** `L` in [5,7,9]; `k` in [2,3,4]; `reb` in [5,7,9]
- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ 3.0.
- **Change:** NEW.

#### G12 - Taker-flow drift, 4h
`flow_drift` | 4h | FLOW7 (7 symbols) | side both | event-mode | prior **low**
- **Thesis:** Same drift rule on 4h bars.
- **Parameters:** `n=12`, `z_win=120`, `band=1`, `guard=3`, `exit_band=0`, `stop_atr=3`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`
- **Star grid (7 configs):** `n` in [9,12,16]; `band` in [0.75,1,1.33]; `guard` in [2,3,4]
- **Design arithmetic:** assumed ATR ~ 213.7 bps, stop ~ 641.1 bps -> cost 0.017R at 11 bps RT, 0.034R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #19 (S01 Taker-Flow Drift Bands, QQQ 1d), #95 (S01 Taker-Flow Drift Bands, SUIUSDT 1h)
- **Change:** NEW timeframe.

### Family H - Calendar (5)

#### H01 - Weekend move fade (Sun 22:00 UTC)
`calendar_window` | 1h | MAJ8 (8 symbols) | side both | event-mode | prior **low**
- **Thesis:** Fri-close-to-Sun 48h move of >=1 sigma is faded at Sunday 22:00 UTC for 24 hours (thin weekend liquidity overshoots).
- **Parameters:** `hour=22`, `dow=6`, `ref_h=48`, `mode=fade`, `thr_z=1`, `stop_atr=2`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=24`
- **Star grid (5 configs):** `thr_z` in [0.75,1,1.33]; `ref_h` in [36,48,64]
- **Design arithmetic:** assumed ATR ~ 93.5 bps, stop ~ 187.0 bps -> cost 0.059R at 11 bps RT, 0.118R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #33 (S46 weekend-gap fade, BTCUSDT 1h)
- **Change:** 'gap >1%' (no gap exists on 24/7 perps) -> 48h move in sigma units; pooled MAJ8.

#### H02 - Sunday-night reversal, long-only
`calendar_window` | 1h | MAJ8 (8 symbols) | side long | event-mode | prior **low**
- **Thesis:** After a >=1 sigma down move over the Sunday, buy the Sunday-night close and hold 12 hours.
- **Parameters:** `hour=23`, `dow=6`, `ref_h=24`, `mode=fade`, `thr_z=1`, `stop_atr=2`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=12`
- **Star grid (5 configs):** `thr_z` in [0.75,1,1.33]; `ref_h` in [18,24,32]
- **Design arithmetic:** assumed ATR ~ 93.5 bps, stop ~ 187.0 bps -> cost 0.059R at 11 bps RT, 0.118R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.5.
- **Replaces old:** #17 (Sunday-to-Monday reversion, ETHUSDT 1h)
- **Change:** 1-ATR rule from the Sunday open -> sigma-scaled 24h move; long-only as in the source.

#### H03 - US cash-open impulse follow
`calendar_window` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** Weekday: the 3h move into 14:00 UTC (>=0.5 sigma) continues for 4 hours around the US cash open.
- **Parameters:** `hour=14`, `dow=[0,1,2,3,4]`, `ref_h=3`, `mode=follow`, `thr_z=0.5`, `stop_atr=2`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=4`
- **Star grid (5 configs):** `thr_z` in [0.375,0.5,0.665]; `ref_h` in [2,3,4]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #39 (Hour-of-day filter, JUPUSDT 1h)
- **Change:** 'EMA cross only at 14-17 UTC' -> impulse-follow at 14:00 UTC.

#### H04 - Turn-of-month long bias
`calendar_window` | 1h | MAJ5 (5 symbols) | side both | event-mode | prior **low**
- **Thesis:** Long the last two days of each month (flow/rebalance seasonality), 72-hour hold; deliberately the weakest prior in the pack.
- **Parameters:** `hour=0`, `eom_days=2`, `mode=long`, `stop_atr=3`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=72`
- **Star grid (1 configs):** 
- **Design arithmetic:** assumed ATR ~ 80.1 bps, stop ~ 240.4 bps -> cost 0.046R at 11 bps RT, 0.092R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 2.0.
- **Change:** NEW.

#### H05 - UTC-daily-open drift follow
`calendar_window` | 1h | LIQ12 (12 symbols) | side both | event-mode | prior **low**
- **Thesis:** The first 4 hours after the UTC day open move >=1 sigma; follow for 8 more hours.
- **Parameters:** `hour=4`, `ref_h=4`, `mode=follow`, `thr_z=1`, `stop_atr=2`
- **Exits / entry guards:** `cooldown=1`, `max_cost_R=0.25`, `max_hold=8`
- **Star grid (5 configs):** `thr_z` in [0.75,1,1.33]; `ref_h` in [3,4,5]
- **Design arithmetic:** assumed ATR ~ 106.8 bps, stop ~ 213.7 bps -> cost 0.051R at 11 bps RT, 0.103R at 22 bps; gross edge needed >= 22 bps/trade; effective breadth ~ 3.0.
- **Replaces old:** #39 (Hour-of-day filter, JUPUSDT 1h)
- **Change:** NEW.

## 9. Pre-registration and run protocol

1. `python run.py prereg` writes `PREREG.json` (pack hash, registry hash, gates, dates, cost levels). **Commit it before touching real data.**
2. Phases: DEV < 2025-10-01 (tuning allowed, star grid only); VAL from 2025-11-01 is contaminated by earlier looks and counts as DEV-grade evidence only; the clean holdout is **forward data only** (> pack freeze date 2026-11-29), queried once per strategy and counted.
3. `python run.py all --data-dir <data> --until 2025-10-01 --grid --ledger-trials <N from results/_trial_ledger.json>`: one JSON per strategy with `run_id = sha256(pack bytes + spec + costs + data fingerprint)[:16]`.
4. Verdict per strategy from its own artifact: all of G1-G9 and G11 on DEV, every star-grid neighbour PF > 1, the timing null p <= 0.10, then G10 on the forward holdout. Anything else is *research*, not *validated*.
5. Report the number of strategies run (the ledger), not only survivors: DSR deflates by it. Running 100 strategies with ~0 prior survivors implies a multiple-testing burden - expect to see `0/100` unless a real edge is present, and treat 1-3 weak passes at n_trials ~ 860 with suspicion.

### How to run

```bash
pip install numpy pandas scipy
python selftest.py --quick          # synthetic verification (~30 s)
python run.py list
python run.py run A02 --data-dir /path/to/backtest/data --until 2025-10-01 --grid --out results_v3
python run.py all --synthetic       # plumbing check on synthetic data (run_id prefix SYN-)
python build_docs.py                # regenerate this document and strategies.json
```

Data layout read by `core.load_panel` (as found in the repo at HEAD 16ec0e6 - verify against your data directory): `binance_klines_{15m|1h}/{SYM}_{tf}.csv` (columns `open_ts, open, high, low, close, volume`), `binance_klines_5m_taker/{SYM}_5m.csv` (`taker_buy_base_vol`, aggregated to the bar), `binance_funding/{SYM}_funding.json` (`[{"t": ms, "r": rate}]`). 4h and 1d bars are resampled from 1h.

## 10. Verification performed (synthetic data only)

`selftest.py` (43 checks at the time of writing): registry integrity (100 unique ids, <= 3 free parameters, all ranks covered); **truncation invariance for every strategy** (signals on a prefix equal signals on the full series -> no look-ahead); hand-computed known answers for long and short stops, take-profit, same-bar ties, gap-through, funding sign and timing, time exit, refused entries; accounting identity `equity_end - 1 == sum(pnl)`; weights-engine known answers; statistics behaviour (PBO ~ 0.5 on noise, RC/SPA do not reject noise and do reject a planted drift, HAC beta recovery, timing null flags perfect foresight and not random timing); **null calibration** on an arithmetic-martingale synthetic market (no edge by construction): mean net expectancy ~ -cost, G1 false-pass 2.9% over 104 book-runs (nominal 5%), joint gate false-pass 0/104; **planted-edge power**: trend, mean-reversion and cross-sectional drift are detected.

**Known limitation found during calibration.** In a separate 30-seed x 15-book calibration, G1 false-passes were elevated on very low-n, slow books (A03 5/30 at n ~ 90, C14 3/30 at n ~ 30, B10 3/30, A10 3/30; nominal 5% = 1.5/30). G2 (n >= 100) already blocks a verdict on those books; read MinTRL before trusting any G1 pass with n < 150, and treat A03/C14/D16 as informational.

## 11. Limitations (what this pack does not do)

- **No real-data results.** Everything numeric about performance must come from a run artifact.
- Parameters are a-priori structural values (round numbers, standard lookbacks), not optimised; they can still be wrong. The star grid tests *fragility*, not optimality.
- Bar-level simulation: no order-book, queue position or partial fills; intrabar stop/target ordering uses the stop-first convention. Slippage is a flat 0.5 bps/side (+2 bps on stops) - thin names (SUI, HYPE, JUP in LIQ12/FLOW7) may need the resolved per-symbol cost from the repo's cost file (G8 at 22 bps is the safety net).
- Funding rates are applied at settlement instants from the data; no borrow/ADL/liquidation-cascade model beyond the MAE-vs-liquidation test.
- `n_trials` for DSR defaults to a lower bound; set `--ledger-trials` from the append-only ledger. D08 (sweep + FVG) originally ran with the audit-A1 early HTF exposure: its three source rows need a clean re-run, and this rewrite already reads the last closed daily bar.
- Weights-mode books are few observations (invested weeks): a 2-year sample gives ~100 weeks, so G2 binds. Pairs and vol-managed beta are structural/risk-premia books and may fail G5 by construction (they are beta-aware, not alpha-proven).
- The forward holdout means the first *clean* verdict needs calendar time; a rushed verdict on contaminated VAL data is not a verdict.
