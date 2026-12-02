"""registry.py - the 100 rewritten strategies (QUANTPACK v3). Source of truth for strategies.json and the markdown spec.

Strategy = template x filter stack x exit x sizing x universe. Every number is an explicit a-priori value (round / structural),
each strategy declares <= 3 free parameters (the 'star grid': one-at-a-time +/- steps), no performance claim is attached anywhere.
"""
from __future__ import annotations
import copy, math

MAJ5 = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "BNBUSDT"]
MAJ8 = MAJ5 + ["ADAUSDT", "DOGEUSDT", "AVAXUSDT"]
LIQ12 = MAJ8 + ["LINKUSDT", "NEARUSDT", "SUIUSDT", "HYPEUSDT"]
FLOW7 = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "SUIUSDT", "HYPEUSDT", "JUPUSDT"]   # funding + 5m taker available
CORE3 = ["BTCUSDT", "ETHUSDT", "SOLUSDT"]
UNIVERSE = {"BTC": ["BTCUSDT"], "CORE3": CORE3, "MAJ5": MAJ5, "MAJ8": MAJ8, "LIQ12": LIQ12, "FLOW7": FLOW7}
# design-arithmetic assumptions ONLY (annualised vol by universe class); the pipeline must measure the real ATR.
SIGMA_ANN = {"BTC": 0.50, "CORE3": 0.60, "MAJ5": 0.60, "MAJ8": 0.70, "LIQ12": 0.80, "FLOW7": 0.80}
EFF_BREADTH = {"BTC": 1.0, "CORE3": 1.5, "MAJ5": 2.0, "MAJ8": 2.5, "LIQ12": 3.0, "FLOW7": 2.5}
TF_MIN = {"15m": 15, "1h": 60, "4h": 240, "1d": 1440}

FAM = {"A": "Trend / breakout", "B": "Cross-sectional & time-series momentum", "C": "Volatility regime", "D": "Market structure (SMC, formalised)",
       "E": "Sweeps / failed breaks / zone rejection", "F": "Mean reversion (regime-gated) & pairs", "G": "Flow & derivatives", "H": "Calendar"}

# ------------------------------------------------------------------------------------------------ mechanism cards (per template)
MECH = {
 "donchian_trend": dict(cp="traders who must de-risk or fade moves (stop-outs, funding-paying crowd, liquidation engines feed the move)", why="paid for supplying liquidity to forced sellers/buyers; payoff is right-skewed, win rate low", impl="edge concentrated when path efficiency (ER) is high; absent in ER<0.15 regime", placebo="entry signal shifted by +/-N bars; random-side entries with identical stop/trail", abl="remove ER filter or trail: expectancy must fall", skew="positive"),
 "breakout_retest": dict(cp="breakout chasers who bought the first print and sell the retest", why="retest entry has a tighter stop than the raw breakout, so the same drift costs fewer R", impl="gain over plain breakout comes from lower cost_R, not from higher gross edge", placebo="retest entry at a random bar inside the W window", abl="drop the retest requirement -> falls back to donchian_trend", skew="positive"),
 "ema_pullback": dict(cp="counter-trend dip-buyers/sellers inside an established trend", why="pullbacks in persistent trends are cheap entries; stop sits at structure", impl="works only with slope persistence (slope filter on); fails when ER of slow EMA < 0.2", placebo="reclaim trigger at random bars inside the trend state", abl="remove slope/trend state -> sign of edge must vanish", skew="positive"),
 "keltner_burst": dict(cp="range traders fading the first volatility burst", why="volatility expansion with high path efficiency tends to continue (vol clustering x autocorrelated flow)", impl="stronger when ATR(14)/ATR(100) is high and ER high; zero otherwise", placebo="burst signal with ER/ATR conditions shuffled across bars", abl="remove ER: false-burst losses return", skew="positive"),
 "trend_tstat": dict(cp="slow capital reallocating on lagging information", why="time-series momentum: a t-stat on the log-price slope is a noise-robust trend measure with hysteresis (2.5 in / 0.5 out) that limits turnover", impl="signal strength monotone in |t|; short side weaker in bull regimes", placebo="t-stat computed on permuted (block-shuffled) returns", abl="drop hysteresis -> turnover up, net down", skew="positive"),
 "ha_trend": dict(cp="traders selling every pullback in a strong trend", why="flat-bottom Heikin-Ashi streaks identify one-sided order flow with low noise", impl="requires ER>=0.3 gate; expect negative edge without it", placebo="streak counted on shuffled candle colours", abl="remove ER gate", skew="positive"),
 "squeeze_release": dict(cp="vol sellers/market makers short gamma-equivalent exposure into compression", why="realised-vol compression precedes expansion (vol mean reversion + clustering); direction from momentum at release", impl="effect confined to min_len>=6 squeezes; no effect on short squeezes", placebo="release flag shifted in time", abl="remove momentum direction (random side) -> expectancy ~ -cost", skew="positive"),
 "compression_break": dict(cp="range traders and mean-reversion bots inside the box", why="tight box within the upper/lower third of a prior range = absorption before continuation", impl="location filter (third) must matter; breaks from box centre ~ 0", placebo="same break with location filter inverted", abl="remove location condition", skew="positive"),
 "vol_expansion_break": dict(cp="liquidity providers priced for the previous low-vol regime", why="vol regime shift + channel break marks informed flow arriving into thin books", impl="needs percentile cross from <p_lo to >p_hi; effect gone when cross is not required", placebo="vol-regime flag circularly shifted", abl="remove the vol condition -> plain donchian", skew="positive"),
 "displacement_hold": dict(cp="fade-the-impulse traders who sell the displacement bar", why="a dominant-body bar whose midpoint holds for 1-3 bars signals unfilled demand; entry on break of the micro-consolidation", impl="midpoint-hold must be informative: failures (close below mid) should show negative follow-through", placebo="entry after a non-holding displacement", abl="remove midpoint-hold", skew="positive"),
 "choch_retest": dict(cp="late participants positioned with the old structure (stops cluster behind the swing)", why="a close through the last opposing swing + retest of the broken level gives a structural stop and a shorter risk than momentum entries", impl="effect should rise when the broken swing has volume (brk_vz) and fall when ER is high", placebo="random retest bar inside W after a random swing break", abl="remove retest (enter on break) -> cost_R rises, edge must fall", skew="symmetric"),
 "bos_continuation": dict(cp="traders fading new swing extremes in an established structure", why="break of structure in trend direction (or fib pullback inside the last leg) continues with stop at the last swing", impl="HTF-aligned entries beat counter-HTF entries", placebo="BOS defined on shuffled pivots", abl="drop HTF alignment", skew="positive"),
 "fvg_retrace": dict(cp="momentum traders who left an imbalance and passive liquidity that re-fills it", why="3-bar gap = one-sided aggression; retrace to the gap midpoint with a close back through it filters failed fills", impl="gap size in ATR monotone with outcome; sweep requirement improves expectancy only if the swept level is real (prior-day H/L, lag-1)", placebo="FVG zones with random location", abl="remove sweep condition / HTF bias", skew="symmetric"),
 "order_block_retest": dict(cp="traders who sold/bought the last opposite candle before the displacement", why="last opposite candle before a structure-breaking displacement marks the zone where the impulse started", impl="requires the displacement to break the lb-bar extreme; fails without it", placebo="OB defined as a random candle in the prior ob_lb bars", abl="remove displacement/BOS requirement", skew="symmetric"),
 "range_sweep_reversal": dict(cp="breakout traders and stop orders resting beyond equal highs/lows", why="sweeps of resting liquidity that close back inside leave the sweepers trapped; target = range midpoint", impl="touch count >=2 and volume z>=1 matter; single-touch levels show no effect", placebo="sweep defined on levels with <2 touches", abl="remove close-location/volume condition", skew="negative"),
 "zscore_fade": dict(cp="momentum chasers buying a stretched move", why="only in low-efficiency regimes (ER<=er_max) deviations from VWAP/EMA mean-revert; elsewhere they are trends", impl="edge present only when ER<=er_max; sign flips above it", placebo="same entries with ER gate inverted", abl="remove ER gate (known to kill: repo 0/N MR)", skew="negative"),
 "rsi_snap": dict(cp="panic sellers/buyers into short-term extremes inside a long-term trend", why="Connors-style short-RSI snap-back in the direction of the 100/200-bar trend; negative skew, high win rate", impl="trend-gate on vs off must separate positive from negative", placebo="RSI extreme with opposite trend sign", abl="remove trend gate", skew="negative"),
 "exhaustion_fade": dict(cp="late trend followers entering after k same-sign bars", why="deceleration (shrinking body and volume) after a k-bar streak signals exhaustion; target the 20-bar mean", impl="effect needs deceleration; streaks without it continue", placebo="fade streaks without deceleration", abl="remove deceleration", skew="negative"),
 "calendar_window": dict(cp="thin-liquidity weekend/session flows", why="scheduled liquidity/volatility regimes (weekend, session opens, month end) shift the sign/size of flow", impl="effect should localise in the declared window and vanish at shifted hours", placebo="same rule at hour+/-6 and other weekdays", abl="remove the window", skew="symmetric"),
 "funding_fade": dict(cp="crowded perp positioning paying funding", why="extreme funding z + extended price + rollover below fast EMA = crowd unwinding; funding received on the fade side", impl="effect larger when funding z extreme, smaller on BTC/ETH", placebo="funding series circularly shifted", abl="remove funding condition -> plain extension fade (dead)", skew="negative"),
 "flow_drift": dict(cp="passive liquidity absorbing persistent aggressors", why="persistent taker imbalance (z of EMA) above a band with price above VWAP signals informed aggression; anti-whipsaw guard", impl="HTF-aligned only; imbalance computed on shuffled bars gives ~0", placebo="imbalance series circularly shifted", abl="remove VWAP/guard", skew="symmetric"),
 "flow_divergence": dict(cp="breakout buyers into non-confirmed highs (price up, CVD not confirming)", why="price N-bar extreme not confirmed by taker-delta = weak participation", impl="divergence magnitude (div_min) monotone with reversal size", placebo="CVD shifted in time", abl="set div_min=0", skew="negative"),
 "absorption_reversal": dict(cp="aggressors hitting resting passive size", why="high volume + narrow range + one-sided taker imbalance with close against the imbalance = absorption", impl="requires vz>=2 and narrow range; imbalance alone is noise", placebo="same without narrow-range condition", abl="remove vz/range condition", skew="negative"),
 "lead_lag": dict(cp="slower alt market makers re-quoting after BTC moves", why="BTC impulse transmits to beta-adjusted laggards with delay of a few bars", impl="effect decays with m and with asset liquidity (larger for smaller alts)", placebo="lead series circularly shifted", abl="set gap_min=0", skew="symmetric"),
 "xs_factor": dict(cp="the other side of the cross-sectional rank (investors anchored on absolute not relative performance)", why="relative rank factors are low-beta by construction; the only validated survivor in the repo (MP-18) is of this class", impl="long-leg minus short-leg spread monotone across rank buckets; effect not concentrated in one asset", placebo="ranks shuffled across assets each rebalance", abl="remove beta-neutralisation / vol weighting", skew="symmetric"),
 "tsmom_vt": dict(cp="slow reallocators and vol-insensitive leverage", why="time-series momentum with volatility targeting stabilises risk and cuts crash exposure", impl="sign of |z| entry matters; outcomes monotone in z bucket", placebo="signal sign randomised per asset", abl="remove vol targeting / hysteresis", skew="positive"),
 "pairs_spread": dict(cp="relative-value flows that over-extend one leg", why="residual of a rolling level regression with finite half-life mean-reverts; half-life gate removes non-stationary pairs", impl="edge confined to pairs passing the HL gate; cointegration was 0/15 in the repo, so this must be proven pair by pair", placebo="pair partners shuffled", abl="remove HL gate", skew="negative"),
 "managed_beta": dict(cp="investors who hold constant exposure through vol spikes", why="inverse-vol scaling plus 200-bar trend gate lowers drawdown for the same average beta (vol-managed portfolio)", impl="benefit appears in drawdown/CVaR, not in mean; G5 is vs vol-matched buy and hold", placebo="vol estimate shifted forward (look-ahead control, must NOT be used live)", abl="remove trend gate", skew="positive"),
}

TUNABLE = {
 "donchian_trend": ["N", "N_exit", "stop_atr"], "breakout_retest": ["N", "W", "tol_atr"], "ema_pullback": ["fast", "slow", "dip_atr"],
 "keltner_burst": ["n", "k", "er_min"], "trend_tstat": ["L", "thr_in", "thr_out"], "ha_trend": ["m", "stop_atr"],
 "squeeze_release": ["n", "min_len", "stop_atr"], "compression_break": ["m", "box_atr", "R"], "vol_expansion_break": ["N", "stop_atr"],
 "displacement_hold": ["disp_atr", "hold_max", "body_frac"], "choch_retest": ["k", "W", "tol_atr"], "bos_continuation": ["k", "dist_atr", "stop_cap_atr"],
 "fvg_retrace": ["gap_atr", "W", "mid_body_atr"], "order_block_retest": ["disp_atr", "W", "ob_lb"], "range_sweep_reversal": ["N", "touches", "vz_min"],
 "zscore_fade": ["z_in", "z_win", "er_max"], "rsi_snap": ["lo", "trend_n", "rsi_n"], "exhaustion_fade": ["k", "mean_n"],
 "calendar_window": ["thr_z", "ref_h"], "funding_fade": ["z_in", "ext_atr", "n_ext"], "flow_drift": ["n", "band", "guard"],
 "flow_divergence": ["N", "cvd_win", "div_min"], "absorption_reversal": ["vz_min", "rng_max", "imb_min"], "lead_lag": ["m", "thr_z", "gap_min"],
 "xs_factor": ["L", "k", "reb"], "tsmom_vt": ["L", "thr_in", "asset_vt"], "pairs_spread": ["z_in", "beta_win", "hl_max"],
 "managed_beta": ["target_vol", "trend_n", "vol_win"],
}

SZ = dict(risk_pct=0.005, lev_cap=3.0, max_gross=3.0, max_heat=0.03, maint_margin=0.005)
KILL = "Drop the hypothesis if, on DEV, G1 lower bound <= 0 bps, or any +/-1-step neighbour has PF < 1, or G8 fails at 2x cost, or the circular-shift timing null gives p > 0.10."


def _nb(v):
    if isinstance(v, bool) or not isinstance(v, (int, float)):
        return None
    if isinstance(v, int):
        lo, hi = max(1, int(round(v * 0.75))), int(round(v * 1.33))
        if lo == v:
            lo = max(1, v - 1)
        if hi == v:
            hi = v + 1
        return [lo, v, hi]
    return [float("%.4g" % (v * 0.75)), v, float("%.4g" % (v * 1.33))]


REG = []


def _add(d):
    REG.append(d)


def E(id, name, tpl, tf, uni, p, f=None, x=None, side="both", sz=None, grid=None, thesis="", rw=(), chg="", prior="low", note=""):
    x0 = dict(cooldown=1, max_cost_R=0.25)
    x0.update(x or {})
    s = dict(SZ)
    s.update(sz or {})
    keys = TUNABLE[tpl]
    g = grid if grid is not None else {k: _nb(p[k]) for k in keys if k in p and _nb(p[k])}
    g = {k: v for k, v in list(g.items())[:3]}
    _add(dict(id=id, fam=id[0], name=name, mode="event", tpl=tpl, tf=tf, uni=uni, side=side, p=p, f=f or {}, x=x0, sz=s, grid=g,
              thesis=thesis, rw=list(rw), chg=chg, prior=prior, note=note))


def W(id, name, tpl, tf, uni, p, band=0.05, gross_cap=2.0, grid=None, thesis="", rw=(), chg="", prior="low", note=""):
    keys = TUNABLE[tpl]
    g = grid if grid is not None else {k: _nb(p[k]) for k in keys if k in p and _nb(p[k])}
    g = {k: v for k, v in list(g.items())[:3]}
    _add(dict(id=id, fam=id[0], name=name, mode="weights", tpl=tpl, tf=tf, uni=uni, side="both", p=p, f={}, x={}, sz=dict(band=band, gross_cap=gross_cap, lev_cap=gross_cap),
              grid=g, thesis=thesis, rw=list(rw), chg=chg, prior=prior, note=note))


# ================================================================================================ A. trend / breakout (18)
E("A01", "Donchian-120 slow trend, 4h pooled", "donchian_trend", "4h", "MAJ8", dict(N=120, N_exit=40, stop_atr=3.0, er_min=0.25, er_n=30),
  x=dict(trail_atr=3.5, cooldown=6), thesis="20-day closing-high breaks on 4h, kept only when path efficiency is high; slow channel + chandelier trail puts cost under 0.1R and keeps positive skew.",
  rw=[3, 27], chg="168/72 single-asset 1h and 55/20 -> 120/40 on 4h pooled over MAJ8; adds ER gate, chandelier trail, cost gate; stop 2.5/3.0 -> 3.0 ATR.", prior="med")
E("A02", "Donchian-168/72 1h pooled (168-bar breakout rewrite)", "donchian_trend", "1h", "LIQ12", dict(N=168, N_exit=72, stop_atr=3.0, er_min=0.2, er_n=48),
  f=dict(atr_pct=dict(n=14, win=720, lo=0.25, hi=0.9)), thesis="The repo's nearest candidate (168-bar BTC 1h breakout) re-posed on 12 names so n>=100 and >=30/symbol are reachable, with ER and ATR-percentile gates instead of a single-market fit.",
  rw=[3], chg="BTC-only (selection-contaminated) -> pooled LIQ12; stop 2.5 -> 3.0 ATR; ER>=0.2 and ATR percentile in [0.25,0.9]; neighbours must all pass.", prior="med")
E("A03", "Turtle 55/20 daily", "donchian_trend", "1d", "MAJ8", dict(N=55, N_exit=20, stop_atr=2.0), x=dict(cooldown=2), sz=dict(risk_pct=0.0075),
  thesis="Daily 55/20 channel is the lowest-turnover trend rule available; cost is negligible relative to the move, the binding constraint is sample size and breadth (~2.5).",
  rw=[27], chg="1h 55/20 (cost-dominated) -> daily bars; ATR stop 3 -> 2 daily ATR; risk 0.75% per trade.", prior="med", note="n will be small: MinTRL must be read before any verdict.")
E("A04", "Donchian-48 + volume thrust, HTF-slope aligned", "donchian_trend", "1h", "LIQ12", dict(N=48, N_exit=16, stop_atr=2.0, vol_mult=1.5),
  f=dict(htf=dict(tf="4h", ema=50, slope=True)), x=dict(trail_atr=3.0), thesis="Breakouts accompanied by >1.5x average volume and a rising 4h EMA50 carry participation that plain breaks lack.",
  rw=[23, 45, 57, 68, 97, 98], chg="2.0x volume on 20-bar mean -> 1.5x prior-20 mean (excludes current bar); adds 4h slope filter and trail; 5m/15m rows retired (7-14 bps RT vs ATR).")
E("A05", "Donchian-48 with 1d trend and BTC regime", "donchian_trend", "1h", "LIQ12", dict(N=48, N_exit=16, stop_atr=2.0),
  f=dict(htf=dict(tf="1d", ema=50, slope=True), regime=dict(assets=["BTCUSDT"], tf="1d", ema=100, mode="with")), x=dict(trail_atr=3.0),
  thesis="Trade breakouts only when the asset's own daily trend and BTC's daily regime agree; removes counter-regime breakouts that dominate false-break losses.",
  rw=[18, 29, 69, 73, 74, 79], chg="HTF read from the last FULLY CLOSED daily bar (lag 1) - no early exposure (audit A1 class); adds BTC regime; 5m/15m rows retired.")
E("A06", "Cross-asset confirmed Donchian-36 (BTC and ETH bullish)", "donchian_trend", "1h", "LIQ12", dict(N=36, N_exit=12, stop_atr=2.0), side="long",
  f=dict(regime=dict(assets=["BTCUSDT", "ETHUSDT"], tf="4h", ema=50, mode="bull_only")), x=dict(trail_atr=3.0),
  thesis="Long-only breakouts of any liquid name when both anchors (BTC, ETH) trade above their 4h EMA50: beta-regime gating instead of per-market curve fitting.",
  rw=[44, 51, 54], chg="qs097 per-market (ETH/SUI/HYPE) -> one pooled book; 20 -> 36 bars; 1h EMA50 -> 4h EMA50 (less noise); chandelier trail added.")
E("A07", "Box breakout-48, structural stop, fixed 2R", "donchian_trend", "1h", "LIQ12", dict(N=48, N_exit=16, stop_mode="box", stop_cap_atr=4.0),
  x=dict(target_r=2.0, max_hold=72), grid=dict(N=[36, 48, 64], stop_cap_atr=[3.0, 4.0, 5.3]),
  thesis="Stop at the opposite side of the 48-bar box (structure, capped at 4 ATR) with a fixed 2R target and 72-bar time stop: a bounded-payoff variant of the same breakout for payoff-shape diversification.",
  rw=[1], chg="49-bar pivot box (per-SPX rule) -> 48-bar Donchian box pooled; stop capped; 2R target + time stop.")
E("A08", "Breakout then retest continuation", "breakout_retest", "1h", "LIQ12", dict(N=48, W=10, tol_atr=0.25, stop_buf=0.25),
  f=dict(htf=dict(tf="4h", ema=50)), x=dict(target_r=2.5, max_hold=48), thesis="Enter the retest of a broken 48-bar level (not the break): shorter stop, same drift, lower cost in R.",
  rw=[26], chg="20-bar -> 48-bar level; retest tolerance 0.25 ATR, window 10 bars; 4h HTF filter; 2.5R target.")
E("A09", "Keltner burst with efficiency gate", "keltner_burst", "1h", "LIQ12", dict(n=20, k=2.0, er_min=0.35, ar_min=1.05, stop_atr=2.0),
  x=dict(trail_atr=3.0), thesis="Close above EMA20+2ATR is traded only when path efficiency >= 0.35 and ATR(14)/ATR(100) >= 1.05, i.e. a real burst, not a wick.",
  rw=[10], chg="RSI>60 confirmation replaced by ER and ATR-expansion; exit below EMA20 kept; chandelier added.")
E("A10", "t-stat trend 4h (hysteresis)", "trend_tstat", "4h", "MAJ8", dict(L=60, thr_in=2.5, thr_out=0.5, stop_atr=3.0), x=dict(cooldown=3),
  thesis="Log-price slope t-statistic over 10 days with 2.5-in/0.5-out hysteresis: noise-robust time-series momentum at low turnover.",
  rw=[40, 28], chg="zero-cross of a 50-bar regression slope and EMA20/50 cross -> t-stat with hysteresis, pooled, 4h.")
E("A11", "t-stat trend daily", "trend_tstat", "1d", "LIQ12", dict(L=90, thr_in=2.0, thr_out=0.0, stop_atr=3.0), x=dict(cooldown=2), sz=dict(risk_pct=0.0075),
  thesis="Same estimator at 90 days on 12 names: slowest trend book in the pack; tests whether low turnover plus breadth beats the cost drag.", rw=[28], chg="EMA20/50 cross on 1h -> daily t-stat.", prior="med")
E("A12", "EMA20/100 pullback reclaim, 1h", "ema_pullback", "1h", "MAJ8", dict(fast=20, slow=100, slope_n=10, pb=8, dip_atr=0.5),
  f=dict(htf=dict(tf="4h", ema=50)), x=dict(max_hold=96, trail_atr=3.0), thesis="Buy the reclaim of EMA20 after a dip of >=0.5 ATR that held EMA100 inside a rising 4h trend; structural stop under the pullback low.",
  rw=[28, 21], chg="EMA cross entries (lagging) -> pullback reclaim entries (leading) with structure stop.")
E("A13", "EMA21/89 pullback reclaim, 4h", "ema_pullback", "4h", "LIQ12", dict(fast=21, slow=89, slope_n=8, pb=6, dip_atr=0.5),
  x=dict(max_hold=60, trail_atr=3.0), thesis="Same mechanism on 4h where cost_R is smaller; Fibonacci-length EMAs are structural, not tuned.", rw=[28], chg="1h cross -> 4h pullback.")
E("A14", "Heikin-Ashi flat-bottom x3, 4h", "ha_trend", "4h", "LIQ12", dict(m=3, tol_atr=0.05, stop_atr=2.5), f=dict(er=dict(n=20, lo=0.3)),
  thesis="Three consecutive flat-bottom HA candles on 4h in a high-efficiency window; exits on the first opposite HA candle.", rw=[76], chg="single SUI 4h row -> pooled LIQ12; ER>=0.3 gate; stop 2.5 ATR kept.")
E("A15", "Bear-regime short breakouts, 4h", "donchian_trend", "4h", "LIQ12", dict(N=60, N_exit=20, stop_atr=3.0), side="short",
  f=dict(regime=dict(assets=["BTCUSDT"], tf="1d", ema=100, mode="bear_only")), x=dict(trail_atr=3.0),
  thesis="Short-only continuation of Donchian-60 lows while BTC is below its 100-day EMA: liquidation cascades make downside trends faster than upside trends.", rw=[], chg="NEW (side-asymmetric trend).", prior="med")
E("A16", "Keltner burst 4h, funding-gated", "keltner_burst", "4h", "FLOW7", dict(n=20, k=2.0, er_min=0.3, ar_min=1.0, stop_atr=2.5),
  f=dict(funding=dict(z_max=1.5)), x=dict(trail_atr=3.5), thesis="Burst continuation that refuses to pay carry: longs skipped when funding z>1.5, shorts when z<-1.5.", rw=[10], chg="adds funding gate; 4h; FLOW7 universe (funding available).")
E("A17", "Daily EMA10/50 pullback", "ema_pullback", "1d", "MAJ8", dict(fast=10, slow=50, slope_n=5, pb=5, dip_atr=0.5),
  x=dict(max_hold=30, trail_atr=3.0), sz=dict(risk_pct=0.0075), thesis="Daily pullback inside a trend; lowest cost_R of the pullback family.", rw=[21], chg="RSI-2 pullback (QQQ 1d) -> price-structure pullback on crypto 1d.")
E("A18", "High-threshold t-stat 1h, low turnover", "trend_tstat", "1h", "LIQ12", dict(L=240, thr_in=3.5, thr_out=1.0, stop_atr=3.5), x=dict(cooldown=24),
  thesis="Only |t|>=3.5 on a 10-day window is traded: fewer, higher-conviction entries so that cost_R stays small on the 1h grid.", rw=[40], chg="regression-slope zero-cross (high turnover) -> 3.5 sigma entry with 24-bar cooldown.")

# ================================================================================================ B. momentum / cross-sectional (11)
W("B01", "XS momentum, MP-18 lineage (beta-neutral, inverse-vol)", "xs_factor", "1h", "LIQ12", dict(factor="mom", L=168, skip=0, gate="pos", gate_L=336, k=3, reb=168, side="ls", weights="inv_vol", vol_n=168, beta_neutral=True, beta_win=720, gross=1.0),
  band=0.05, thesis="Rank 12 perps by 7-day ROC, only names with positive 14-day ROC (MP-18 absolute gate), long top-3 / short bottom-3, inverse-vol, beta-neutral to BTC, weekly.",
  rw=[], chg="MP-18 (equal weight, top/bottom-2) generalised to k=3, inverse-vol, explicit beta-neutralisation, 5% band.", prior="high")
W("B02", "XS risk-adjusted momentum, 4h", "xs_factor", "4h", "LIQ12", dict(factor="mom_ra", L=180, skip=6, gate="sym", gate_L=180, k=3, reb=42, side="ls", weights="inv_vol", vol_n=180, beta_neutral=True, beta_win=540, gross=1.0),
  band=0.05, thesis="Rank by return/vol (30-day, skip last day) so high-vol names do not dominate; long needs ROC>0, short needs ROC<0.", rw=[], chg="NEW (vol-scaled rank).", prior="high")
W("B03", "XS 30-day momentum skip-1d, daily", "xs_factor", "1d", "LIQ12", dict(factor="mom", L=30, skip=1, k=3, reb=7, side="ls", weights="inv_vol", vol_n=30, beta_neutral=True, beta_win=90, gross=1.0),
  band=0.05, thesis="Classic 12-1 style momentum shrunk to crypto horizons (30d, skip 1d), weekly rebalance.", rw=[], chg="NEW.", prior="high")
W("B04", "XS residual momentum (BTC-beta removed)", "xs_factor", "1d", "LIQ12", dict(factor="resid_mom", L=30, skip=1, k=3, reb=7, side="ls", weights="inv_vol", vol_n=30, beta_win=90, bench="BTCUSDT", gross=1.0),
  band=0.05, thesis="Rank on cumulative BTC-residual return, which strips the common factor and leaves idiosyncratic persistence.", rw=[], chg="NEW.", prior="high")
W("B05", "XS proximity to 90-day high", "xs_factor", "1d", "LIQ12", dict(factor="high_prox", L=90, k=3, reb=7, side="ls", weights="inv_vol", vol_n=30, beta_neutral=True, beta_win=90, gross=1.0),
  band=0.05, thesis="George-Hwang anchoring: names nearest their 90-day high continue, names far below keep lagging.", rw=[], chg="NEW.", prior="med")
W("B06", "BAB-style low-beta minus high-beta (beta-neutral)", "xs_factor", "1d", "LIQ12", dict(factor="lowbeta", L=90, k=3, reb=14, side="ls", weights="inv_vol", vol_n=60, beta_neutral=True, beta_win=90, bench="BTCUSDT", gross=1.0),
  band=0.05, thesis="Leverage-constrained investors overpay for high-beta alts; long low-beta / short high-beta, scaled to zero net beta.", rw=[], chg="NEW.", prior="med")
W("B07", "XS lottery (MAX) effect", "xs_factor", "1d", "LIQ12", dict(factor="max_eff", L=30, k=3, reb=7, side="ls", weights="inv_vol", vol_n=30, beta_neutral=True, beta_win=90, gross=1.0),
  band=0.05, thesis="Short names with the largest single-day pop in 30 days (lottery demand), long the least; beta-neutral.", rw=[], chg="NEW.", prior="med")
W("B08", "XS funding carry gated by momentum", "xs_factor", "4h", "FLOW7", dict(factor="carry", L=90, gate="sym", gate_L=180, k=2, reb=42, side="ls", weights="inv_vol", vol_n=180, beta_neutral=True, beta_win=540, gross=1.0),
  band=0.05, thesis="Long lowest funding / short highest funding among 7 names, only where 30-day ROC agrees in sign; funding is collected on the short leg.", rw=[], chg="NEW (the repo's directional carry died at -76.9%; this is relative and momentum-gated).", prior="med")
W("B09", "Volume-conditioned short-term reversal", "xs_factor", "1h", "LIQ12", dict(factor="reversal", L=24, vz_cap=0.5, k=3, reb=24, side="ls", weights="inv_vol", vol_n=168, beta_neutral=True, beta_win=720, gross=1.0),
  band=0.05, thesis="24h losers beat winners only when the move came on ordinary volume (z<=0.5): liquidity-driven, not information-driven.", rw=[], chg="NEW.", prior="low")
W("B10", "TSMOM daily, vol-targeted (40% per asset)", "tsmom_vt", "1d", "MAJ8", dict(L=90, thr_in=0.5, thr_out=0.0, asset_vt=0.40, w_max=1.0, reb=1, vol_n=60, long_only=False),
  band=0.02, gross_cap=1.5, thesis="Moskowitz-style time-series momentum per asset, 90-day z with hysteresis, each asset scaled to 40% vol and averaged; 2%-of-equity per-asset weight band against churn.",
  rw=[59], chg="168h/1h TSMOM -> daily; sizing from vol (not full-equity compounding).", prior="med")
W("B11", "TSMOM 168h vol-targeted, BTC/ETH/SOL", "tsmom_vt", "1h", "CORE3", dict(L=168, thr_in=0.5, thr_out=0.0, asset_vt=0.40, w_max=1.0, reb=24, vol_n=336, long_only=False),
  band=0.04, gross_cap=1.5, thesis="Weekly-lookback TSMOM on the three deepest books with daily rebalance and a 4%-of-equity per-asset band; turnover is the binding cost.",
  rw=[6, 12, 46, 62, 63], chg="S10 per-market bundles (one run_id per market) -> one pooled vol-targeted book with explicit z-entry/exit and a weight band.", prior="med")

# ================================================================================================ C. volatility regime (14)
E("C01", "ATR-expansion Donchian-96, rank-gated", "vol_expansion_break", "1h", "LIQ12", dict(N=96, mode="atr_expand", atr_n=14, k=12, exp_min=0.10, min_rank=0.5, pct_win=720, stop_atr=2.0),
  x=dict(trail_atr=2.5), grid=dict(N=[72, 96, 128], min_rank=[0.4, 0.5, 0.6], stop_atr=[1.5, 2.0, 2.7]),
  thesis="96-bar break while ATR is rising >=10% over 12 bars and sits above its 50th percentile of 30 days.", rw=[13, 49, 82], chg="3 rows (ETH/XRP/BTC) -> one pooled book; ATR rank window 500 -> 720; trail 2.5 kept.")
E("C02", "RV-regime cross + Donchian-30, 1h", "vol_expansion_break", "1h", "LIQ12", dict(N=30, mode="rv_cross", rv_n=24, pct_win=720, p_lo=0.3, p_hi=0.8, k=24, stop_atr=2.0),
  f=dict(htf=dict(tf="4h", ema=50)), x=dict(trail_atr=3.0), grid=dict(N=[24, 30, 40], p_hi=[0.7, 0.8, 0.9], p_lo=[0.2, 0.3, 0.4]),
  thesis="24-bar realised vol crosses from below its 30th to above its 80th percentile within 24 bars while price breaks the 30-bar channel, aligned with the 4h EMA50.",
  rw=[8, 43, 50, 58, 81], chg="per-market rows incl. 5m/15m -> pooled 1h; percentile bands made explicit grid; HTF filter added; trail 3 ATR.")
E("C03", "RV-regime cross + Donchian-20, 4h", "vol_expansion_break", "4h", "LIQ12", dict(N=20, mode="rv_cross", rv_n=12, pct_win=360, p_lo=0.3, p_hi=0.8, k=12, stop_atr=2.5),
  x=dict(trail_atr=3.0), grid=dict(N=[15, 20, 27], p_hi=[0.7, 0.8, 0.9], p_lo=[0.2, 0.3, 0.4]), thesis="Same regime transition on 4h bars where cost_R is ~half that of 1h.", rw=[8, 43], chg="NEW timeframe.")
E("C04", "TTM squeeze release, 1h", "squeeze_release", "1h", "LIQ12", dict(n=20, mode="ttm", k_bb=2.0, k_kc=1.5, min_len=6, grace=2, stop_atr=1.5),
  f=dict(htf=dict(tf="4h", ema=50)), x=dict(target_r=3.0, max_hold=48), thesis="Bollinger inside Keltner for >=6 bars, then release with momentum sign; stop 1.5 ATR, 3R target, 48-bar time stop.",
  rw=[93, 53, 72, 87], chg="min squeeze length 6 (was implicit 1); 4h HTF agreement; fixed target+time stop; pooled (the single XRP row had 3,396 trades at PF 1.048).")
E("C05", "BB-width decile squeeze, 4h", "squeeze_release", "4h", "LIQ12", dict(n=20, mode="pct", q=0.10, pct_win=200, min_len=3, grace=2, stop_atr=2.0),
  x=dict(trail_atr=3.0), thesis="Width in the bottom decile of the last 200 bars for >=3 bars, then release with momentum; trailing exit.", rw=[15, 47], chg="1h -> 4h; min length 3; trail.")
E("C06", "Squeeze rank-breakout with EMA exit, 1h", "squeeze_release", "1h", "LIQ12", dict(n=20, mode="pct", q=0.10, pct_win=300, min_len=4, grace=3, stop_atr=1.5, ema_exit=True),
  x=dict(max_hold=36), thesis="Rank-based squeeze (decile of 300 bars) with exit on EMA20 loss: tests whether signal-exit beats fixed targets on the same trigger family.", rw=[78], chg="exit on ROC/rank decay -> EMA20 loss; 36-bar time stop.")
E("C07", "Compression box inside prior range, 1h", "compression_break", "1h", "LIQ12", dict(m=8, R=60, box_atr=2.5, third=0.333, close_frac=0.6, stop_buf=0.25),
  x=dict(target_r=2.5, max_hold=36), thesis="8-bar box narrower than 2.5 ATR sitting in the upper/lower third of the prior 60-bar range; trade the break in that direction.", rw=[7, 83, 100], chg="3 per-market rows (+15m) -> one pooled 1h book; box width defined in ATR; close-location requirement.")
E("C08", "ATR compression -> expansion bar, 1h", "compression_break", "1h", "LIQ12", dict(m=6, R=60, box_atr=3.0, third=0.0, ratio_max=0.7, close_frac=0.67, stop_buf=0.25),
  x=dict(trail_atr=2.5), grid=dict(m=[5, 6, 8], box_atr=[2.25, 3.0, 4.0], ratio_max=[0.5, 0.7, 0.9]),
  thesis="Fast ATR <= 0.7x slow ATR, then a break of the 6-bar box with the close in the top third of the bar.", rw=[22, 25], chg="relative compression defined on lagged ATR; location condition on the break bar.")
E("C09", "Compression box, 4h", "compression_break", "4h", "LIQ12", dict(m=6, R=40, box_atr=2.0, third=0.333, close_frac=0.6, stop_buf=0.25),
  x=dict(target_r=3.0, max_hold=24), thesis="Same structure on 4h with a tighter box.", rw=[7], chg="NEW timeframe.")
W("C10", "Vol-managed BTC beta with 200-day filter", "managed_beta", "1d", "BTC", dict(target_vol=0.30, cap=1.0, trend_n=200, vol_win=30, reb=1),
  band=0.10, gross_cap=1.0, thesis="Long BTC only above its 200-day EMA, scaled to 30% target vol (cap 1x); the value is drawdown, so G5 is read vs vol-matched buy and hold.", rw=[], chg="NEW (benchmark-aware baseline).", prior="med")
W("C11", "Vol-managed majors basket", "managed_beta", "1d", "MAJ5", dict(target_vol=0.35, cap=1.0, trend_n=150, vol_win=30, reb=1),
  band=0.03, gross_cap=1.0, thesis="Equal-weight majors, each leg trend-gated and vol-scaled; diversification across 5 names lowers the vol-targeting noise.", rw=[], chg="NEW.", prior="med")
E("C12", "Range-expansion bar with 10-bar break", "vol_expansion_break", "1h", "LIQ12", dict(N=10, mode="range_exp", rng_atr=2.0, clv_min=0.5, stop_atr=2.0),
  x=dict(max_hold=24, trail_atr=2.0), grid=dict(N=[8, 10, 14], rng_atr=[1.5, 2.0, 2.7], stop_atr=[1.5, 2.0, 2.7]),
  thesis="Bar range >=2 ATR(prior) closing in the outer half and breaking the 10-bar extreme: a pure impulse entry with trail.", rw=[42], chg="body-based stop -> ATR stop; 24-bar time stop.")
W("C13", "XS vol-expansion (vol-trend) factor", "xs_factor", "1d", "LIQ12", dict(factor="vol_trend", L_s=5, L_l=30, k=3, reb=7, side="ls", weights="inv_vol", vol_n=30, beta_neutral=True, beta_win=90, gross=1.0),
  band=0.05, grid=dict(k=[2, 3, 4], reb=[5, 7, 10]), thesis="Long names whose 5-day vol is expanding vs their 30-day vol, short contracting names: attention/volatility-expansion cross-section.", rw=[], chg="NEW (v1 prompt category D).", prior="low")
E("C14", "Daily macro squeeze release", "squeeze_release", "1d", "MAJ5", dict(n=20, mode="ttm", k_bb=2.0, k_kc=1.5, min_len=5, grace=3, stop_atr=2.0),
  x=dict(trail_atr=3.0), sz=dict(risk_pct=0.0075), thesis="Daily TTM squeeze (>=5 bars) release; very low turnover, tests whether compression works at macro scale.", rw=[93], chg="1h -> 1d.")

# ================================================================================================ D. market structure (18)
E("D01", "CHoCH retest with ATR-percentile band, 1h pooled", "choch_retest", "1h", "LIQ12", dict(k=3, W=12, tol_atr=0.3, inv_atr=0.5, stop_buf=0.25, stop_cap_atr=4.0),
  f=dict(atr_pct=dict(n=14, win=500, lo=0.3, hi=0.8)), x=dict(target_r=2.5, max_hold=60), grid=dict(k=[2, 3, 4], tol_atr=[0.2, 0.3, 0.4], W=[9, 12, 16]),
  thesis="Close through the last opposing swing (pivots confirmed after 3 bars) then rejection at the broken level, taken only when ATR percentile is in the 30-80 band; structural stop capped at 4 ATR.",
  rw=[2, 16, 31, 37, 38, 55, 56, 92], chg="9 per-market rows -> ONE pooled book (one verdict); band 30/80 and percentile window 500 kept as a-priori values and exposed to the neighbourhood test; stop capped; target 2.5R + 60-bar time stop.")
E("D02", "CHoCH retest, 4h pooled", "choch_retest", "4h", "LIQ12", dict(k=3, W=10, tol_atr=0.3, inv_atr=0.5, stop_buf=0.25, stop_cap_atr=4.0),
  f=dict(atr_pct=dict(n=14, win=250, lo=0.3, hi=0.8)), x=dict(target_r=2.5, max_hold=30), thesis="Same structure on 4h: pivots span days, cost_R roughly halves.", rw=[65], chg="NVDAUSDT 15m row -> crypto 4h (equity-linked 15m dropped).")
E("D03", "CHoCH retest with volume and ER bounds", "choch_retest", "1h", "LIQ12", dict(k=3, W=12, tol_atr=0.3, inv_atr=0.5, stop_mode="swing", stop_buf=0.25, stop_cap_atr=4.0, brk_vz=1.0, er_max=0.5),
  x=dict(target_r=2.0, max_hold=48), grid=dict(k=[2, 3, 4], brk_vz=[0.5, 1.0, 1.4], er_max=[0.4, 0.5, 0.65]),
  thesis="Break bar must carry volume z>=1 and the 20-bar efficiency must be <=0.5 (structure change inside chop, not a trend leg); stop at the opposing swing.", rw=[24, 34, 35], chg="ADX-bounded rule -> ER-bounded (ADX lags); swing stop vs retest stop.")
E("D04", "Bullish CHoCH retest, long-only, BTC bull regime", "choch_retest", "1h", "LIQ12", dict(k=3, W=12, tol_atr=0.3, inv_atr=0.5, stop_buf=0.25, stop_cap_atr=4.0), side="long",
  f=dict(regime=dict(assets=["BTCUSDT"], tf="1d", ema=100, mode="bull_only")), x=dict(target_r=2.5, max_hold=60),
  thesis="Only reversals up inside a BTC bull regime: aligns with the dominant factor instead of fighting it.", rw=[2, 16], chg="NEW asymmetry (long-only).")
E("D05", "Break of structure continuation (BOS), 1h", "bos_continuation", "1h", "LIQ12", dict(k=3, mode="bos", dist_atr=0.5, stop_buf=0.25, stop_cap_atr=4.0),
  f=dict(htf=dict(tf="4h", ema=50)), x=dict(trail_atr=3.0, max_hold=96), thesis="Close beyond the last confirmed swing by >=0.5 ATR in an HH/HL (LH/LL) structure, stop at the last opposing swing, chandelier trail.",
  rw=[90], chg="distance 0.5 ATR kept; HTF alignment; trail + time stop; pooled.")
E("D06", "Fib pullback inside last leg (38-62%), 1h", "bos_continuation", "1h", "LIQ12", dict(k=4, mode="fib", fib_lo=0.382, fib_hi=0.618, leg_min_atr=3.0, stop_buf=0.25, stop_cap_atr=4.0),
  f=dict(htf=dict(tf="4h", ema=50)), x=dict(target_r=2.0, max_hold=48), grid=dict(k=[3, 4, 5], leg_min_atr=[2.25, 3.0, 4.0], stop_cap_atr=[3.0, 4.0, 5.3]),
  thesis="Pullback into the 38.2-61.8% zone of the last swing leg (leg >=3 ATR) with a bullish/bearish bar, stop beyond the leg origin.", rw=[77], chg="62%/38% bands kept as structural constants; leg size gate; HTF filter.")
E("D07", "MTF-aligned BOS (1h trigger, 4h slope, 1d BTC)", "bos_continuation", "1h", "LIQ12", dict(k=3, mode="bos", dist_atr=0.5, stop_buf=0.25, stop_cap_atr=4.0),
  f=dict(htf=dict(tf="4h", ema=50, slope=True), regime=dict(assets=["BTCUSDT"], tf="1d", ema=50, mode="with")), x=dict(trail_atr=3.0, max_hold=96),
  thesis="1h BOS only when the 4h EMA50 slope and BTC 1d EMA50 point the same way: a strict three-timeframe alignment test.", rw=[32, 61, 86], chg="HTF structure pivots (early-exposure risk) -> HTF EMA trend read from the last closed bar.")
E("D08", "Sweep + FVG retrace, HTF-level, 1h", "fvg_retrace", "1h", "LIQ12", dict(gap_atr=0.5, W=12, mid_body_atr=0.5, sweep=True, sw_lb=12, stop_buf=0.25),
  f=dict(htf=dict(tf="4h", ema=50)), x=dict(target_r=2.0, max_hold=36), thesis="Prior-day high/low swept within 12 bars, followed by a 3-bar FVG >=0.5 ATR; entry on retrace to the gap midpoint with a close back through it.",
  rw=[30, 71, 94], chg="HTF level = last CLOSED daily H/L (lag 1): fixes the repo's audit finding A1 (HTF pivot exposed one bar early); 15m -> 1h; target 2R.", note="The three source rows ran with the A1 inflation; verdicts need a clean re-run.")
E("D09", "Sweep + FVG retrace, 15m (cost-gate test)", "fvg_retrace", "15m", "MAJ5", dict(gap_atr=0.8, W=16, mid_body_atr=0.5, sweep=True, sw_lb=16, stop_buf=0.25),
  x=dict(target_r=2.0, max_hold=32, max_cost_R=0.20), thesis="Kept only to test the cost gate: with cost_R capped at 0.20 most 15m setups are refused; expected to fail G8 if any survive.", rw=[30],
  chg="15m row retained with a stricter gate.", prior="low", note="Expected outcome documented before the run: cost-dominated.")
E("D10", "FVG retrace, 4h with 1d trend", "fvg_retrace", "4h", "LIQ12", dict(gap_atr=0.4, W=8, mid_body_atr=0.5, sweep=False, stop_buf=0.25),
  f=dict(htf=dict(tf="1d", ema=50)), x=dict(target_r=2.5, max_hold=18), thesis="FVG retrace without the sweep condition on 4h inside the daily trend.", rw=[30], chg="NEW timeframe; sweep removed (ablation partner of D08).")
E("D11", "Order-block retest, 1h", "order_block_retest", "1h", "LIQ12", dict(disp_atr=1.5, W=15, lb=10, ob_lb=5, stop_buf=0.25),
  f=dict(htf=dict(tf="4h", ema=50)), x=dict(target_r=2.5, max_hold=48), thesis="Last opposite candle before a structure-breaking displacement; enter the retest if price closes through the zone midpoint.", rw=[], chg="NEW formalisation of order blocks.")
E("D12", "Order-block retest, 4h", "order_block_retest", "4h", "LIQ12", dict(disp_atr=1.2, W=8, lb=8, ob_lb=4, stop_buf=0.25),
  x=dict(target_r=2.5, max_hold=24), thesis="Same on 4h.", rw=[], chg="NEW timeframe.")
E("D13", "Displacement + midpoint hold + consolidation break, 1h", "displacement_hold", "1h", "LIQ12", dict(disp_atr=1.5, hold_min=1, hold_max=3, body_frac=0.6, stop_buf=0.25),
  f=dict(vol_z=dict(n=50, min=0.5)), x=dict(target_r=2.5, max_hold=36), thesis="Dominant-body bar (>=1.5 ATR, body>=60% range), midpoint held 1-3 bars, entry on break of the post-impulse micro-range.",
  rw=[4, 11, 89], chg="per-market rows (SUI/ETH/15m) -> pooled 1h; volume filter z>=0.5; 2.5R + time stop.")
E("D14", "Displacement + midpoint hold, 4h", "displacement_hold", "4h", "LIQ12", dict(disp_atr=1.3, hold_min=1, hold_max=2, body_frac=0.6, stop_buf=0.25),
  x=dict(trail_atr=2.5, max_hold=24), thesis="Same on 4h with trailing exit.", rw=[4, 11], chg="NEW timeframe.")
E("D15", "BOS continuation 4h, BTC-regime aligned", "bos_continuation", "4h", "LIQ12", dict(k=3, mode="bos", dist_atr=0.5, stop_buf=0.25, stop_cap_atr=4.0),
  f=dict(regime=dict(assets=["BTCUSDT"], tf="1d", ema=100, mode="with")), x=dict(trail_atr=3.0, max_hold=48), thesis="4h BOS in the direction of BTC's daily regime.", rw=[90, 32], chg="NEW timeframe/regime.")
E("D16", "CHoCH retest, daily majors", "choch_retest", "1d", "MAJ8", dict(k=3, W=8, tol_atr=0.3, inv_atr=0.5, stop_buf=0.25, stop_cap_atr=4.0),
  x=dict(target_r=3.0, max_hold=20), sz=dict(risk_pct=0.0075), thesis="Daily structure shifts on 8 majors; sparse, cost-negligible.", rw=[24], chg="NEW timeframe.", note="Expect n<100 for years: informational unless MinTRL allows.")
E("D17", "Order-block retest, funding-gated", "order_block_retest", "1h", "FLOW7", dict(disp_atr=1.5, W=15, lb=10, ob_lb=5, stop_buf=0.25),
  f=dict(htf=dict(tf="4h", ema=50), funding=dict(z_max=1.5)), x=dict(target_r=2.5, max_hold=48), thesis="Order-block retests that do not pay crowded funding.", rw=[], chg="NEW (derivative-aware).")
E("D18", "Displacement hold, long-only in BTC bull regime", "displacement_hold", "1h", "LIQ12", dict(disp_atr=1.5, hold_min=1, hold_max=3, body_frac=0.6, stop_buf=0.25), side="long",
  f=dict(regime=dict(assets=["BTCUSDT"], tf="1d", ema=100, mode="bull_only")), x=dict(target_r=2.5, max_hold=36), thesis="Bullish displacements only, only while BTC is above its 100d EMA.", rw=[4], chg="NEW asymmetry.")

# ================================================================================================ E. sweeps / failed breaks / zone rejection (7)
E("E01", "Two-touch range sweep, 1h", "range_sweep_reversal", "1h", "LIQ12", dict(mode="wick", N=48, touches=2, tol_atr=0.3, min_sweep_atr=0.1, clv_min=0.2, vz_min=1.0, both_touch=True, stop_buf=0.25),
  x=dict(max_hold=24), grid=dict(N=[36, 48, 64], touches=[2, 3], vz_min=[0.5, 1.0, 1.4]),
  thesis="Both sides of a 48-bar range tested >=2 times; a wick through one side that closes back inside on volume z>=1; target = range midpoint, 24-bar time stop.",
  rw=[36], chg="old rule: range with two touches each extreme + sweep to midpoint; now tolerance in ATR, volume and close-location conditions, stop beyond sweep extreme +0.25 ATR.")
E("E02", "Failed breakout reversal, 1h", "range_sweep_reversal", "1h", "LIQ12", dict(mode="failed_break", N=20, fb_bars=3, stop_buf=0.25),
  x=dict(max_hold=24), grid=dict(N=[15, 20, 27], fb_bars=[2, 3, 4]), thesis="Close beyond the 20-bar level, then a close back inside within 3 bars: trapped breakout traders; target = range midpoint.",
  rw=[80, 88, 99], chg="per-market (ETH/SUI/BTC 5m) -> pooled 1h; stop beyond extreme; midpoint target.")
E("E03", "Zone rejection (two close pivots + wick), 1h", "range_sweep_reversal", "1h", "LIQ12", dict(mode="zone", k=3, zone_tol_atr=0.5, wick_min=0.5, tol_atr=0.2, stop_buf=0.25),
  x=dict(max_hold=36), grid=dict(k=[2, 3, 4], zone_tol_atr=[0.4, 0.5, 0.7], wick_min=[0.4, 0.5, 0.65]),
  thesis="Two confirmed pivot highs within 0.5 ATR define resistance; a >=50% wick rejection closing back below it is faded to the last swing low.", rw=[85], chg="pivot confirmation lag explicit; target = last opposing swing.")
E("E04", "Prior-day high/low sweep in the London/US window", "range_sweep_reversal", "1h", "LIQ12", dict(mode="session", min_sweep_atr=0.1, clv_min=0.2, stop_buf=0.25),
  f=dict(hours=[7, 8, 9, 10, 11, 12, 13, 14, 15, 16]), x=dict(max_hold=12), grid=dict(clv_min=[0.15, 0.2, 0.27], min_sweep_atr=[0.075, 0.1, 0.13]),
  thesis="Sweep of the previous UTC day's high/low during 07-16 UTC that closes back inside, faded to the previous-day midpoint.", rw=[], chg="NEW (calendar-aware sweep).", prior="low")
E("E05", "Wick sweep, 4h", "range_sweep_reversal", "4h", "LIQ12", dict(mode="wick", N=30, touches=2, tol_atr=0.3, min_sweep_atr=0.1, clv_min=0.2, vz_min=0.5, stop_buf=0.25),
  x=dict(max_hold=12), thesis="Equal-high/low sweep on 4h bars with moderate volume.", rw=[36], chg="NEW timeframe.")
E("E06", "Failed breakout reversal, 4h majors", "range_sweep_reversal", "4h", "MAJ8", dict(mode="failed_break", N=30, fb_bars=2, stop_buf=0.25),
  x=dict(max_hold=12), thesis="Failed 30-bar break reversals on 4h for the 8 deepest books.", rw=[80], chg="NEW timeframe/universe.")
E("E07", "Wick sweep confirmed by taker flow", "range_sweep_reversal", "1h", "FLOW7", dict(mode="wick", N=48, touches=2, tol_atr=0.3, min_sweep_atr=0.1, clv_min=0.2, vz_min=1.0, stop_buf=0.25),
  f=dict(flow=dict(n=3, z_min=0.0)), x=dict(max_hold=24), thesis="Sweep reversals taken only when short-window taker imbalance already points in the reversal direction.", rw=[36], chg="NEW (flow-confirmed).")

# ================================================================================================ F. mean reversion & pairs (15)
E("F01", "VWAP z-fade in low-efficiency regimes, 1h", "zscore_fade", "1h", "MAJ8", dict(ref="vwap", z_win=100, z_in=2.5, z_out=0.3, er_n=20, er_max=0.3, rej=0.2, stop_atr=3.0),
  x=dict(max_hold=24), thesis="Fade >=2.5 sigma deviations from the UTC-day VWAP only when 20-bar efficiency <=0.3 and the bar closes off its extreme; target VWAP.",
  rw=[75], chg="old row compounded full equity over 17,850 trades (DD -76.3%, SIN VEREDICTO) -> risk-based sizing, ER regime gate, cost gate, time stop.", prior="low")
E("F02", "EMA50 z-fade, 4h", "zscore_fade", "4h", "LIQ12", dict(ref="ema", ref_n=50, z_win=60, z_in=2.2, z_out=0.3, er_n=20, er_max=0.35, rej=0.0, stop_atr=3.0),
  x=dict(max_hold=18), thesis="4h deviations from EMA50 faded only in low-ER regimes; fewer, larger, cost-light trades.", rw=[48, 75], chg="1h/15m -> 4h pooled.", prior="low")
E("F03", "VWAP z-fade, funding-aware", "zscore_fade", "1h", "FLOW7", dict(ref="vwap", z_win=100, z_in=2.5, z_out=0.3, er_n=20, er_max=0.3, rej=0.2, stop_atr=3.0),
  f=dict(funding=dict(z_max=1.0)), x=dict(max_hold=24), thesis="F01 with a crowding veto: no long reversion when funding z>1, no short when z<-1.", rw=[75], chg="adds funding veto.", prior="low")
E("F04", "RSI-2 / EMA200 snap-back, daily", "rsi_snap", "1d", "MAJ8", dict(rsi_n=2, lo=10, hi=90, exit_hi=60, exit_lo=40, trend_n=200, snap=False, stop_atr=2.5),
  x=dict(max_hold=10), thesis="Connors RSI-2 extremes in the direction of the 200-day trend, exit when RSI normalises.", rw=[21, 67], chg="QQQ 1d / SPX 1h -> crypto 1d pooled MAJ8.", prior="low")
E("F05", "RSI-3 snap-back, 4h", "rsi_snap", "4h", "LIQ12", dict(rsi_n=3, lo=15, hi=85, exit_hi=60, exit_lo=40, trend_n=100, snap=True, stop_atr=2.5),
  x=dict(max_hold=12), thesis="Entry on the first bar RSI exits the extreme (snap), trend-gated by EMA100.", rw=[67], chg="NEW timeframe, snap entry.", prior="low")
E("F06", "RSI-14 30/70 in range regimes, 1h", "rsi_snap", "1h", "MAJ5", dict(rsi_n=14, lo=25, hi=75, exit_hi=50, exit_lo=50, trend_n=200, trend_gate=False, snap=False, stop_atr=3.0),
  f=dict(er=dict(n=20, hi=0.3)), x=dict(max_hold=24), thesis="RSI-14 extremes only when efficiency <=0.3 (no trend gate): tests whether the regime gate rescues the textbook rule.", rw=[48], chg="SOLUSDC single-market -> pooled MAJ5; ER regime gate; exit at RSI 50.", prior="low")
E("F07", "Streak exhaustion fade, 1h", "exhaustion_fade", "1h", "LIQ12", dict(k=5, vol_fall=True, mean_n=20, stop_buf=0.5),
  x=dict(max_hold=12), thesis="5 same-colour bars with shrinking body and falling volume; fade toward the 20-bar mean.", rw=[41], chg="5m -> 1h (cost); deceleration defined on body and volume.", prior="low")
E("F08", "Streak exhaustion fade, 4h", "exhaustion_fade", "4h", "LIQ12", dict(k=4, vol_fall=True, mean_n=20, stop_buf=0.5),
  x=dict(max_hold=8), thesis="Same on 4h.", rw=[41], chg="NEW timeframe.", prior="low")
W("F09", "Pairs spread (6 pairs), 1h", "pairs_spread", "1h", "LIQ12", dict(pairs=[("ETHUSDT", "BTCUSDT"), ("SOLUSDT", "ETHUSDT"), ("LINKUSDT", "ETHUSDT"), ("AVAXUSDT", "SOLUSDT"), ("XRPUSDT", "ADAUSDT"), ("DOGEUSDT", "XRPUSDT")],
  beta_win=720, hl_win=720, z_in=2.0, z_out=0.5, z_stop=4.0, hl_min=4, hl_max=120, t_mult=3.0, pair_gross=1.0), band=0.0, gross_cap=2.0,
  thesis="Rolling level regression residual z>=2 with AR(1) half-life between 4 and 120 bars; exit at |z|<=0.5, stop |z|>=4, time stop 3 half-lives; dollar- and beta-weighted legs.",
  rw=[], chg="NEW (the repo's cointegration rows were 0/15: HL gate and pair-by-pair attribution are the new safeguards).", prior="low")
W("F10", "Pairs spread (6 pairs), 4h", "pairs_spread", "4h", "LIQ12", dict(pairs=[("ETHUSDT", "BTCUSDT"), ("SOLUSDT", "ETHUSDT"), ("LINKUSDT", "ETHUSDT"), ("AVAXUSDT", "SOLUSDT"), ("XRPUSDT", "ADAUSDT"), ("DOGEUSDT", "XRPUSDT")],
  beta_win=360, hl_win=360, z_in=2.0, z_out=0.5, z_stop=4.0, hl_min=2, hl_max=60, t_mult=3.0, pair_gross=1.0), band=0.0, gross_cap=2.0,
  thesis="Same on 4h bars (half-life in bars of 4h).", rw=[], chg="NEW timeframe.", prior="low")
E("F11", "Range-midpoint fade at ER<0.25, 1h", "zscore_fade", "1h", "LIQ12", dict(ref="mid", ref_n=48, z_win=100, z_in=2.0, z_out=0.3, er_n=20, er_max=0.25, rej=0.3, stop_atr=2.5),
  x=dict(max_hold=24), thesis="Deviation from the 48-bar range midpoint in ER<0.25 regimes with a rejecting close; target midpoint.", rw=[], chg="NEW (range reference instead of VWAP).", prior="low")
E("F12", "EMA20 z-fade with rejection, 1h", "zscore_fade", "1h", "LIQ12", dict(ref="ema", ref_n=20, z_win=20, z_in=2.2, z_out=0.3, er_n=20, er_max=0.3, rej=0.4, stop_atr=2.5),
  x=dict(max_hold=16), thesis="Bollinger-style stretch from EMA20 with a rejection close in a low-ER regime.", rw=[48], chg="NEW.", prior="low")
E("F13", "Streak exhaustion fade, daily", "exhaustion_fade", "1d", "MAJ8", dict(k=4, vol_fall=True, mean_n=10, stop_buf=0.5),
  x=dict(max_hold=5), sz=dict(risk_pct=0.0075), thesis="4 same-sign daily bars with deceleration; low turnover, cost-light.", rw=[41], chg="NEW timeframe.", prior="low")
W("F14", "Pairs spread (6 pairs), daily", "pairs_spread", "1d", "LIQ12", dict(pairs=[("ETHUSDT", "BTCUSDT"), ("SOLUSDT", "ETHUSDT"), ("LINKUSDT", "ETHUSDT"), ("AVAXUSDT", "SOLUSDT"), ("XRPUSDT", "ADAUSDT"), ("DOGEUSDT", "XRPUSDT")],
  beta_win=180, hl_win=180, z_in=2.0, z_out=0.5, z_stop=4.0, hl_min=2, hl_max=30, t_mult=3.0, pair_gross=1.0), band=0.0, gross_cap=2.0,
  thesis="Daily pairs, slowest and cheapest variant.", rw=[], chg="NEW timeframe.", prior="low")
E("F15", "Capitulation fade (volume climax), 1h", "zscore_fade", "1h", "LIQ12", dict(ref="vwap", z_win=100, z_in=2.5, z_out=0.3, er_n=20, er_max=1.0, rej=0.3, vz_min=2.5, stop_atr=3.0),
  x=dict(max_hold=24), thesis="No regime gate: the condition is a volume z>=2.5 climax at a >=2.5 sigma deviation with a rejecting close.", rw=[75], chg="NEW (climax variant).", prior="low")

# ================================================================================================ G. flow & derivatives (12)
E("G01", "Funding-extreme fade with rollover, 1h", "funding_fade", "1h", "FLOW7", dict(z_in=2.0, f_min=1e-4, n_ext=48, n_roll=12, ext_lb=24, ext_atr=2.0, stop_buf=0.5, stop_cap_atr=4.0),
  x=dict(max_hold=48), thesis="Funding z>=2 and above 0.01%/8h, price stretched >=2 ATR over EMA48 in the last 24 bars and rolling over through EMA12: crowd unwinding; funding received on the fade side.",
  rw=[64, 96], chg="per-market rows (ETH/SUI) -> pooled FLOW7; z and absolute floor both required; stop beyond the extension high; 48-bar time stop.", prior="med")
E("G02", "Funding-extreme fade, 4h", "funding_fade", "4h", "FLOW7", dict(z_in=2.5, f_min=1.5e-4, n_ext=30, n_roll=6, ext_lb=12, ext_atr=1.5, stop_buf=0.5, stop_cap_atr=4.0),
  x=dict(max_hold=18), thesis="Same on 4h with a stricter funding threshold.", rw=[64, 96], chg="NEW timeframe.", prior="med")
E("G03", "Taker-flow drift bands, 1h", "flow_drift", "1h", "FLOW7", dict(n=24, z_win=200, band=1.0, guard=6, exit_band=0.0, stop_atr=2.5),
  f=dict(htf=dict(tf="4h", ema=50)), x=dict(max_hold=72), thesis="EWMA of taker imbalance crosses +1 sigma with price above day VWAP and no opposite cross in the last 6 bars; exit when it crosses zero.",
  rw=[19, 95], chg="QQQ 1d row dropped (no taker data on equities); crypto 1h pooled FLOW7; anti-whipsaw guard parametrised.")
E("G04", "Donchian-48 with taker-flow confirmation", "donchian_trend", "1h", "FLOW7", dict(N=48, N_exit=16, stop_atr=2.0),
  f=dict(flow=dict(n=24, z_min=0.5), htf=dict(tf="4h", ema=50)), x=dict(trail_atr=3.0),
  thesis="Breakouts confirmed by aggressive same-side flow (imbalance EWMA z>=0.5) and 4h trend; unconfirmed breakouts are the false-break pool.",
  rw=[5, 14, 52, 60, 66, 70, 91], chg="S02 per-market bundles (7 rows) -> one pooled book; flow confirmation made explicit and tested by ablation against A04/A05.")
E("G05", "Price/CVD divergence, 1h", "flow_divergence", "1h", "FLOW7", dict(N=24, cvd_win=24, div_min=0.75, stop_buf=0.5),
  x=dict(target_r=2.0, max_hold=24), thesis="New 24-bar closing high not confirmed by 24-bar taker delta (>=0.75 sigma below its 24-bar peak): weak-participation fade.",
  rw=[9, 20, 84], chg="CVRMD/SMQE composite (VWAP band + RSI + MACD + CVD slope) reduced to the single testable divergence; composite stacking removed.", prior="low")
E("G06", "Price/CVD divergence, 4h", "flow_divergence", "4h", "FLOW7", dict(N=20, cvd_win=12, div_min=0.75, stop_buf=0.5),
  x=dict(target_r=2.0, max_hold=12), thesis="Same on 4h.", rw=[9], chg="NEW timeframe.", prior="low")
E("G07", "Absorption reversal, 1h", "absorption_reversal", "1h", "FLOW7", dict(vz_min=2.0, rng_max=0.8, imb_min=0.15, clv_min=0.2, stop_buf=0.25),
  x=dict(target_r=1.5, max_hold=12), thesis="High volume, narrow range and one-sided taker imbalance with the close against it: aggressors absorbed.", rw=[], chg="NEW.", prior="low")
E("G08", "BTC->alt lead-lag, 1h", "lead_lag", "1h", "LIQ12", dict(m=4, thr_z=1.5, gap_min=0.5, beta_win=500, stop_atr=2.5),
  x=dict(max_hold=8), thesis="BTC 4-bar move >=1.5 sigma; the alt has covered less than the beta-implied part (gap>=0.5 sigma): enter the alt in BTC's direction for up to 8 bars.", rw=[], chg="NEW (v1 prompt category G).", prior="low")
E("G09", "BTC->alt lead-lag, 4h", "lead_lag", "4h", "LIQ12", dict(m=3, thr_z=1.5, gap_min=0.5, beta_win=300, stop_atr=2.5),
  x=dict(max_hold=6), thesis="Same on 4h bars (12h impulse, 24h hold).", rw=[], chg="NEW timeframe.", prior="low")
W("G10", "XS taker-flow rank, 4h", "xs_factor", "4h", "FLOW7", dict(factor="taker_flow", L=18, k=2, reb=18, side="ls", weights="inv_vol", vol_n=180, beta_neutral=True, beta_win=540, gross=1.0),
  band=0.05, thesis="Rank 7 names by 3-day mean taker imbalance, long top-2 / short bottom-2, beta-neutral.", rw=[], chg="NEW (v1 prompt category F).", prior="low")
W("G11", "XS volume-surprise (attention) rank, daily", "xs_factor", "1d", "LIQ12", dict(factor="vol_surprise", L=7, vz_n=30, k=3, reb=7, side="ls", weights="inv_vol", vol_n=30, beta_neutral=True, beta_win=90, gross=1.0),
  band=0.05, thesis="Names with the largest 7-day average volume z-score vs their 30-day history are bought, the quietest sold (attention effect).", rw=[], chg="NEW.", prior="low")
E("G12", "Taker-flow drift, 4h", "flow_drift", "4h", "FLOW7", dict(n=12, z_win=120, band=1.0, guard=3, exit_band=0.0, stop_atr=3.0),
  x=dict(max_hold=24), thesis="Same drift rule on 4h bars.", rw=[19, 95], chg="NEW timeframe.", prior="low")

# ================================================================================================ H. calendar (5)
E("H01", "Weekend move fade (Sun 22:00 UTC)", "calendar_window", "1h", "MAJ8", dict(hour=22, dow=6, ref_h=48, mode="fade", thr_z=1.0, stop_atr=2.0),
  x=dict(max_hold=24), thesis="Fri-close-to-Sun 48h move of >=1 sigma is faded at Sunday 22:00 UTC for 24 hours (thin weekend liquidity overshoots).",
  rw=[33], chg="'gap >1%' (no gap exists on 24/7 perps) -> 48h move in sigma units; pooled MAJ8.", prior="low")
E("H02", "Sunday-night reversal, long-only", "calendar_window", "1h", "MAJ8", dict(hour=23, dow=6, ref_h=24, mode="fade", thr_z=1.0, stop_atr=2.0), side="long",
  x=dict(max_hold=12), thesis="After a >=1 sigma down move over the Sunday, buy the Sunday-night close and hold 12 hours.", rw=[17], chg="1-ATR rule from the Sunday open -> sigma-scaled 24h move; long-only as in the source.", prior="low")
E("H03", "US cash-open impulse follow", "calendar_window", "1h", "LIQ12", dict(hour=14, dow=[0, 1, 2, 3, 4], ref_h=3, mode="follow", thr_z=0.5, stop_atr=2.0),
  x=dict(max_hold=4), thesis="Weekday: the 3h move into 14:00 UTC (>=0.5 sigma) continues for 4 hours around the US cash open.", rw=[39], chg="'EMA cross only at 14-17 UTC' -> impulse-follow at 14:00 UTC.", prior="low")
E("H04", "Turn-of-month long bias", "calendar_window", "1h", "MAJ5", dict(hour=0, eom_days=2, mode="long", stop_atr=3.0),
  x=dict(max_hold=72), thesis="Long the last two days of each month (flow/rebalance seasonality), 72-hour hold; deliberately the weakest prior in the pack.", rw=[], chg="NEW.", prior="low")
E("H05", "UTC-daily-open drift follow", "calendar_window", "1h", "LIQ12", dict(hour=4, ref_h=4, mode="follow", thr_z=1.0, stop_atr=2.0),
  x=dict(max_hold=8), thesis="The first 4 hours after the UTC day open move >=1 sigma; follow for 8 more hours.", rw=[39], chg="NEW.", prior="low")

assert len(REG) == 100, len(REG)
assert len({r["id"] for r in REG}) == 100


def by_id(i):
    for r in REG:
        if r["id"] == i:
            return r
    raise KeyError(i)


def star_grid(s):
    """one-at-a-time +/- neighbours: [(label, {param: value})], base first."""
    out = [("base", {})]
    for k, v in s["grid"].items():
        for val in v:
            if val != s["p"].get(k):
                out.append((f"{k}={val}", {k: val}))
    return out


def design_arith(s, rt_bps=11.0):
    """Design arithmetic only (no performance): cost expressed in R for an assumed vol class."""
    tfm = TF_MIN[s["tf"]]
    sig_bar = SIGMA_ANN[s["uni"]] / math.sqrt(525600.0 / tfm)
    atr_bps = 1.25 * sig_bar * 1e4
    stop_atr = s["p"].get("stop_atr", s["p"].get("stop_cap_atr", 2.0) if s["tpl"] in ("choch_retest", "bos_continuation") else 2.0)
    if s["mode"] == "weights":
        return dict(assumed_atr_bps=round(atr_bps, 1), eff_breadth=EFF_BREADTH[s["uni"]])
    risk_bps = stop_atr * atr_bps
    return dict(assumed_atr_bps=round(atr_bps, 1), assumed_stop_bps=round(risk_bps, 1), cost_R_at_11bps=round(rt_bps / risk_bps, 3),
                cost_R_at_22bps=round(2 * rt_bps / risk_bps, 3), min_gross_edge_bps=2 * rt_bps, eff_breadth=EFF_BREADTH[s["uni"]])
