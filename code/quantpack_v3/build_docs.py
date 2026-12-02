"""build_docs.py - generates STRATEGY_PACK_V3.md, strategies.json and README.md from registry.py (single source of truth).

    python build_docs.py [--out DIR]

Asserts that every one of the 100 legacy ranks (data/legacy_top100.json) is covered by at least one rewritten strategy.
No performance number is written anywhere: only definitions, parameters and design arithmetic (assumed vols, not results).
"""
import argparse, json, math, os, sys, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
from scipy import stats as sps
import registry as R
import run

LEG = {x["rank"]: x for x in json.load(open(os.path.join(HERE, "data", "legacy_top100.json"), encoding="utf-8"))}

# ------------------------------------------------------------------------------------------------ template logic (formal, matches templates.py)
LOGIC = {
 "donchian_trend": "Long when close > max(high[t-N..t-1]) (first bar of the break if `fresh`), optional ER(er_n) >= er_min and volume > vol_mult x SMA20(volume). Mirror for shorts. Stop = close -/+ stop_atr x ATR14 (or opposite side of the box / exit channel, capped at stop_cap_atr). Signal exit = close beyond the N_exit-bar opposite channel.",
 "breakout_retest": "Arms on the first close beyond the N-bar channel (level L = channel edge). Within W bars, entry on a bar that touches L +/- tol_atr x ATR, closes back on the breakout side and is a bullish/bearish candle. Disarms if close < L - tol x ATR. Stop = min(low since break, L) - stop_buf x ATR.",
 "ema_pullback": "Trend = EMA(fast) > EMA(slow) and EMA(slow) rising over slope_n bars. Entry on close crossing back above EMA(fast) after a pb-bar low that stayed >= EMA(slow) and dipped >= dip_atr x ATR below EMA(fast). Stop = pullback low - stop_buf x ATR clipped to [stop_min_atr, stop_max_atr]. Exit: close < EMA(slow).",
 "keltner_burst": "Close crosses above EMA(n) + k x ATR(n) with ER >= er_min and ATR14/ATR100 >= ar_min (volatility expanding). Stop = stop_atr x ATR. Exit: close back through the EMA midline.",
 "trend_tstat": "t-statistic of the OLS slope of log-price over L bars. Enter when t crosses thr_in (2.0-2.5) from below, exit when t < thr_out (hysteresis limits turnover). Stop = stop_atr x ATR.",
 "ha_trend": "Heikin-Ashi bars; entry on the m-th consecutive flat-bottom green HA bar (low >= HA-open - tol x ATR). Exit when HA colour flips. Stop = stop_atr x ATR.",
 "squeeze_release": "Squeeze = Bollinger(n,k_bb) inside Keltner(n,k_kc) ('ttm') or BB width in the bottom q percentile of pct_win bars ('pct'). On release after >= min_len squeeze bars (within `grace` bars), enter in the direction of rising/falling (close - SMA(n)). Stop = stop_atr x ATR.",
 "compression_break": "Box of the last m bars <= box_atr x ATR(t-1) (optionally ATR14/ATR100 <= ratio_max); box sits in the upper/lower `third` of the prior R-bar range; entry on close beyond the box with close-location >= close_frac. Stop = opposite box edge -/+ stop_buf x ATR.",
 "vol_expansion_break": "Volatility-regime change + channel break. 'rv_cross': realised-vol percentile >= p_hi after being <= p_lo within k bars; 'atr_expand': ATR up by exp_min vs k bars ago and percentile >= min_rank; 'range_exp': bar range >= rng_atr x ATR with close-location >= clv_min. Entry on close beyond the N-bar channel (first bar only). Stop = stop_atr x ATR.",
 "displacement_hold": "Displacement bar: body >= disp_atr x ATR(t-1) and body >= body_frac x range. Its midpoint must hold on closes for hold_min..hold_max bars; entry on a close beyond the micro-consolidation's high/low. Stop = min(midpoint, consolidation low) - stop_buf x ATR.",
 "choch_retest": "Swings confirmed with lag k. Prior up-structure (HH+HL) then a close through the last swing low = bearish CHoCH (optionally with volume-z >= brk_vz and ER <= er_max). Within W bars enter short on a retest of the broken level (touch within tol_atr x ATR, close below it, bearish candle); abort if price reclaims by inv_atr x ATR. Stop = highest high since the break (or swing high) + stop_buf x ATR, capped at stop_cap_atr. Mirror for longs.",
 "bos_continuation": "'bos': in confirmed trend structure, close beyond the last swing extreme by dist_atr x ATR(t-1) (first bar only); stop under the last swing low. 'fib': inside the latest leg (>= leg_min_atr x ATR), a bar that dips into the fib_lo..fib_hi retracement zone and closes back with the trend. Exit: close beyond the opposite swing.",
 "fvg_retrace": "3-bar imbalance (gap >= gap_atr x ATR, middle bar body >= mid_body_atr x ATR), optionally only if a prior-day H/L was swept within sw_lb bars. Entry within W bars when price retraces into the gap and closes back through its midpoint with a confirming candle; zone dies if the bar closes through the far edge. Stop = far edge -/+ stop_buf x ATR.",
 "order_block_retest": "Displacement bar (body >= disp_atr x ATR and close beyond the lb-bar extreme) marks the last opposite candle within ob_lb bars as the order block. Entry within W bars on a retest of the block that closes back through its midpoint; invalid if close < block low. Stop = block extreme -/+ stop_buf x ATR.",
 "range_sweep_reversal": "Modes: 'wick' (stop-run beyond the N-bar extreme by >= min_sweep_atr x ATR, close back inside, close-location >= clv_min, >= `touches` prior tests of the level, volume-z >= vz_min), 'failed_break' (close beyond the channel that closes back inside within fb_bars), 'zone' (equal swing highs/lows within zone_tol_atr x ATR with a rejection wick >= wick_min), 'session' (prior-day high/low sweep). Target = range midpoint (or opposite swing). Stop = sweep extreme +/- stop_buf x ATR.",
 "zscore_fade": "z = (close - ref) / rolling_std(close - ref, z_win) with ref = daily-anchored VWAP, EMA(ref_n) or the ref_n-bar midpoint. Fade when |z| >= z_in and efficiency ratio <= er_max (non-trending regime), optionally with rejection candle and volume-z. Target = ref, signal exit at |z| <= z_out, stop = stop_atr x ATR.",
 "rsi_snap": "RSI(rsi_n, default 2) <= lo (or crosses back above lo if `snap`), long only above EMA(trend_n); mirrored for shorts. Exit when RSI >= exit_hi (shorts: <= exit_lo). Stop = stop_atr x ATR.",
 "exhaustion_fade": "k consecutive same-colour candles with shrinking body (and volume); fade at the next close. Target = SMA(mean_n). Stop = k-bar extreme +/- stop_buf x ATR.",
 "calendar_window": "Entries only at the closing hour / day-of-week / end-of-month windows declared; mode 'fade'/'follow' conditions on the preceding ref_h-hour move normalised by realised vol (|z| >= thr_z), 'long'/'short' are unconditional. Stop = stop_atr x ATR; exits are max_hold / trail only.",
 "funding_fade": "Crowded positioning: funding z-score >= z_in and last funding >= f_min (crowded longs) after a price extension >= ext_atr x ATR above EMA(n_ext) within ext_lb bars, then a cross back under EMA(n_roll). Short (mirror for longs). Target = EMA(n_ext). Stop = extension extreme + stop_buf x ATR, capped.",
 "flow_drift": "EMA of taker-buy imbalance, z-scored over z_win; long when z crosses +band from below, price above daily VWAP and no recent opposite cross (guard). Exit when z falls below exit_band. Stop = stop_atr x ATR.",
 "flow_divergence": "Price makes an N-bar high while the rolling CVD (taker imbalance x volume / SMA50(volume)) fails to confirm by >= div_min x its 200-bar std -> short (mirror for longs). Stop = 3-bar extreme +/- stop_buf x ATR.",
 "absorption_reversal": "High-volume (vol-z >= vz_min) narrow bar (range <= rng_max x ATR) with heavy one-sided taker flow (|imbalance| >= imb_min) but the close located against the flow (close-location opposite by >= clv_min) = absorption; trade against the flow. Stop = bar extreme +/- stop_buf x ATR.",
 "lead_lag": "BTC moves m bars by >= thr_z sigma; the follower's beta-expected move minus its realised move, normalised by its own sigma, >= gap_min -> trade the follower in BTC's direction (first bar only). Stop = stop_atr x ATR.",
 "xs_factor": "Weights-mode. At each rebalance (every `reb` bars) rank eligible assets by a factor (mom, mom_ra, resid_mom, high_prox, lowvol, lowbeta, max_eff, reversal, carry, taker_flow, vol_trend, vol_surprise); long top-k / short bottom-k (or long-only), inverse-vol or equal weights per leg, optional beta-neutral leg scaling (clip 0.5-2), optional absolute/symmetric momentum gate, optional vol target (correlation-adjusted) and gross cap. Trade only moves of >= `band` weight (absolute weight difference).",
 "tsmom_vt": "Weights-mode. Per-asset time-series momentum z = ROC(L) / (sigma x sqrt(L)); long when z >= thr_in, short when z <= -thr_in (unless long-only), flat when it falls back through thr_out. Position = sign x min(w_max, asset_vol_target / sigma), equal-risk across assets, gross-capped.",
 "pairs_spread": "Weights-mode. Rolling level regression log A on log B (beta_win); z of the residual; enter at |z| >= z_in only if the AR(1) half-life is within [hl_min, hl_max] bars and beta > 0.2; exit at |z| <= z_out, stop at |z| >= z_stop, time stop t_mult x half-life. Beta-weighted legs, equal pair gross.",
 "managed_beta": "Weights-mode. Per-asset long exposure = clip(target_vol / realised_vol(vol_win), 0, cap) if close > EMA(trend_n) else 0; equal split across assets. A volatility-managed, trend-gated beta book, not an alpha claim.",
}

FILTERS = {
 "htf": "closed-bar higher-timeframe EMA trend sign (long needs close > EMA, short needs <); optional slope agreement. Lag-1 closed HTF bar only (audit A1 class).",
 "regime": "market-regime asset(s) (default BTC daily EMA200): modes with / bull_only / bear_only.",
 "atr_pct": "ATR/price percentile (rolling win bars) within [lo, hi] - avoids dead and panic volatility.",
 "er": "Kaufman efficiency ratio (n) within [lo, hi] - trend vs chop gate.",
 "vol_z": "volume z-score (n) >= min.",
 "flow": "taker-imbalance EMA z-score agrees with the trade side (>= z_min).",
 "funding": "blocks entries into crowded funding (long blocked if funding z > z_max; short blocked if z < -z_max).",
 "hours": "entry only when the bar's closing UTC hour is in the list.",
 "dow": "entry only on listed UTC weekdays (Mon=0).",
}


def fmt_val(v):
    if isinstance(v, float):
        return f"{v:g}"
    if isinstance(v, (list, tuple)):
        return "[" + ",".join(fmt_val(x) for x in v) + "]"
    if isinstance(v, dict):
        return "{" + ", ".join(f"{k}={fmt_val(x)}" for k, x in v.items()) + "}"
    return str(v)


def kv(d):
    return ", ".join(f"`{k}={fmt_val(v)}`" for k, v in d.items()) if d else "-"


def sz_diff(sz):
    return {k: v for k, v in sz.items() if R.SZ.get(k) != v}


def table(rows, header):
    out = ["| " + " | ".join(header) + " |", "|" + "|".join("---" for _ in header) + "|"]
    for r in rows:
        out.append("| " + " | ".join(str(c) for c in r) + " |")
    return "\n".join(out)


def legacy_inverse():
    inv = {}
    for s in R.REG:
        for k in s["rw"]:
            inv.setdefault(k, []).append(s["id"])
    return inv


def nreq_table():
    rows = []
    for ir in (0.30, 0.25, 0.20, 0.15, 0.10):
        rows.append([f"{ir:.2f}", f"{((sps.norm.ppf(0.95) + sps.norm.ppf(0.8)) / ir) ** 2:.0f}"])
    return table(rows, ["per-trade IR (mean/std of net trade return)", "trades needed (one-sided a=0.05, power 0.8)"])


def build(out_dir):
    os.makedirs(out_dir, exist_ok=True)
    inv = legacy_inverse()
    missing = sorted(set(LEG) - set(inv))
    assert not missing, f"legacy ranks not covered: {missing}"
    assert len(R.REG) == 100 and len({s['id'] for s in R.REG}) == 100
    total_cfg = run.total_configs()
    n_trials_default = run.LEDGER_TRIALS_DEFAULT + total_cfg
    spec_hash = hashlib.sha256(json.dumps(run.jsonable(R.REG), sort_keys=True).encode()).hexdigest()[:16]
    fam_counts = {f: sum(1 for s in R.REG if s["fam"] == f) for f in R.FAM}
    tf_counts = {}
    for s in R.REG:
        tf_counts[s["tf"]] = tf_counts.get(s["tf"], 0) + 1
    n_event = sum(1 for s in R.REG if s["mode"] == "event")
    L = []
    A = L.append

    # ------------------------------------------------------------------------------------------------ 0. header
    A("# QUANTPACK v3 - the 100 strategies rewritten\n")
    A(f"Rewrite of `top100_2026-11-09_con_estrategias.md` for `mancas21/backtest` (HEAD 16ec0e6). Registry hash `{spec_hash}`; {total_cfg} star-grid configurations; default `n_trials` for G7 = {run.LEDGER_TRIALS_DEFAULT} (ledger lower bound) + {total_cfg} = **{n_trials_default}**.\n")
    A("## 0. Status - read this first\n")
    A("- **Nothing in this pack has been run on real data.** There is no backtest number, no PF, no equity curve and no 'expected return' anywhere in this document. REGLA 0: a number exists only if a `run_id` artifact contains it.")
    A("- What exists: (1) an executable spec of 100 strategies (`registry.py`, mirrored in `strategies.json`), (2) the signal library, event engine, weights engine and statistics battery that run them, (3) a self-test on **synthetic** data (`selftest.py`, labelled `SYN-`) that proves causality, accounting and calibration, (4) pre-registration tooling.")
    A("- The prior from the repo is unfavourable: zero confirmed survivors from 200+ tested strategies; the only validated survivor is MP-18 (cross-sectional momentum); directional mean reversion, trend, breakout, session and scalping books went 0/N; intraday books are cost-dominated. The pack is built around that: more breadth per strategy, costs stated in R before any run, fewer free parameters, weights-mode books for cross-sectional/market-neutral ideas, and 81 of 100 strategies carry an explicit `low` prior.")
    A("- `prior` (low/med/high) is a subjective a-priori credibility label for sorting the work queue, **not** a forecast. `high` = B01-B04: the cross-sectional momentum family closest to MP-18.")
    A("- One REGLA-1 rule applies: one strategy, one verdict. Each of the 100 ids gets exactly one pre-registered verdict from its own run; templates are shared code, not shared verdicts.\n")

    # ------------------------------------------------------------------------------------------------ 1. design
    A("## 1. What changed vs the old top-100 and why\n")
    A("The old list (per its own header) ranks reproducible artifacts by in-sample profit factor, ties by trade count, with n >= 30, PF > 1 and positive net return; each row is one strategy on one market. At n >= 30 per row and ranking by in-sample PF, that list mostly measures selection. The rewrite changes the unit of analysis and the evidence standard:\n")
    A("| Old list | New pack |\n|---|---|")
    A("| one strategy x one market per row, n >= 30 | one strategy x a declared universe (BTC / CORE3 / MAJ5 / MAJ8 / LIQ12 / FLOW7), trades pooled; G2 needs n >= 100 and >= 30 per symbol |")
    A("| ranked by in-sample PF | no ranking by performance; <= 3 free parameters per strategy, a-priori round values, a one-at-a-time star grid (lo/base/hi) where every neighbour must pass |")
    A("| PF > 1 and net > 0 | cluster-bootstrap lower bound, PSR/DSR/MinTRL, PBO-CSCV, White RC, Hansen SPA, circular-shift timing null, HAC alpha, drawdown bootstrap, purged splits, concentration and cost-stress tests |")
    A("")
    A("Also new:\n")
    A("- **Cost in R before the run:** `design_arith` states the round-trip cost in R for an assumed vol class and `max_cost_R` (default 0.25R) refuses entries whose stop is too tight for the cost.")
    A("- **No stopless entries:** the engine refuses NaN or wrong-side stops; MAE and the MTM path are recorded for G9.")
    A("- **Closed-bar HTF only:** HTF context reads the last fully closed bar (lag 1), proven by the truncation-invariance test over all 100 strategies. (D08's three source rows ran with the repo's audit-A1 early HTF exposure.)")
    A("- **Weights-mode engine** for cross-sectional / market-neutral ideas (rebalance, bands, turnover cost, funding) with the invested UTC week as the observation unit, because the repo's only validated survivor (MP-18) is cross-sectional momentum.\n")
    A(f"Composition: {n_event} event-mode and {100 - n_event} weights-mode strategies; families " + ", ".join(f"{k} {R.FAM[k]} = {v}" for k, v in fam_counts.items()) + f"; timeframes " + ", ".join(f"{k}: {v}" for k, v in sorted(tf_counts.items())) + ". Every old rank 1-100 is covered by at least one new strategy (section 7, asserted at build time); strategies with an empty 'replaces' list are new hypotheses added to cover mechanisms the old list lacked (cross-sectional factors, vol-managed beta, funding carry, pairs, flow divergence).\n")

    # ------------------------------------------------------------------------------------------------ 2. architecture
    A("## 2. Architecture\n")
    A("```\nregistry.py   100 specs = template x filter stack x exit x sizing x universe  (+ star grid, thesis, mapping)\ntemplates.py  28 causal signal templates (24 event, 4 weights) + filter stack\nengine.py     event engine (per symbol) -> pooled portfolio  |  weights engine\nstats.py      gates G1-G11 + extras  (pure functions of the trade/daily arrays)\nrun.py        orchestration, run_id, JSON artifact, prereg\nsynth.py      synthetic panels for self-tests ONLY\nselftest.py   truncation invariance, known answers, identities, null calibration, planted-edge power\n```\n")
    A("### 2.1 Execution contract (identical for all 100)\n")
    A("- Signals are computed on **closed** bars; fills happen at the **next bar's open**. Higher-timeframe context uses the last fully closed HTF bar only.")
    A("- Costs: fee 5 bps/side + slippage 0.5 bps/side = **11 bps round trip** (the repo default). Stop fills pay an extra 2 bps. Take-profit fills pay side slippage (conservative). Cost scenarios 11/14/22 bps are recomputed in G8.")
    A("- Same-bar tie between stop and target: **stop first**. Gap through the stop at the open: fill at the **open**, not the stop.")
    A("- Funding is charged at each symbol's own settlement instants: every settlement `s` with `ts[entry] < s <= ts[exit]` (a settlement exactly at the exit open is charged - conservative). Longs pay positive funding, shorts receive it.")
    A("- One position per symbol; `cooldown` bars after an exit; trailing stops are chandelier (extreme -/+ trail x ATR), updated on the close, effective next bar. No stopless entries; minimum risk 15 bps; entry refused if `cost_R = RT_cost / risk_fraction > max_cost_R`.")
    A("- Trade statistics (expectancy, PF, bootstrap, G1-G6, G8, G11) use **per-trade net returns at fixed size** over *all signals*, as in the repo. Equity statistics (Sharpe, DD, G5, G7, G9) use the pooled, capped portfolio: size = `risk_pct x equity / risk_fraction`, capped by `lev_cap` per trade, `max_gross` open notional / equity, `max_heat` open risk / equity (a trade that does not fit is skipped, `w = 0`). Equity is marked to market every bar.")
    A("- Default sizing: `risk_pct` 0.5% (0.75% on daily books), `lev_cap` 3, `max_gross` 3, `max_heat` 3%, maintenance margin 0.5%.\n")
    A("### 2.2 Weights engine\n")
    A("Target weights are decided on the close of bar t and traded at the open of t+1. Return over a bar = open-to-open. Turnover cost = sum |w_target - w_drifted| x (fee + slippage) = 5.5 bps per unit traded per side. A **band** suppresses re-trades smaller than `band` per asset (a position going to zero or flipping always trades). Funding is charged on held weights. The observation unit for gates G1-G6/G8/G11 is one **invested UTC week** (weekly compounded net return), independent of rebalance triggers; hence n >= 100 means >= 100 invested weeks.\n")

    # ------------------------------------------------------------------------------------------------ 3. maths
    A("## 3. Mathematics and statistics\n")
    A("Notation: per-trade net return `r = side x (P_exit_eff / P_entry_eff - 1) - 2 x fee - side x sum(funding)` as a fraction of entry notional; risk fraction `f = |P_entry - stop| / P_entry`; `R = r / f`; `cost_R = RT_cost / f`.\n")
    A("**Design arithmetic (before any run).** For a stop of `k` ATR with ATR/price = `a`, the round-trip cost in R is `cost_R = RT / (k a)`. With an assumed annual vol `sigma` for the universe, ATR14 ~ 1.25 x sigma_bar. A strategy is only worth running if its *gross* edge per trade can plausibly exceed `2 x RT` (the G8 breakeven demand): the card of each strategy prints `cost_R` at 11 and 22 bps and the minimum gross edge. These are **assumptions**; the run measures the real ATR.\n")
    A("**Required sample.** To detect a per-trade information ratio `IR` (mean/std of net trade return) one-sided at a = 0.05 with power 0.8: `n = ((z_{0.95} + z_{0.80}) / IR)^2`.\n")
    A(nreq_table() + "\n")
    A("Trades are not independent (overlap, cross-asset clustering, regime), so the *effective* sample is smaller. The pack reports `effective_n = n / (1 + 2 sum_{k=1..K} (1 - k/(K+1)) rho_k)` (K = 10, clipped to [1, n]) and Ljung-Box (10 lags) on the trade series.\n")
    A("### 3.1 Gates (GATES_AND_RULES.md v2, machine-checked in `stats.gate_sheet`)\n")
    A(table([
        ["G1", "Calendar-week **cluster stationary bootstrap** (Politis-Romano; whole entry weeks resampled in blocks of mean length round(k^(1/3)) weeks; B = 2000) of `sum(r)/count`. Pass: 5th percentile (lb95) > 0 bps **and** PF > 1.2. Needs >= 10 trades and >= 8 weekly clusters."],
        ["G2", "n >= 100 and >= 30 trades per symbol (multi-symbol books). Weights books: n = invested weeks."],
        ["G3", "(a) purged 70/30 split: train trades must *exit* before the cut, test trades *enter* after it, both PF > 1, n_oos >= 30; (b) 5 purged contiguous folds (trades fully inside a fold), folds with n >= 10 scored, >= 3 scored, >= 70% with PF > 1."],
        ["G4", "Exit-month buckets with >= 5 trades; >= 6 scored buckets, >= 60% positive, worst bucket (equity fraction) >= -15%."],
        ["G5", "HAC (Newey-West, 5 lags) regression of daily strategy returns on BTC: pass if alpha t > 2; for **directional** books (|net exposure| / gross > 0.25) pass if total return beats the vol-matched BTC buy-and-hold."],
        ["G6", "Net result stays > 0 after removing the top max(5, ceil(5%)) trades, the best calendar month, and the best ISO week."],
        ["G7", "Deflated Sharpe: `DSR = PSR(SR_hat; SR0)`, `SR0 = sqrt(V) x ((1-g) Phi^-1(1-1/N) + g Phi^-1(1-1/(N e)))`, g = Euler-Mascheroni, N = n_trials (ledger + registry configs), V = cross-configuration variance of daily Sharpe over the star grid (else 1/T). **Gating: DSR > 0.95.** Reported alongside: PSR(0), MinTRL, CSCV-PBO, White RC and Hansen SPA p-values, and `alt_route_ok` (PBO < 0.5 and SPA p < 0.05 - the repo's alternative route)."],
        ["G8", "`r_rt = mid_return - funding - cost x (rt / rt_base)` at rt = 11, 14, 22 and 2x gate; breakeven `rt* = rt_base x mean(mid - funding) / mean(cost)`. Pass: PF > 1 at 2x gate cost **and** rt* >= 2 x gate (22 bps RT). (Cost components are scaled proportionally; self-test checks the rt=11 reproduction against the engine to < 2 bps.)"],
        ["G9", "P95 of the stationary-bootstrap max drawdown of the daily MTM equity <= 35%; leverage declared; engine emits MAE; no taken trade with `MAE >= 1/w - maintenance_margin` (w = notional/equity at entry)."],
        ["G10", "`PREREG.json` committed before the run and the holdout locked (flags false by default: **every pre-commit run is a research run, not a verdict**)."],
        ["G11", "If win rate >= 75% it must exceed the breakeven win rate `1/(1+payoff)` by >= 5 pp."],
    ], ["Gate", "Definition as implemented"]) + "\n")
    A("### 3.2 Metrics reported in every artifact\n")
    A("- **Trade level:** n, win rate, expectancy (bps), median, PF, payoff, skew, kurtosis, top-5% share, best-5 share, effective N, Ljung-Box p, R-multiples, MAE/MFE (and MAE in R), exit reasons, hold bars.")
    A("- **Equity level (daily, 365 d/yr):** total return, CAGR, annualised vol, Sharpe, Sortino (downside deviation about 0), max drawdown, Calmar, Ulcer index, CVaR 95/99, tail ratio, skew, kurtosis, drawdown bootstrap (P95, median).")
    A("- **Inference:** PSR, DSR, MinTRL (days), n_required, cluster-bootstrap CI, HAC alpha/beta/t, circular-shift **timing null** (400 shifts of the position matrix against asset returns, `p = (1 + #{null >= obs}) / (1 + 400)`), CSCV-PBO (S = 16 blocks, <= 3000 combinations, `PBO = P(logit(rank_oos(best_is)/(N+1)) <= 0)`), White RC and Hansen SPA (stationary bootstrap, B = 1000, SPA recentred at `-sigma sqrt(2 ln ln T / T)`).")
    A("- **Robustness:** star-grid neighbours (every +/-1 step), cost stress, breakeven cost, concentration removals, month buckets, purged folds.\n")
    A("### 3.3 Template mechanism cards\n")
    A("Each template states a counterparty, why it is paid, the implementation caveat, a placebo and an ablation. A strategy is only credible if **its placebo fails and its ablation hurts** (`--grid` plus the timing null cover the former; the ablation is a one-line override).\n")

    # ------------------------------------------------------------------------------------------------ 4. templates
    A("## 4. Template catalogue (28)\n")
    for name in R.MECH:
        m = R.MECH[name]
        uses = [s["id"] for s in R.REG if s["tpl"] == name]
        A(f"### `{name}` - used by {', '.join(uses)}")
        A(f"- **Logic:** {LOGIC[name]}")
        A(f"- **Free parameters (star grid):** {', '.join('`'+t+'`' for t in R.TUNABLE[name])}")
        A(f"- **Counterparty:** {m['cp']}.")
        A(f"- **Why paid:** {m['why']}.")
        A(f"- **Implementation caveat:** {m['impl']}.")
        A(f"- **Placebo:** {m['placebo']}. **Ablation:** {m['abl']}. **Expected skew:** {m['skew']}.\n")
    A("### 4.1 Filter stack\n")
    for k, v in FILTERS.items():
        A(f"- `{k}`: {v}")
    A("")

    # ------------------------------------------------------------------------------------------------ 5. universes
    A("## 5. Universes\n")
    A(table([[k, len(v), ", ".join(x.replace('USDT', '') for x in v), R.SIGMA_ANN[k], R.EFF_BREADTH[k]] for k, v in R.UNIVERSE.items()],
            ["name", "symbols", "members", "assumed annual vol (design only)", "assumed effective breadth"]) + "\n")
    A("Effective breadth is the number of independent bets the universe plausibly gives (crypto cross-correlation is high), used only to size expectations: `n_effective ~ n / breadth_overlap`. FLOW7 = names with funding and taker-flow history.\n")

    # ------------------------------------------------------------------------------------------------ 6. index
    A("## 6. Index of the 100\n")
    rows = []
    for s in R.REG:
        rows.append([s["id"], s["name"], f"`{s['tpl']}`", s["tf"], s["uni"], s["side"], len(R.star_grid(s)), s["prior"]])
    A(table(rows, ["id", "name", "template", "tf", "universe", "side", "configs", "prior"]) + "\n")

    # ------------------------------------------------------------------------------------------------ 7. mapping
    A("## 7. Old rank -> new strategies (coverage asserted)\n")
    A("Old figures are the legacy in-sample artifact numbers (selection-biased, n shown); they are context for what was replaced, **not** evidence for the new strategies.\n")
    rows = []
    for k in sorted(LEG):
        o = LEG[k]
        rows.append([k, o["label"], f"{o['symbol']} {o['tf']}", int(o["n"]) if o["n"] else "", o["pf"], ", ".join(inv[k])])
    A(table(rows, ["old #", "old strategy", "market", "old n", "old PF (IS)", "rewritten as"]) + "\n")

    # ------------------------------------------------------------------------------------------------ 8. cards
    A("## 8. The 100 strategy cards\n")
    A(f"Standard kill rule for every card: *{R.KILL}*  Standard sizing: {kv(R.SZ)} (cards list only deviations). `Design arithmetic` uses assumed vol and is not a result.\n")
    for fam, title in R.FAM.items():
        A(f"### Family {fam} - {title} ({fam_counts[fam]})\n")
        for s in [x for x in R.REG if x["fam"] == fam]:
            A(f"#### {s['id']} - {s['name']}")
            A(f"`{s['tpl']}` | {s['tf']} | {s['uni']} ({len(R.UNIVERSE[s['uni']])} symbols) | side {s['side']} | {s['mode']}-mode | prior **{s['prior']}**")
            A(f"- **Thesis:** {s['thesis']}")
            A(f"- **Parameters:** {kv(s['p'])}")
            if s["f"]:
                A(f"- **Filters:** " + "; ".join(f"`{k}` {kv(v) if isinstance(v, dict) else '`'+fmt_val(v)+'`'}" for k, v in s["f"].items()))
            if s["mode"] == "event":
                A(f"- **Exits / entry guards:** {kv(s['x'])}")
            sd = sz_diff(s["sz"]) if s["mode"] == "event" else s["sz"]
            if sd:
                A(f"- **Sizing:** {kv(sd)}")
            A(f"- **Star grid ({len(R.star_grid(s))} configs):** " + "; ".join(f"`{k}` in {fmt_val(v)}" for k, v in s["grid"].items()))
            da = R.design_arith(s)
            if s["mode"] == "event":
                A(f"- **Design arithmetic:** assumed ATR ~ {da['assumed_atr_bps']} bps, stop ~ {da['assumed_stop_bps']} bps -> cost {da['cost_R_at_11bps']}R at 11 bps RT, {da['cost_R_at_22bps']}R at 22 bps; gross edge needed >= {da['min_gross_edge_bps']:.0f} bps/trade; effective breadth ~ {da['eff_breadth']}.")
            else:
                A(f"- **Design arithmetic:** weights book - cost = gross traded x 5.5 bps per side, so the gross spread earned per year must exceed annual turnover x 5.5 bps (read `turn` from the artifact before believing any gross number); effective breadth ~ {da['eff_breadth']}.")
            if s["rw"]:
                A("- **Replaces old:** " + ", ".join(f"#{k} ({LEG[k]['label']}, {LEG[k]['symbol']} {LEG[k]['tf']})" for k in s["rw"]))
            A(f"- **Change:** {s['chg']}")
            if s["note"]:
                A(f"- **Note:** {s['note']}")
            A("")

    # ------------------------------------------------------------------------------------------------ 9. protocol
    A("## 9. Pre-registration and run protocol\n")
    A("1. `python run.py prereg` writes `PREREG.json` (pack hash, registry hash, gates, dates, cost levels). **Commit it before touching real data.**")
    A(f"2. Phases: DEV < {run.PHASES['dev_end']} (tuning allowed, star grid only); VAL from {run.PHASES['val_start']} is contaminated by earlier looks and counts as DEV-grade evidence only; the clean holdout is **forward data only** (> pack freeze date {run.FREEZE_DATE}), queried once per strategy and counted.")
    A("3. `python run.py all --data-dir <data> --until 2025-10-01 --grid --ledger-trials <N from results/_trial_ledger.json>`: one JSON per strategy with `run_id = sha256(pack bytes + spec + costs + data fingerprint)[:16]`.")
    A("4. Verdict per strategy from its own artifact: all of G1-G9 and G11 on DEV, every star-grid neighbour PF > 1, the timing null p <= 0.10, then G10 on the forward holdout. Anything else is *research*, not *validated*.")
    A("5. Report the number of strategies run (the ledger), not only survivors: DSR deflates by it. Running 100 strategies with ~0 prior survivors implies a multiple-testing burden - expect to see `0/100` unless a real edge is present, and treat 1-3 weak passes at n_trials ~ 860 with suspicion.\n")
    A("### How to run\n")
    A("```bash\npip install numpy pandas scipy\npython selftest.py --quick          # synthetic verification (~30 s)\npython run.py list\npython run.py run A02 --data-dir /path/to/backtest/data --until 2025-10-01 --grid --out results_v3\npython run.py all --synthetic       # plumbing check on synthetic data (run_id prefix SYN-)\npython build_docs.py                # regenerate this document and strategies.json\n```\n")
    A("Data layout read by `core.load_panel` (as found in the repo at HEAD 16ec0e6 - verify against your data directory): `binance_klines_{15m|1h}/{SYM}_{tf}.csv` (columns `open_ts, open, high, low, close, volume`), `binance_klines_5m_taker/{SYM}_5m.csv` (`taker_buy_base_vol`, aggregated to the bar), `binance_funding/{SYM}_funding.json` (`[{\"t\": ms, \"r\": rate}]`). 4h and 1d bars are resampled from 1h.\n")

    # ------------------------------------------------------------------------------------------------ 10. verification
    A("## 10. Verification performed (synthetic data only)\n")
    A("`selftest.py` (43 checks at the time of writing): registry integrity (100 unique ids, <= 3 free parameters, all ranks covered); **truncation invariance for every strategy** (signals on a prefix equal signals on the full series -> no look-ahead); hand-computed known answers for long and short stops, take-profit, same-bar ties, gap-through, funding sign and timing, time exit, refused entries; accounting identity `equity_end - 1 == sum(pnl)`; weights-engine known answers; statistics behaviour (PBO ~ 0.5 on noise, RC/SPA do not reject noise and do reject a planted drift, HAC beta recovery, timing null flags perfect foresight and not random timing); **null calibration** on an arithmetic-martingale synthetic market (no edge by construction): mean net expectancy ~ -cost, G1 false-pass 2.9% over 104 book-runs (nominal 5%), joint gate false-pass 0/104; **planted-edge power**: trend, mean-reversion and cross-sectional drift are detected.\n")
    A("**Known limitation found during calibration.** In a separate 30-seed x 15-book calibration, G1 false-passes were elevated on very low-n, slow books (A03 5/30 at n ~ 90, C14 3/30 at n ~ 30, B10 3/30, A10 3/30; nominal 5% = 1.5/30). G2 (n >= 100) already blocks a verdict on those books; read MinTRL before trusting any G1 pass with n < 150, and treat A03/C14/D16 as informational.\n")

    # ------------------------------------------------------------------------------------------------ 11. limitations
    A("## 11. Limitations (what this pack does not do)\n")
    A("- **No real-data results.** Everything numeric about performance must come from a run artifact.")
    A("- Parameters are a-priori structural values (round numbers, standard lookbacks), not optimised; they can still be wrong. The star grid tests *fragility*, not optimality.")
    A("- Bar-level simulation: no order-book, queue position or partial fills; intrabar stop/target ordering uses the stop-first convention. Slippage is a flat 0.5 bps/side (+2 bps on stops) - thin names (SUI, HYPE, JUP in LIQ12/FLOW7) may need the resolved per-symbol cost from the repo's cost file (G8 at 22 bps is the safety net).")
    A("- Funding rates are applied at settlement instants from the data; no borrow/ADL/liquidation-cascade model beyond the MAE-vs-liquidation test.")
    A("- `n_trials` for DSR defaults to a lower bound; set `--ledger-trials` from the append-only ledger. D08 (sweep + FVG) originally ran with the audit-A1 early HTF exposure: its three source rows need a clean re-run, and this rewrite already reads the last closed daily bar.")
    A("- Weights-mode books are few observations (invested weeks): a 2-year sample gives ~100 weeks, so G2 binds. Pairs and vol-managed beta are structural/risk-premia books and may fail G5 by construction (they are beta-aware, not alpha-proven).")
    A("- The forward holdout means the first *clean* verdict needs calendar time; a rushed verdict on contaminated VAL data is not a verdict.\n")

    md = "\n".join(L)
    with open(os.path.join(out_dir, "STRATEGY_PACK_V3.md"), "w", encoding="utf-8") as f:
        f.write(md)

    # ------------------------------------------------------------------------------------------------ strategies.json
    strategies = []
    for s in R.REG:
        d = dict(s)
        d["star_grid"] = [lab for lab, _ in R.star_grid(s)]
        d["design"] = R.design_arith(s)
        d["universe_symbols"] = R.UNIVERSE[s["uni"]]
        d["replaces"] = [dict(rank=k, label=LEG[k]["label"], symbol=LEG[k]["symbol"], tf=LEG[k]["tf"], run_id=LEG[k]["run_id"]) for k in s["rw"]]
        strategies.append(d)
    doc = dict(pack="QUANTPACK v3", registry_hash=spec_hash, freeze_date=run.FREEZE_DATE, n_strategies=100, n_configs=total_cfg,
               default_n_trials=n_trials_default, phases=run.PHASES, kill_rule=R.KILL, default_sizing=R.SZ, universes=R.UNIVERSE,
               templates={k: dict(logic=LOGIC[k], free_params=R.TUNABLE[k], **R.MECH[k]) for k in R.MECH}, strategies=strategies,
               note="No performance numbers. design.* fields are design arithmetic from assumed volatilities.")
    with open(os.path.join(out_dir, "strategies.json"), "w", encoding="utf-8") as f:
        json.dump(run.jsonable(doc), f, indent=1, ensure_ascii=False)
    return md


README = """# QUANTPACK v3

100 rewritten crypto-perp strategies for `mancas21/backtest` + the code to run, test and pre-register them.

* `STRATEGY_PACK_V3.md` - the spec: status, design changes, execution contract, math/statistics, 28 template cards, 100 strategy cards, old->new mapping (all 100 old ranks covered), protocol, limitations.
* `strategies.json` - machine-readable registry (parameters, grids, filters, exits, sizing, design arithmetic, replaces).
* `registry.py templates.py engine.py stats.py core.py run.py` - the implementation. `synth.py selftest.py` - synthetic verification.
* `PREREG.json` - pre-registration template: commit before any real-data run.
* `data/legacy_top100.json` - the 100 legacy rows (label/market/run_id) used for the mapping.

Nothing here has been run on real data. All self-test output is synthetic (`SYN-` run ids) and is not a performance claim.

```bash
pip install numpy pandas scipy
python selftest.py --quick
python run.py list
python run.py run A02 --data-dir /path/to/backtest/data --until 2025-10-01 --grid
python build_docs.py
```
"""

if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", default=HERE)
    a = ap.parse_args()
    md = build(a.out)
    with open(os.path.join(a.out, "README.md"), "w", encoding="utf-8") as f:
        f.write(README)
    print(f"wrote STRATEGY_PACK_V3.md ({len(md.splitlines())} lines), strategies.json, README.md -> {a.out}")
