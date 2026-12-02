"""templates.py - 28 signal templates (24 event-mode, 4 weights-mode) + the filter stack.

Event templates return a Sig decided on the CLOSE of bar t (fill at t+1 open, engine.py):
    long/short   bool entry flags
    sl_long/sl_short   absolute stop price (NaN => no entry; stopless entries are impossible)
    exit_long/exit_short  optional signal exits (evaluated on the close, filled at next open)
    tp_long/tp_short      optional absolute targets
Weights templates return W (n x m) target weights decided on the close (NaN row = hold).
Every template is causal; selftest.py proves it by truncation for every one of the 100 strategies.
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
from numpy.lib.stride_tricks import sliding_window_view as swv
import pandas as pd
from core import (shift, sma, ema, rma, rstd, rmax, rmin, rsum, hh, ll, logret, roc, atr, zscore, rank_pct,
                  efficiency_ratio, rsi, slope_tstat, clv, rolling_beta, day_vwap, streak, count_true_run,
                  cross_up, cross_dn, swing_levels, TF_MIN, bars_per_year, EPS)


@dataclass
class Sig:
    long: np.ndarray
    short: np.ndarray
    sl_long: np.ndarray
    sl_short: np.ndarray
    exit_long: np.ndarray | None = None
    exit_short: np.ndarray | None = None
    tp_long: np.ndarray | None = None
    tp_short: np.ndarray | None = None


class Ctx:
    def __init__(self, panel):
        self.panel = panel

    def ref(self, sym):
        return self.panel.assets.get(sym)


def _blank(n):
    return np.zeros(n, bool), np.zeros(n, bool), np.full(n, np.nan), np.full(n, np.nan)


def sb(x):
    """previous-bar value of a boolean array."""
    x = np.asarray(x, bool)
    out = np.zeros_like(x)
    out[1:] = x[:-1]
    return out


def _nz(x):
    return np.where(np.isnan(x), False, x).astype(bool) if x.dtype != bool else x


def count_near(x, level, tol, N, side):
    """Number of bars among the PRIOR N (t-N..t-1) with x >= level[t]-tol[t] (side='hi') or x <= level[t]+tol[t] ('lo')."""
    x = np.asarray(x, float)
    n = len(x)
    out = np.full(n, np.nan)
    if n <= N:
        return out
    W = swv(x, N)[: n - N]          # row i = x[i..i+N-1]  -> t = i+N
    for a in range(0, W.shape[0], 4000):
        b = min(W.shape[0], a + 4000)
        w = W[a:b]
        lv = level[N + a: N + b][:, None]
        tl = tol[N + a: N + b][:, None]
        cnt = (w >= lv - tl).sum(axis=1) if side == "hi" else (w <= lv + tl).sum(axis=1)
        cnt = cnt.astype(float)
        cnt[np.isnan(level[N + a: N + b]) | np.isnan(tol[N + a: N + b])] = np.nan
        out[N + a: N + b] = cnt
    return out


# =============================================================================== A. trend / breakout
def donchian_trend(a, X, p):
    c, h, l, v, o = a.c, a.h, a.l, a.v, a.o
    n = len(c)
    N = p["N"]
    Nx = p.get("N_exit", max(N // 3, 5))
    at = a.atr(p.get("atr_n", 14))
    H, Lw = hh(h, N), ll(l, N)
    up, dn = c > H, c < Lw
    if p.get("fresh", True):
        up &= ~sb(up)
        dn &= ~sb(dn)
    ok = np.ones(n, bool)
    if p.get("vol_mult"):
        ok &= v > p["vol_mult"] * shift(sma(v, 20), 1)
    if p.get("er_min"):
        ok &= efficiency_ratio(c, p.get("er_n", 20)) >= p["er_min"]
    long, short, slL, slS = _blank(n)
    long, short = up & ok, dn & ok
    cap = p.get("stop_cap_atr", 6.0)
    mode = p.get("stop_mode", "atr")
    if mode == "atr":
        slL, slS = c - p.get("stop_atr", 2.0) * at, c + p.get("stop_atr", 2.0) * at
    elif mode == "box":      # opposite side of the N-bar box, capped
        slL = np.fmax(Lw, c - cap * at)
        slS = np.fmin(H, c + cap * at)
    else:                    # 'chan_exit': stop at the exit channel
        slL = np.fmax(ll(l, Nx), c - cap * at)
        slS = np.fmin(hh(h, Nx), c + cap * at)
    return Sig(long, short, slL, slS, exit_long=c < ll(l, Nx), exit_short=c > hh(h, Nx))


def breakout_retest(a, X, p):
    c, h, l, o = a.c, a.h, a.l, a.o
    n = len(c)
    N, W, tol, buf = p["N"], p.get("W", 10), p.get("tol_atr", 0.25), p.get("stop_buf", 0.25)
    at = a.atr(14)
    H, Lw = hh(h, N), ll(l, N)
    bu = (c > H) & ~sb(c > H)
    bd = (c < Lw) & ~sb(c < Lw)
    long, short, slL, slS = _blank(n)
    lu = ld = np.nan
    ageu = aged = 0
    lowu = highd = np.nan
    for t in range(n):
        if bu[t]:
            lu, ageu, lowu = H[t], 0, l[t]
        elif lu == lu:
            ageu += 1
            lowu = min(lowu, l[t])
            if ageu > W or c[t] < lu - tol * at[t]:
                lu = np.nan
            elif l[t] <= lu + tol * at[t] and c[t] > lu and c[t] > o[t]:
                long[t], slL[t] = True, min(lowu, lu) - buf * at[t]
                lu = np.nan
        if bd[t]:
            ld, aged, highd = Lw[t], 0, h[t]
        elif ld == ld:
            aged += 1
            highd = max(highd, h[t])
            if aged > W or c[t] > ld + tol * at[t]:
                ld = np.nan
            elif h[t] >= ld - tol * at[t] and c[t] < ld and c[t] < o[t]:
                short[t], slS[t] = True, max(highd, ld) + buf * at[t]
                ld = np.nan
    return Sig(long, short, slL, slS)


def ema_pullback(a, X, p):
    c, h, l, o = a.c, a.h, a.l, a.o
    n = len(c)
    f, s, m, pb = p.get("fast", 20), p.get("slow", 100), p.get("slope_n", 10), p.get("pb", 8)
    dip, buf = p.get("dip_atr", 0.5), p.get("stop_buf", 0.25)
    at = a.atr(14)
    ef, es = ema(c, f), ema(c, s)
    up = (ef > es) & (es > shift(es, m))
    dn = (ef < es) & (es < shift(es, m))
    lo_pb, hi_pb = rmin(l, pb), rmax(h, pb)
    long = up & cross_up(c, ef) & (lo_pb >= es) & ((ef - lo_pb) / at >= dip)
    short = dn & cross_dn(c, ef) & (hi_pb <= es) & ((hi_pb - ef) / at >= dip)
    mx, mn = p.get("stop_max_atr", 3.0), p.get("stop_min_atr", 0.75)
    slL = np.clip(lo_pb - buf * at, c - mx * at, c - mn * at)
    slS = np.clip(hi_pb + buf * at, c + mn * at, c + mx * at)
    return Sig(long, short, slL, slS, exit_long=c < es, exit_short=c > es)


def keltner_burst(a, X, p):
    c = a.c
    n = len(c)
    L, k = p.get("n", 20), p.get("k", 2.0)
    at = a.atr(L)
    mid = ema(c, L)
    er = efficiency_ratio(c, p.get("er_n", 20))
    expand = a.atr(14) / np.where(a.atr(100) > EPS, a.atr(100), np.nan) >= p.get("ar_min", 1.0)
    long = cross_up(c, mid + k * at) & (er >= p.get("er_min", 0.3)) & expand
    short = cross_dn(c, mid - k * at) & (er >= p.get("er_min", 0.3)) & expand
    ks = p.get("stop_atr", 2.0)
    return Sig(long, short, c - ks * at, c + ks * at, exit_long=c < mid, exit_short=c > mid)


def trend_tstat(a, X, p):
    c = a.c
    at = a.atr(14)
    t = slope_tstat(c, p["L"])
    ti, to = p.get("thr_in", 2.5), p.get("thr_out", 0.5)
    ks = p.get("stop_atr", 3.0)
    return Sig(cross_up(t, ti), cross_dn(t, -ti), c - ks * at, c + ks * at, exit_long=t < to, exit_short=t > -to)


def ha_trend(a, X, p):
    o, h, l, c = a.o, a.h, a.l, a.c
    n = len(c)
    m, tol, ks = p.get("m", 3), p.get("tol_atr", 0.05), p.get("stop_atr", 2.5)
    at = a.atr(14)
    hac = (o + h + l + c) / 4.0
    hao = np.full(n, np.nan)
    for t in range(n):
        if np.isnan(o[t]) or np.isnan(c[t]):
            continue
        hao[t] = (hao[t - 1] + hac[t - 1]) / 2.0 if (t > 0 and not np.isnan(hao[t - 1])) else (o[t] + c[t]) / 2.0
    hah = np.fmax(np.fmax(h, hao), hac)
    hal = np.fmin(np.fmin(l, hao), hac)
    green = (hac > hao) & (hal >= hao - tol * at)
    red = (hac < hao) & (hah <= hao + tol * at)
    long = count_true_run(green) == m
    short = count_true_run(red) == m
    return Sig(long, short, c - ks * at, c + ks * at, exit_long=hac < hao, exit_short=hac > hao)


# =============================================================================== C. volatility regime
def squeeze_release(a, X, p):
    c, h, l = a.c, a.h, a.l
    n = len(c)
    L, mode = p.get("n", 20), p.get("mode", "ttm")
    kbb, kkc = p.get("k_bb", 2.0), p.get("k_kc", 1.5)
    mid = sma(c, L)
    sd = rstd(c, L, ddof=0)
    bbu, bbl = mid + kbb * sd, mid - kbb * sd
    at = a.atr(L)
    me = ema(c, L)
    if mode == "ttm":
        sq = (bbu < me + kkc * at) & (bbl > me - kkc * at)
    else:
        width = (bbu - bbl) / mid
        sq = rank_pct(width, p.get("pct_win", 200)) <= p.get("q", 0.10)
    run = count_true_run(sq)
    rel = sb(sq) & ~sq & (shift(run, 1) >= p.get("min_len", 6))
    rec = rsum(rel.astype(float), p.get("grace", 2) + 1) > 0
    mom = c - mid
    rising = mom > shift(mom, 1)
    rl = rec & (mom > 0) & rising
    rs = rec & (mom < 0) & (mom < shift(mom, 1))
    long, short = rl & ~sb(rl), rs & ~sb(rs)
    ks = p.get("stop_atr", 1.5)
    ex = (c < me, c > me) if p.get("ema_exit", False) else (None, None)
    return Sig(long, short, c - ks * at, c + ks * at, exit_long=ex[0], exit_short=ex[1])


def compression_break(a, X, p):
    c, h, l, o = a.c, a.h, a.l, a.o
    n = len(c)
    m, R, box_atr, third = p.get("m", 8), p.get("R", 60), p.get("box_atr", 2.5), p.get("third", 0.333)
    at = a.atr(14)
    at1 = shift(at, 1)
    ch, cl = shift(rmax(h, m), 1), shift(rmin(l, m), 1)
    comp = (ch - cl) <= box_atr * at1
    if p.get("ratio_max"):
        comp &= shift(at / np.where(a.atr(100) > EPS, a.atr(100), np.nan), 1) <= p["ratio_max"]
    ph, pl = shift(rmax(h, R), m + 1), shift(rmin(l, R), m + 1)
    pos = ((ch + cl) / 2 - pl) / np.where((ph - pl) > EPS, ph - pl, np.nan)
    cl_ = clv(h, l, c)
    cf = 2 * p.get("close_frac", 0.6) - 1
    up = (c > ch) & comp & (cl_ >= cf)
    dn = (c < cl) & comp & (cl_ <= -cf)
    if third > 0:
        up &= pos >= 1 - third
        dn &= pos <= third
    buf = p.get("stop_buf", 0.25)
    return Sig(up, dn, cl - buf * at1, ch + buf * at1)


def vol_expansion_break(a, X, p):
    c, h, l, o = a.c, a.h, a.l, a.o
    N, mode = p["N"], p.get("mode", "rv_cross")
    at = a.atr(14)
    H, Lw = hh(h, N), ll(l, N)
    if mode == "rv_cross":
        rv = rstd(logret(c), p.get("rv_n", 24))
        rk = rank_pct(rv, p.get("pct_win", 500))
        cond = (rk >= p.get("p_hi", 0.8)) & (shift(rmin(rk, p.get("k", 24)), 1) <= p.get("p_lo", 0.3))
    elif mode == "atr_expand":
        an = p.get("atr_n", 14)
        a_ = a.atr(an)
        rk = rank_pct(a_ / c, p.get("pct_win", 500))
        cond = (a_ > shift(a_, p.get("k", 12)) * (1 + p.get("exp_min", 0.10))) & (rk >= p.get("min_rank", 0.5))
    else:  # range_exp
        cond = (h - l) >= p.get("rng_atr", 2.0) * shift(at, 1)
    cl_ = clv(h, l, c)
    up = (c > H) & cond
    dn = (c < Lw) & cond
    if mode == "range_exp":
        up &= cl_ >= p.get("clv_min", 0.5)
        dn &= cl_ <= -p.get("clv_min", 0.5)
    up &= ~sb(up)
    dn &= ~sb(dn)
    ks = p.get("stop_atr", 2.0)
    return Sig(up, dn, c - ks * at, c + ks * at)


# =============================================================================== D. market structure / SMC (formalized, causal)
def displacement_hold(a, X, p):
    c, h, l, o = a.c, a.h, a.l, a.o
    n = len(c)
    at = a.atr(14)
    body, rng = np.abs(c - o), h - l
    da, hmin, hmax = p.get("disp_atr", 1.5), p.get("hold_min", 1), p.get("hold_max", 3)
    buf = p.get("stop_buf", 0.25)
    du = (c > o) & (body >= da * shift(at, 1)) & (body >= p.get("body_frac", 0.6) * rng)
    dd = (c < o) & (body >= da * shift(at, 1)) & (body >= p.get("body_frac", 0.6) * rng)
    mid = (o + c) / 2
    long, short, slL, slS = _blank(n)
    for d in np.flatnonzero(du):
        for t in range(d + 1, min(n, d + 2 + hmax)):
            if c[t] < mid[d]:
                break
            kh = t - 1 - d
            if kh > hmax:
                break
            if kh >= hmin and c[t] > np.max(h[d + 1: t]):
                long[t] = True
                slL[t] = min(mid[d], np.min(l[d + 1: t + 1])) - buf * at[t]
                break
    for d in np.flatnonzero(dd):
        for t in range(d + 1, min(n, d + 2 + hmax)):
            if c[t] > mid[d]:
                break
            kh = t - 1 - d
            if kh > hmax:
                break
            if kh >= hmin and c[t] < np.min(l[d + 1: t]):
                short[t] = True
                slS[t] = max(mid[d], np.max(h[d + 1: t + 1])) + buf * at[t]
                break
    return Sig(long, short, slL, slS)


def choch_retest(a, X, p):
    c, h, l, o = a.c, a.h, a.l, a.o
    n = len(c)
    k, W, tol, inv, buf = p.get("k", 3), p.get("W", 12), p.get("tol_atr", 0.3), p.get("inv_atr", 0.5), p.get("stop_buf", 0.25)
    cap = p.get("stop_cap_atr", 4.0)
    at = a.atr(14)
    sw = swing_levels(h, l, k)
    sh, sh1, sl_, sl1 = sw["sh"], sw["sh_prev"], sw["sl"], sw["sl_prev"]
    up_state = (sh > sh1) & (sl_ > sl1)
    dn_state = (sh < sh1) & (sl_ < sl1)
    vz = a.vol_z(50)
    er = efficiency_ratio(c, 20)
    long, short, slL, slS = _blank(n)
    bear = None   # (BL, swing_high, hi_since, age)
    bull = None
    for t in range(1, n):
        # --- bearish CHoCH detection (needs prior up-structure)
        if bear is None and up_state[t - 1] and c[t] < sl_[t - 1] and shift(c, 1)[t] >= sl_[t - 1]:
            if (p.get("brk_vz") is None or vz[t] >= p["brk_vz"]) and (p.get("er_max") is None or er[t] <= p["er_max"]):
                bear = [sl_[t - 1], sh[t - 1], h[t], 0]
        elif bear is not None:
            bear[3] += 1
            bear[2] = max(bear[2], h[t])
            BL = bear[0]
            if bear[3] > W or c[t] > BL + inv * at[t]:
                bear = None
            elif h[t] >= BL - tol * at[t] and c[t] < BL and c[t] < o[t]:
                stop = (bear[1] if p.get("stop_mode", "retest") == "swing" else bear[2]) + buf * at[t]
                if stop - c[t] <= cap * at[t]:
                    short[t], slS[t] = True, stop
                bear = None
        if bull is None and dn_state[t - 1] and c[t] > sh[t - 1] and shift(c, 1)[t] <= sh[t - 1]:
            if (p.get("brk_vz") is None or vz[t] >= p["brk_vz"]) and (p.get("er_max") is None or er[t] <= p["er_max"]):
                bull = [sh[t - 1], sl_[t - 1], l[t], 0]
        elif bull is not None:
            bull[3] += 1
            bull[2] = min(bull[2], l[t])
            BL = bull[0]
            if bull[3] > W or c[t] < BL - inv * at[t]:
                bull = None
            elif l[t] <= BL + tol * at[t] and c[t] > BL and c[t] > o[t]:
                stop = (bull[1] if p.get("stop_mode", "retest") == "swing" else bull[2]) - buf * at[t]
                if c[t] - stop <= cap * at[t]:
                    long[t], slL[t] = True, stop
                bull = None
    return Sig(long, short, slL, slS)


def bos_continuation(a, X, p):
    c, h, l, o = a.c, a.h, a.l, a.o
    n = len(c)
    k, mode, buf = p.get("k", 3), p.get("mode", "bos"), p.get("stop_buf", 0.25)
    at = a.atr(14)
    sw = swing_levels(h, l, k)
    sh, sh1, sl_, sl1 = sw["sh"], sw["sh_prev"], sw["sl"], sw["sl_prev"]
    up_state = (sh > sh1) & (sl_ > sl1)
    dn_state = (sh < sh1) & (sl_ < sl1)
    cap = p.get("stop_cap_atr", 4.0)
    if mode == "bos":
        dist = p.get("dist_atr", 0.5)
        lv_u, lv_d = shift(sh, 1), shift(sl_, 1)
        at1 = shift(at, 1)
        long = shift(up_state.astype(float), 1).astype(bool) & (c > lv_u + dist * at1) & (shift(c, 1) <= lv_u)
        short = shift(dn_state.astype(float), 1).astype(bool) & (c < lv_d - dist * at1) & (shift(c, 1) >= lv_d)
        slL = np.fmax(shift(sl_, 1) - buf * at1, c - cap * at)
        slS = np.fmin(shift(sh, 1) + buf * at1, c + cap * at)
        return Sig(long, short, slL, slS, exit_long=c < sl_, exit_short=c > sh)
    flo, fhi, lmin = p.get("fib_lo", 0.382), p.get("fib_hi", 0.618), p.get("leg_min_atr", 3.0)
    leg = sh - sl_
    leg_up = sw["sl_idx"] < sw["sh_idx"]
    leg_dn = sw["sh_idx"] < sw["sl_idx"]
    zt, zb = sh - flo * leg, sh - fhi * leg
    raw_l = up_state & leg_up & (leg >= lmin * at) & (l <= zt) & (c >= zb) & (c > o)
    zb2, zt2 = sl_ + flo * leg, sl_ + fhi * leg
    raw_s = dn_state & leg_dn & (leg >= lmin * at) & (h >= zb2) & (c <= zt2) & (c < o)
    long, short = raw_l & ~sb(raw_l), raw_s & ~sb(raw_s)
    slL = np.fmax(sl_ - buf * at, c - cap * at)
    slS = np.fmin(sh + buf * at, c + cap * at)
    return Sig(long, short, slL, slS, exit_long=c < sl_, exit_short=c > sh)


def fvg_retrace(a, X, p):
    c, h, l, o = a.c, a.h, a.l, a.o
    n = len(c)
    g, W, buf = p.get("gap_atr", 0.5), p.get("W", 12), p.get("stop_buf", 0.25)
    at = a.atr(14)
    gap_up = l - shift(h, 2)
    gap_dn = shift(l, 2) - h
    mb = p.get("mid_body_atr", 0.0)
    mid_up = (shift(c, 1) - shift(o, 1)) >= mb * at
    mid_dn = (shift(o, 1) - shift(c, 1)) >= mb * at
    bu = (gap_up >= g * at) & mid_up
    bd = (gap_dn >= g * at) & mid_dn
    if p.get("sweep"):
        lb = p.get("sw_lb", 12)
        pdl = a.htf(1440, "pdl", lambda hb: hb["l"])
        pdh = a.htf(1440, "pdh", lambda hb: hb["h"])
        bu &= shift(rmin(l, lb), 1) < pdl
        bd &= shift(rmax(h, lb), 1) > pdh
    long, short, slL, slS = _blank(n)
    zu = zd = None  # (bot, top, age)
    for t in range(2, n):
        if zu is not None:
            zu[2] += 1
            if zu[2] > W or c[t] < zu[0]:
                zu = None
            elif l[t] <= zu[1] and c[t] >= (zu[0] + zu[1]) / 2 and c[t] > o[t]:
                long[t], slL[t] = True, zu[0] - buf * at[t]
                zu = None
        if zd is not None:
            zd[2] += 1
            if zd[2] > W or c[t] > zd[1]:
                zd = None
            elif h[t] >= zd[0] and c[t] <= (zd[0] + zd[1]) / 2 and c[t] < o[t]:
                short[t], slS[t] = True, zd[1] + buf * at[t]
                zd = None
        if bu[t]:
            zu = [h[t - 2], l[t], 0]
        if bd[t]:
            zd = [h[t], l[t - 2], 0]
    return Sig(long, short, slL, slS)


def order_block_retest(a, X, p):
    c, h, l, o = a.c, a.h, a.l, a.o
    n = len(c)
    da, W, lb, obl, buf = p.get("disp_atr", 1.5), p.get("W", 15), p.get("lb", 10), p.get("ob_lb", 5), p.get("stop_buf", 0.25)
    at = a.atr(14)
    body = np.abs(c - o)
    du = (c > o) & (body >= da * shift(at, 1)) & (c > shift(rmax(h, lb), 1))
    dd = (c < o) & (body >= da * shift(at, 1)) & (c < shift(rmin(l, lb), 1))
    long, short, slL, slS = _blank(n)
    zu = zd = None
    for t in range(1, n):
        if zu is not None:
            zu[3] += 1
            if zu[3] > W or c[t] < zu[2]:
                zu = None
            elif l[t] <= zu[1] and c[t] >= (zu[0] + zu[1]) / 2 and c[t] > o[t]:
                long[t], slL[t] = True, zu[2] - buf * at[t]
                zu = None
        if zd is not None:
            zd[3] += 1
            if zd[3] > W or c[t] > zd[2]:
                zd = None
            elif h[t] >= zd[0] and c[t] <= (zd[0] + zd[1]) / 2 and c[t] < o[t]:
                short[t], slS[t] = True, zd[2] + buf * at[t]
                zd = None
        if du[t]:
            for j in range(t - 1, max(t - 1 - obl, -1), -1):
                if c[j] < o[j]:
                    zu = [c[j], o[j], l[j], 0]
                    break
        if dd[t]:
            for j in range(t - 1, max(t - 1 - obl, -1), -1):
                if c[j] > o[j]:
                    zd = [o[j], c[j], h[j], 0]
                    break
    return Sig(long, short, slL, slS)


# =============================================================================== E. sweeps / failed breaks / zone rejection
def range_sweep_reversal(a, X, p):
    c, h, l, o, v = a.c, a.h, a.l, a.o, a.v
    n = len(c)
    mode, N, buf = p.get("mode", "wick"), p.get("N", 48), p.get("stop_buf", 0.25)
    at = a.atr(14)
    cl_ = clv(h, l, c)
    long, short, slL, slS = _blank(n)
    tpL = tpS = None
    if mode in ("wick", "failed_break"):
        Hh, Ll = hh(h, N), ll(l, N)
        mid = (Hh + Ll) / 2
        tpL, tpS = mid.copy(), mid.copy()
    if mode == "wick":
        tol, tch, msw = p.get("tol_atr", 0.3), p.get("touches", 2), p.get("min_sweep_atr", 0.1)
        th = count_near(h, Hh, tol * at, N, "hi")
        tl = count_near(l, Ll, tol * at, N, "lo")
        vzok = a.vol_z(50) >= p.get("vz_min", 0.0)
        cm = p.get("clv_min", 0.2)
        both = p.get("both_touch", False)
        sh_ = (h > Hh + msw * at) & (c < Hh) & (cl_ <= -cm) & (th >= tch) & vzok
        sl2 = (l < Ll - msw * at) & (c > Ll) & (cl_ >= cm) & (tl >= tch) & vzok
        if both:
            sh_ &= tl >= tch
            sl2 &= th >= tch
        short, long = sh_, sl2
        slS = h + buf * at
        slL = l - buf * at
    elif mode == "failed_break":
        fb = p.get("fb_bars", 3)
        bu = (c > Hh) & ~sb(c > Hh)
        bd = (c < Ll) & ~sb(c < Ll)
        su = sd = None
        for t in range(n):
            if su is not None:
                su[2] += 1
                su[1] = max(su[1], h[t])
                if su[2] > fb:
                    su = None
                elif c[t] < su[0]:
                    short[t], slS[t] = True, su[1] + buf * at[t]
                    su = None
            if sd is not None:
                sd[2] += 1
                sd[1] = min(sd[1], l[t])
                if sd[2] > fb:
                    sd = None
                elif c[t] > sd[0]:
                    long[t], slL[t] = True, sd[1] - buf * at[t]
                    sd = None
            if bu[t]:
                su = [Hh[t], h[t], 0]
            if bd[t]:
                sd = [Ll[t], l[t], 0]
    elif mode == "zone":
        sw = swing_levels(h, l, p.get("k", 3))
        zt, wm = p.get("zone_tol_atr", 0.5), p.get("wick_min", 0.5)
        rng = np.where((h - l) > EPS, h - l, np.nan)
        uw = (h - np.fmax(o, c)) / rng
        lw = (np.fmin(o, c) - l) / rng
        zhi = np.fmax(sw["sh"], sw["sh_prev"])
        zlo = np.fmin(sw["sl"], sw["sl_prev"])
        two_hi = np.abs(sw["sh"] - sw["sh_prev"]) <= zt * at
        two_lo = np.abs(sw["sl"] - sw["sl_prev"]) <= zt * at
        tol = p.get("tol_atr", 0.2)
        short = two_hi & (h >= zhi - tol * at) & (c < zhi) & (uw >= wm)
        long = two_lo & (l <= zlo + tol * at) & (c > zlo) & (lw >= wm)
        slS = np.fmax(h, zhi) + buf * at
        slL = np.fmin(l, zlo) - buf * at
        tpL, tpS = sw["sh"].copy(), sw["sl"].copy()
    else:  # session: previous-day high/low sweep
        pdh = a.htf(1440, "pdh", lambda hb: hb["h"])
        pdl = a.htf(1440, "pdl", lambda hb: hb["l"])
        msw = p.get("min_sweep_atr", 0.1)
        cm = p.get("clv_min", 0.2)
        short = (h > pdh + msw * at) & (c < pdh) & (cl_ <= -cm)
        long = (l < pdl - msw * at) & (c > pdl) & (cl_ >= cm)
        slS, slL = h + buf * at, l - buf * at
        mid = (pdh + pdl) / 2
        tpL, tpS = mid.copy(), mid.copy()
    return Sig(long, short, slL, slS, tp_long=tpL, tp_short=tpS)


# =============================================================================== F. mean reversion (regime-gated)
def zscore_fade(a, X, p):
    c, h, l, o, v = a.c, a.h, a.l, a.o, a.v
    n = len(c)
    ref_m, zw, zi, zo = p.get("ref", "vwap"), p.get("z_win", 100), p.get("z_in", 2.5), p.get("z_out", 0.3)
    at = a.atr(14)
    if ref_m == "vwap":
        ref = day_vwap(a.ts, h, l, c, v)
    elif ref_m == "ema":
        ref = ema(c, p.get("ref_n", 50))
    else:
        rn = p.get("ref_n", 48)
        ref = (rmax(h, rn) + rmin(l, rn)) / 2
    dev = c - ref
    z = dev / np.where(rstd(dev, zw) > EPS, rstd(dev, zw), np.nan)
    er_ok = efficiency_ratio(c, p.get("er_n", 20)) <= p.get("er_max", 0.35)
    cl_ = clv(h, l, c)
    rej = p.get("rej", 0.0)
    vzok = a.vol_z(50) >= p["vz_min"] if p.get("vz_min") is not None else np.ones(n, bool)
    long = (z <= -zi) & er_ok & (cl_ >= rej) & vzok
    short = (z >= zi) & er_ok & (cl_ <= -rej) & vzok
    ks = p.get("stop_atr", 3.0)
    return Sig(long, short, c - ks * at, c + ks * at, exit_long=z >= -zo, exit_short=z <= zo,
               tp_long=ref.copy(), tp_short=ref.copy())


def rsi_snap(a, X, p):
    c = a.c
    n = len(c)
    r = rsi(c, p.get("rsi_n", 2))
    lo, hi, xh, xl = p.get("lo", 10), p.get("hi", 90), p.get("exit_hi", 60), p.get("exit_lo", 40)
    tr = ema(c, p.get("trend_n", 200))
    at = a.atr(14)
    if p.get("snap", False):
        el = (shift(r, 1) <= lo) & (r > lo)
        es = (shift(r, 1) >= hi) & (r < hi)
    else:
        el, es = r <= lo, r >= hi
    long = el & (c > tr) if p.get("trend_gate", True) else el
    short = es & (c < tr) if p.get("trend_gate", True) else es
    if p.get("sides") == "long":
        short = np.zeros(n, bool)
    ks = p.get("stop_atr", 2.5)
    return Sig(long, short, c - ks * at, c + ks * at, exit_long=r >= xh, exit_short=r <= xl)


def exhaustion_fade(a, X, p):
    c, h, l, o, v = a.c, a.h, a.l, a.o, a.v
    n = len(c)
    k, buf = p.get("k", 5), p.get("stop_buf", 0.5)
    at = a.atr(14)
    sg = np.sign(c - o)
    st = streak(sg)
    body = np.abs(c - o)
    decel = body < shift(body, 1)
    if p.get("vol_fall", True):
        decel &= v < shift(v, 1)
    up = (sg > 0) & (st >= k) & decel
    dn = (sg < 0) & (st >= k) & decel
    mean = sma(c, p.get("mean_n", 20))
    slS = rmax(h, k) + buf * at
    slL = rmin(l, k) - buf * at
    return Sig(dn, up, slL, slS, tp_long=mean.copy(), tp_short=mean.copy())


def calendar_window(a, X, p):
    c = a.c
    n = len(c)
    tfm = a.tf_min
    ms = tfm * 60_000
    ts = a.ts
    close_hour = ((ts + ms) // 3_600_000) % 24
    dow = ((ts + ms) // 86_400_000 + 3) % 7
    dt = pd.to_datetime(ts + ms, unit="ms")
    ok = np.ones(n, bool)
    if p.get("hour") is not None:
        ok &= close_hour == p["hour"]
    if p.get("dow") is not None:
        d = p["dow"] if isinstance(p["dow"], (list, tuple)) else [p["dow"]]
        ok &= np.isin(dow, d)
    if p.get("eom_days"):
        ok &= (dt.days_in_month.to_numpy() - dt.day.to_numpy()) < p["eom_days"]
    if p.get("dom_in"):
        ok &= np.isin(dt.day.to_numpy(), p["dom_in"])
    at = a.atr(14)
    ks = p.get("stop_atr", 2.0)
    mode = p.get("mode", "fade")
    rb = max(int(p.get("ref_h", 24) * 60 // tfm), 1)
    mv = c / shift(c, rb) - 1.0
    sg = rstd(logret(c), 100) * np.sqrt(rb)
    z = mv / np.where(sg > EPS, sg, np.nan)
    thr = p.get("thr_z", 1.0)
    if mode == "fade":
        long, short = ok & (z <= -thr), ok & (z >= thr)
    elif mode == "follow":
        long, short = ok & (z >= thr), ok & (z <= -thr)
    elif mode == "long":
        long, short = ok & ~np.isnan(at), np.zeros(n, bool)
    else:
        long, short = np.zeros(n, bool), ok & ~np.isnan(at)
    return Sig(long, short, c - ks * at, c + ks * at)


# =============================================================================== G. flow / derivatives
def funding_fade(a, X, p):
    c, h, l = a.c, a.h, a.l
    n = len(c)
    if not a.has_fund:
        return Sig(*_blank(n))
    zi, fmin = p.get("z_in", 2.0), p.get("f_min", 1e-4)
    ne, nr, lbk, ea = p.get("n_ext", 48), p.get("n_roll", 12), p.get("ext_lb", 24), p.get("ext_atr", 2.0)
    at = a.atr(14)
    me = ema(c, ne)
    ext = (c - me) / at
    fz, fl = a.fund_z, a.fund_last
    fast = ema(c, nr)
    crowd_long = (fz >= zi) & (fl >= fmin)
    crowd_short = (fz <= -zi) & (fl <= -fmin)
    short = crowd_long & (rmax(ext, lbk) >= ea) & cross_dn(c, fast)
    long = crowd_short & (rmin(ext, lbk) <= -ea) & cross_up(c, fast)
    buf = p.get("stop_buf", 0.5)
    slS = rmax(h, lbk) + buf * at
    slL = rmin(l, lbk) - buf * at
    mx = p.get("stop_cap_atr", 4.0)
    slS = np.fmin(slS, c + mx * at)
    slL = np.fmax(slL, c - mx * at)
    return Sig(long, short, slL, slS, tp_long=me.copy(), tp_short=me.copy())


def flow_drift(a, X, p):
    c, h, l, v = a.c, a.h, a.l, a.v
    n = len(c)
    if a.tb is None:
        return Sig(*_blank(n))
    ie = ema(a.imb(), p.get("n", 24))
    z = zscore(ie, p.get("z_win", 200))
    band, g = p.get("band", 1.0), p.get("guard", 6)
    vw = day_vwap(a.ts, h, l, c, v)
    at = a.atr(14)
    gl = rsum(cross_dn(z, -band).astype(float), g) == 0
    gs = rsum(cross_up(z, band).astype(float), g) == 0
    long = cross_up(z, band) & (c > vw) & gl
    short = cross_dn(z, -band) & (c < vw) & gs
    ks = p.get("stop_atr", 2.5)
    return Sig(long, short, c - ks * at, c + ks * at, exit_long=z < p.get("exit_band", 0.0), exit_short=z > -p.get("exit_band", 0.0))


def flow_divergence(a, X, p):
    c, h, l, v = a.c, a.h, a.l, a.v
    n = len(c)
    if a.tb is None:
        return Sig(*_blank(n))
    N, cw, dm, buf = p.get("N", 24), p.get("cvd_win", 24), p.get("div_min", 0.75), p.get("stop_buf", 0.5)
    at = a.atr(14)
    d = a.imb() * v / np.where(shift(sma(v, 50), 1) > EPS, shift(sma(v, 50), 1), np.nan)
    cvd = rsum(d, cw)
    cs = rstd(cvd, 200)
    nh = c >= rmax(c, N)
    nl = c <= rmin(c, N)
    short = nh & (cvd < shift(rmax(cvd, N), 1) - dm * cs)
    long = nl & (cvd > shift(rmin(cvd, N), 1) + dm * cs)
    slS = rmax(h, 3) + buf * at
    slL = rmin(l, 3) - buf * at
    return Sig(long, short, slL, slS)


def absorption_reversal(a, X, p):
    c, h, l = a.c, a.h, a.l
    n = len(c)
    if a.tb is None:
        return Sig(*_blank(n))
    at = a.atr(14)
    imb, cl_, vz = a.imb(), clv(h, l, c), a.vol_z(50)
    narrow = (h - l) <= p.get("rng_max", 0.8) * shift(at, 1)
    base = (vz >= p.get("vz_min", 2.0)) & narrow
    short = base & (imb >= p.get("imb_min", 0.15)) & (cl_ <= -p.get("clv_min", 0.2))
    long = base & (imb <= -p.get("imb_min", 0.15)) & (cl_ >= p.get("clv_min", 0.2))
    buf = p.get("stop_buf", 0.25)
    return Sig(long, short, l - buf * at, h + buf * at)


def lead_lag(a, X, p):
    c = a.c
    n = len(c)
    btc = X.ref(p.get("lead", "BTCUSDT"))
    if btc is None or a.sym == p.get("lead", "BTCUSDT"):
        return Sig(*_blank(n))
    m, thr, gm, ks = p.get("m", 4), p.get("thr_z", 1.5), p.get("gap_min", 0.5), p.get("stop_atr", 2.5)
    at = a.atr(14)
    rb = roc(btc.c, m)
    zb = rb / (rstd(logret(btc.c), 100) * np.sqrt(m))
    ra = roc(c, m)
    sa = rstd(logret(c), 100) * np.sqrt(m)
    beta = rolling_beta(logret(c), logret(btc.c), p.get("beta_win", 500))
    gap = (beta * rb - ra) / np.where(sa > EPS, sa, np.nan)
    rl = (zb >= thr) & (gap >= gm)
    rs = (zb <= -thr) & (gap <= -gm)
    return Sig(rl & ~sb(rl), rs & ~sb(rs), c - ks * at, c + ks * at)


# =============================================================================== filter stack
def _trend_sign(a, tfm, e, slope):
    def fn(hb):
        em = ema(hb["c"], e)
        s = np.sign(hb["c"] - em)
        if slope:
            s = np.where(np.sign(em - shift(em, 1)) == s, s, 0.0)
        return s
    return a.htf(tfm, ("trend", e, slope), fn)


def apply_filters(sig, a, X, F, side="both"):
    n = len(a.c)
    mL, mS = np.ones(n, bool), np.ones(n, bool)
    f = F.get("htf")
    if f:
        tr = _trend_sign(a, TF_MIN[f["tf"]], f.get("ema", 50), f.get("slope", False))
        mL &= tr > 0
        mS &= tr < 0
    f = F.get("regime")
    if f:
        for sym in f["assets"]:
            ref = X.ref(sym)
            if ref is None:
                mL[:] = False
                mS[:] = False
                continue
            tr = _trend_sign(ref, TF_MIN[f.get("tf", "1d")], f.get("ema", 200), f.get("slope", False))
            md = f.get("mode", "with")
            if md in ("with", "bull_only"):
                mL &= tr > 0
            if md == "with" or md == "bear_only":
                mS &= tr < 0
            if md == "bull_only":
                mS[:] = False
            if md == "bear_only":
                mL[:] = False
    f = F.get("atr_pct")
    if f:
        rk = a.memo(("atrrk", f.get("n", 14), f.get("win", 500)),
                    lambda: rank_pct(a.atr(f.get("n", 14)) / a.c, f.get("win", 500)))
        m = (rk >= f.get("lo", 0.0)) & (rk <= f.get("hi", 1.0))
        mL &= m
        mS &= m
    f = F.get("er")
    if f:
        er = efficiency_ratio(a.c, f.get("n", 20))
        m = (er >= f.get("lo", 0.0)) & (er <= f.get("hi", 1.0))
        mL &= m
        mS &= m
    f = F.get("vol_z")
    if f:
        m = a.vol_z(f.get("n", 50)) >= f.get("min", 0.0)
        mL &= m
        mS &= m
    f = F.get("flow")
    if f:
        if a.tb is None:
            mL[:] = False
            mS[:] = False
        else:
            z = zscore(ema(a.imb(), f.get("n", 24)), f.get("z_win", 200))
            mL &= z >= f.get("z_min", 0.0)
            mS &= z <= -f.get("z_min", 0.0)
    f = F.get("funding")
    if f:
        fz = a.fund_z
        mL &= ~(fz > f.get("z_max", 1.5))
        mS &= ~(fz < -f.get("z_max", 1.5))
    f = F.get("hours")
    if f:
        hr = ((a.ts + a.tf_min * 60_000) // 3_600_000) % 24
        m = np.isin(hr, f)
        mL &= m
        mS &= m
    f = F.get("dow")
    if f:
        d = ((a.ts + a.tf_min * 60_000) // 86_400_000 + 3) % 7
        m = np.isin(d, f)
        mL &= m
        mS &= m
    sig.long = sig.long & mL
    sig.short = sig.short & mS
    if side == "long":
        sig.short = np.zeros(n, bool)
    elif side == "short":
        sig.long = np.zeros(n, bool)
    return sig


# =============================================================================== weights-mode templates
def reb_mask(ts, reb_bars, tf_min):
    blk = (ts // (reb_bars * tf_min * 60_000)).astype(np.int64)
    m = np.zeros(len(ts), bool)
    m[1:] = blk[1:] != blk[:-1]
    return m


def _mat(panel, syms, fn):
    return np.column_stack([fn(panel[s]) for s in syms])


def factor_matrix(panel, syms, p):
    name = p["factor"]
    L, s_ = p.get("L", 168), p.get("skip", 0)
    btc = panel.assets.get(p.get("bench", "BTCUSDT"))
    lrb = logret(btc.c) if btc is not None else None
    bw = p.get("beta_win", 720)

    def f(a):
        c, lr = a.c, logret(a.c)
        if name == "mom":
            return shift(c, s_) / shift(c, s_ + L) - 1.0
        if name == "mom_ra":
            return (shift(c, s_) / shift(c, s_ + L) - 1.0) / (shift(rstd(lr, L), s_) * np.sqrt(L))
        if name == "resid_mom":
            beta = rolling_beta(lr, lrb, bw)
            res = lr - beta * lrb
            return rsum(shift(res, s_), L)
        if name == "high_prox":
            return c / rmax(a.h, L)
        if name == "lowvol":
            return -rstd(lr, L)
        if name == "lowbeta":
            return -rolling_beta(lr, lrb, L)
        if name == "max_eff":
            return -rmax(lr, L)
        if name == "reversal":
            mom = c / shift(c, L) - 1.0
            return np.where(a.vol_z(50) <= p.get("vz_cap", 0.5), -mom, 0.0)
        if name == "carry":
            return -sma(a.fund_last, L) if a.has_fund else np.full(len(c), np.nan)
        if name == "taker_flow":
            return sma(a.imb(), L) if a.tb is not None else np.full(len(c), np.nan)
        if name == "vol_trend":
            return rstd(lr, p.get("L_s", 24)) / rstd(lr, p.get("L_l", 168)) - 1.0
        if name == "vol_surprise":
            return sma(a.vol_z(p.get("vz_n", 168)), L)
        raise KeyError(name)
    return _mat(panel, syms, f)


def xs_factor(panel, syms, p):
    n, m = panel.n, len(syms)
    F = factor_matrix(panel, syms, p)
    C = _mat(panel, syms, lambda a: a.c)
    LR = _mat(panel, syms, lambda a: logret(a.c))
    vol_n = p.get("vol_n", 168)
    SIG = _mat(panel, syms, lambda a: rstd(logret(a.c), vol_n))
    btc = panel.assets.get(p.get("bench", "BTCUSDT"))
    BETA = None
    if p.get("beta_neutral") and btc is not None:
        lrb = logret(btc.c)
        BETA = _mat(panel, syms, lambda a: rolling_beta(logret(a.c), lrb, p.get("beta_win", 720)))
    gL = p.get("gate_L")
    GATE = None
    if gL:
        GATE = np.column_stack([roc(C[:, j], gL) for j in range(m)])
    reb = reb_mask(panel.ts, p.get("reb", 168), panel.tf_min)
    k0, gross, side, wmode, gmode = p.get("k", 3), p.get("gross", 1.0), p.get("side", "ls"), p.get("weights", "inv_vol"), p.get("gate")
    vt, rho, vcap = p.get("vol_target"), p.get("rho", 0.6), p.get("vt_cap", 2.0)
    bpy = bars_per_year(panel.tf_min)
    W = np.full((n, m), np.nan)
    for t in np.flatnonzero(reb):
        f = F[t]
        el = ~np.isnan(f) & ~np.isnan(C[t]) & ~np.isnan(SIG[t])
        if gmode == "pos" and GATE is not None:
            el &= GATE[t] > 0
        idx = np.flatnonzero(el)
        k = min(k0, len(idx) // 2) if side == "ls" else min(k0, len(idx))
        w = np.zeros(m)
        if k >= 1:
            order = idx[np.argsort(f[idx])]
            longs = order[-k:]
            shorts = order[:k] if side == "ls" else np.array([], int)
            if gmode == "sym" and GATE is not None:
                longs = longs[GATE[t, longs] > 0]
                shorts = shorts[GATE[t, shorts] < 0]
            for leg, sg_ in ((longs, 1.0), (shorts, -1.0)):
                if len(leg) == 0:
                    continue
                raw = 1.0 / SIG[t, leg] if wmode == "inv_vol" else np.ones(len(leg))
                w[leg] = sg_ * raw / raw.sum()
            if side == "ls":
                w *= 0.5
                if BETA is not None and len(longs) and len(shorts):
                    bl = (w[longs] * BETA[t, longs]).sum()
                    bs = (-w[shorts] * BETA[t, shorts]).sum()
                    if bs > 1e-9 and np.isfinite(bl) and np.isfinite(bs):
                        w[shorts] *= float(np.clip(bl / bs, 0.5, 2.0))
            if vt:
                sg = SIG[t] * np.sqrt(bpy)
                nz = np.flatnonzero(w != 0)
                if len(nz):
                    var = ((w[nz] * sg[nz]) ** 2).sum()
                    cross = (w[nz] * sg[nz]).sum() ** 2 - ((w[nz] * sg[nz]) ** 2).sum()
                    est = np.sqrt(max(var + rho * cross, 1e-12))
                    w *= float(np.clip(vt / est, 0.0, vcap))
            g = np.abs(w).sum()
            if g > 0:
                w *= gross / g if not vt else 1.0
                g2 = np.abs(w).sum()
                if g2 > p.get("gross_cap", 2.0):
                    w *= p.get("gross_cap", 2.0) / g2
        W[t] = w
    return W


def tsmom_vt(panel, syms, p):
    n, m = panel.n, len(syms)
    L, thr_in, thr_out = p.get("L", 90), p.get("thr_in", 0.5), p.get("thr_out", 0.0)
    avt, wmax, longonly = p.get("asset_vt", 0.4), p.get("w_max", 1.0), p.get("long_only", False)
    bpy = bars_per_year(panel.tf_min)
    reb = reb_mask(panel.ts, p.get("reb", 1), panel.tf_min)
    Z = np.column_stack([roc(panel[s].c, L) / (rstd(logret(panel[s].c), L) * np.sqrt(L)) for s in syms])
    SG = np.column_stack([rstd(logret(panel[s].c), p.get("vol_n", L)) * np.sqrt(bpy) for s in syms])
    pos = np.zeros(m)
    W = np.full((n, m), np.nan)
    for t in range(n):
        z = Z[t]
        for j in range(m):
            if np.isnan(z[j]):
                pos[j] = 0
            elif pos[j] <= 0 and z[j] >= thr_in:
                pos[j] = 1
            elif pos[j] >= 0 and z[j] <= -thr_in and not longonly:
                pos[j] = -1
            elif pos[j] > 0 and z[j] < thr_out:
                pos[j] = 0
            elif pos[j] < 0 and z[j] > -thr_out:
                pos[j] = 0
        if reb[t]:
            w = np.where(np.isnan(SG[t]) | (SG[t] <= 0), 0.0, pos * np.minimum(wmax, avt / np.where(SG[t] > 0, SG[t], np.nan))) / max(m, 1)
            W[t] = np.nan_to_num(w)
    g = np.nansum(np.abs(W), axis=1)
    cap = p.get("gross_cap", 2.0)
    for t in np.flatnonzero(g > cap):
        W[t] *= cap / g[t]
    return W


def pairs_spread(panel, syms, p):
    """p['pairs'] = [(A,B),...]; rolling level regression log A on log B; z of the residual; half-life gate; state machine."""
    n, m = panel.n, len(syms)
    col = {s: i for i, s in enumerate(syms)}
    bw, hw = p.get("beta_win", 720), p.get("hl_win", 720)
    zin, zout, zstop = p.get("z_in", 2.0), p.get("z_out", 0.5), p.get("z_stop", 4.0)
    hlmin, hlmax, tmult, g_ = p.get("hl_min", 4), p.get("hl_max", 120), p.get("t_mult", 3.0), p.get("pair_gross", 1.0)
    W = np.full((n, m), np.nan)
    state = {}
    Zs, HL, BETA = {}, {}, {}
    pairs = [(x, y) for x, y in p["pairs"] if x in col and y in col]
    for (A, B) in pairs:
        la, lb = np.log(panel[A].c), np.log(panel[B].c)
        s = pd.Series(la)
        t_ = pd.Series(lb)
        cov = s.rolling(bw, min_periods=bw).cov(t_)
        var_b = t_.rolling(bw, min_periods=bw).var()
        beta = (cov / var_b).to_numpy()
        alpha = (s.rolling(bw, min_periods=bw).mean() - cov / var_b * t_.rolling(bw, min_periods=bw).mean()).to_numpy()
        res = la - alpha - beta * lb
        sd = rstd(res, bw)
        Zs[(A, B)] = res / np.where(sd > EPS, sd, np.nan)
        rs = pd.Series(res)
        ph = (rs.rolling(hw, min_periods=hw).cov(rs.shift(1)) / rs.shift(1).rolling(hw, min_periods=hw).var()).to_numpy()
        with np.errstate(invalid="ignore", divide="ignore"):
            HL[(A, B)] = np.where((ph > 0) & (ph < 1), -np.log(2) / np.log(ph), np.nan)
        BETA[(A, B)] = beta
        state[(A, B)] = [0, 0]  # side, age
    reb = reb_mask(panel.ts, p.get("reb", 1), panel.tf_min)
    cur = np.zeros(m)
    for t in range(n):
        changed = False
        for (A, B) in pairs:
            z, hl, bt = Zs[(A, B)][t], HL[(A, B)][t], BETA[(A, B)][t]
            sd_, age = state[(A, B)]
            if sd_ != 0:
                state[(A, B)][1] += 1
                lim = tmult * hl if np.isfinite(hl) else p.get("max_hold", 240)
                if np.isnan(z) or abs(z) <= zout or abs(z) >= zstop or state[(A, B)][1] > lim:
                    state[(A, B)] = [0, 0]
                    changed = True
            elif np.isfinite(z) and np.isfinite(hl) and hlmin <= hl <= hlmax and np.isfinite(bt) and bt > 0.2:
                if z <= -zin:
                    state[(A, B)] = [1, 0]
                    changed = True
                elif z >= zin:
                    state[(A, B)] = [-1, 0]
                    changed = True
        if changed or (reb[t] and t > 0 and p.get("refresh", False)):
            w = np.zeros(m)
            for (A, B) in pairs:
                sd_ = state[(A, B)][0]
                if sd_ != 0:
                    bt = BETA[(A, B)][t]
                    bt = float(np.clip(bt, 0.3, 2.0)) if np.isfinite(bt) else 1.0
                    w[col[A]] += sd_ * g_ / (1 + bt) / max(len(pairs), 1) * 2
                    w[col[B]] -= sd_ * g_ * bt / (1 + bt) / max(len(pairs), 1) * 2
            W[t] = w
    return W


def managed_beta(panel, syms, p):
    n, m = panel.n, len(syms)
    tv, cap, tn, vw = p.get("target_vol", 0.30), p.get("cap", 1.0), p.get("trend_n", 200), p.get("vol_win", 30)
    bpy = bars_per_year(panel.tf_min)
    reb = reb_mask(panel.ts, p.get("reb", 1), panel.tf_min)
    W = np.full((n, m), np.nan)
    cols = []
    for s in syms:
        a = panel[s]
        sg = rstd(logret(a.c), vw) * np.sqrt(bpy)
        tr = a.c > ema(a.c, tn)
        e = np.clip(tv / np.where(sg > EPS, sg, np.nan), 0.0, cap) * tr
        cols.append(np.nan_to_num(e) / m)
    Wm = np.column_stack(cols)
    W[reb] = Wm[reb]
    return W


EVENT = {
    "donchian_trend": donchian_trend, "breakout_retest": breakout_retest, "ema_pullback": ema_pullback,
    "keltner_burst": keltner_burst, "trend_tstat": trend_tstat, "ha_trend": ha_trend,
    "squeeze_release": squeeze_release, "compression_break": compression_break, "vol_expansion_break": vol_expansion_break,
    "displacement_hold": displacement_hold, "choch_retest": choch_retest, "bos_continuation": bos_continuation,
    "fvg_retrace": fvg_retrace, "order_block_retest": order_block_retest, "range_sweep_reversal": range_sweep_reversal,
    "zscore_fade": zscore_fade, "rsi_snap": rsi_snap, "exhaustion_fade": exhaustion_fade, "calendar_window": calendar_window,
    "funding_fade": funding_fade, "flow_drift": flow_drift, "flow_divergence": flow_divergence,
    "absorption_reversal": absorption_reversal, "lead_lag": lead_lag,
}
WEIGHTS = {"xs_factor": xs_factor, "tsmom_vt": tsmom_vt, "pairs_spread": pairs_spread, "managed_beta": managed_beta}
