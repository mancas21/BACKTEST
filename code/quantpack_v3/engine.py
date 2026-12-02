"""engine.py - event engine (single-position-per-symbol, stop-first, gap-through, funding at settlement instants)
and weights engine (target weights, bands, turnover costs, funding).

Execution contract (house rules of the repo, kept verbatim):
  * signals are decided on CLOSED bars (index t); fills happen at the NEXT open (t+1)
  * stop-first on same-bar ties; gap-through fills at the open; stop orders pay extra slippage
  * funding is charged at each symbol's own settlement instants, for every settlement s with ts[entry] < s <= ts[exit_bar]
  * no stopless entries; an entry is refused if the stop is on the wrong side of the fill
  * PF / expectancy are computed on per-trade returns on notional at fixed size (not on compounded equity)
"""
from __future__ import annotations
from dataclasses import dataclass
import numpy as np
import pandas as pd

DAY_MS = 86_400_000


@dataclass
class Costs:
    fee_bps: float = 5.0         # per side
    slip_bps: float = 0.5        # per side
    stop_slip_bps: float = 2.0   # extra on stop-market exits (event slippage widening)

    @property
    def rt_bps(self):
        return 2 * (self.fee_bps + self.slip_bps)

    @staticmethod
    def for_rt(rt_bps, slip_bps=0.5, stop_slip_bps=2.0):
        return Costs(fee_bps=max(rt_bps / 2.0 - slip_bps, 0.0), slip_bps=slip_bps, stop_slip_bps=stop_slip_bps)


# =============================================================================== event engine
def simulate_symbol(a, sig, ex, costs: Costs, warm=0):
    """Run one symbol. `ex` keys: max_hold, min_hold, trail_atr, trail_atr_n, target_r, cooldown, min_risk_bps, max_cost_R.
    Returns list of trade dicts (each with a per-bar MTM path `cum` in fraction of entry notional, net of costs/funding)."""
    o, h, l, c, ts = a.o, a.h, a.l, a.c, a.ts
    n = len(c)
    fee = costs.fee_bps / 1e4
    slip = costs.slip_bps / 1e4
    sslip = costs.stop_slip_bps / 1e4
    rt_bps = costs.rt_bps
    max_hold = int(ex.get("max_hold") or 0)
    min_hold = int(ex.get("min_hold") or 0)
    trail = ex.get("trail_atr")
    trail_n = int(ex.get("trail_atr_n", 14))
    target_r = ex.get("target_r")
    cool = int(ex.get("cooldown", 0))
    min_risk_bps = float(ex.get("min_risk_bps", 15.0))
    max_cost_R = ex.get("max_cost_R", 0.25)
    atr_tr = a.atr(trail_n)
    fund = a.fund_open
    L, S = sig.long, sig.short
    slL, slS = sig.sl_long, sig.sl_short
    xL = sig.exit_long if sig.exit_long is not None else np.zeros(n, bool)
    xS = sig.exit_short if sig.exit_short is not None else np.zeros(n, bool)
    tpL = sig.tp_long
    tpS = sig.tp_short
    trades = []
    t = max(warm, 1)
    cool_until = -1
    while t < n - 1:
        if t < cool_until or not (L[t] ^ S[t]):
            t += 1
            continue
        side = 1 if L[t] else -1
        e = t + 1
        if np.isnan(o[e]) or np.isnan(h[e]) or np.isnan(l[e]) or np.isnan(c[e]) or np.isnan(c[t]):
            t += 1
            continue
        stop = slL[t] if side == 1 else slS[t]
        if not np.isfinite(stop):
            t += 1
            continue
        ep = o[e] * (1 + side * slip)
        risk = (ep - stop) * side
        risk_frac = risk / ep
        if risk <= 0 or risk_frac * 1e4 < min_risk_bps:
            t += 1
            continue
        cost_R = (rt_bps / 1e4) / risk_frac
        if max_cost_R is not None and cost_R > max_cost_R:
            t += 1
            continue
        tp = np.nan
        if side == 1 and tpL is not None and np.isfinite(tpL[t]) and tpL[t] > ep:
            tp = tpL[t]
        elif side == -1 and tpS is not None and np.isfinite(tpS[t]) and tpS[t] < ep:
            tp = tpS[t]
        elif target_r:
            tp = ep + side * target_r * risk
        atr0 = atr_tr[t] if np.isfinite(atr_tr[t]) else risk / max(ex.get("stop_atr_hint", 2.0), 1e-9)
        stop_px = stop
        ext = ep
        xb, xp, reason, stop_exit = None, None, None, False
        cum = []
        fsum = 0.0
        j = e
        worst = ep
        best = ep
        while j < n:
            if np.isnan(o[j]) or np.isnan(h[j]) or np.isnan(l[j]) or np.isnan(c[j]):
                # data hole: close at the last valid close
                xb, xp, reason = j - 1, c[j - 1], "data"
                break
            if j > e:
                fsum += fund[j]
            # gap-through at open
            if j > e:
                if side == 1 and o[j] <= stop_px:
                    xb, xp, reason, stop_exit = j, o[j], "stop_gap", True
                elif side == -1 and o[j] >= stop_px:
                    xb, xp, reason, stop_exit = j, o[j], "stop_gap", True
                elif np.isfinite(tp) and ((side == 1 and o[j] >= tp) or (side == -1 and o[j] <= tp)):
                    xb, xp, reason = j, o[j], "tp_gap"
            if xb is None:
                s_hit = (l[j] <= stop_px) if side == 1 else (h[j] >= stop_px)
                t_hit = np.isfinite(tp) and ((h[j] >= tp) if side == 1 else (l[j] <= tp))
                if s_hit:
                    xb, xp, reason, stop_exit = j, stop_px, "stop", True
                elif t_hit:
                    xb, xp, reason = j, tp, "tp"
            if xb is not None:
                # excursions include the exit bar
                worst = min(worst, l[j]) if side == 1 else max(worst, h[j])
                best = max(best, h[j]) if side == 1 else min(best, l[j])
                break
            worst = min(worst, l[j]) if side == 1 else max(worst, h[j])
            best = max(best, h[j]) if side == 1 else min(best, l[j])
            # close-of-bar bookkeeping (effective from the next bar)
            if trail:
                if side == 1:
                    ext = max(ext, h[j])
                    stop_px = max(stop_px, ext - trail * atr0)
                else:
                    ext = min(ext, l[j])
                    stop_px = min(stop_px, ext + trail * atr0)
            held = j - e + 1
            do_exit = (max_hold and held >= max_hold) or (held >= min_hold and (xL[j] if side == 1 else xS[j]))
            cum.append(side * (c[j] / ep - 1.0) - fee - side * fsum)
            if do_exit:
                reason = "time" if (max_hold and held >= max_hold) else "signal"
                if j + 1 < n and not np.isnan(o[j + 1]):
                    xb, xp = j + 1, o[j + 1]
                else:
                    xb, xp, reason = j, c[j], "eod"
                    cum.pop()  # will be re-appended below with exit costs
                    xb = j
                # funding settlement exactly at the exit open is charged to the position (conservative)
                if xb == j + 1:
                    fsum += fund[xb]
                break
            j += 1
        if xb is None:  # ran off the end of data: mark out at last close
            xb, xp, reason = n - 1, c[n - 1], "eod"
            if cum:
                cum.pop()
        if reason == "data":
            exit_px_eff = xp * (1 - side * slip)
            net = side * (exit_px_eff / ep - 1.0) - 2 * fee - side * fsum
            cum = cum[:-1] + [net] if cum else [net]
        else:
            exit_px_eff = xp * (1 - side * (sslip + slip if stop_exit else slip))
            net = side * (exit_px_eff / ep - 1.0) - 2 * fee - side * fsum
            # path: bars e..xb. cum has entries for bars e..(xb-1) when exit at next open, else e..xb-1
            expected_len = xb - e + 1
            while len(cum) < expected_len - 1:
                cum.append(cum[-1] if cum else -fee)
            cum = cum[: expected_len - 1] + [net]
        cum = np.asarray(cum, float)
        mid_ret = side * (xp / o[e] - 1.0)
        cost_frac = (2 * fee + slip * 2 + (sslip if stop_exit else 0.0))
        mae = max(0.0, side * (ep - worst) / ep)
        mfe = max(0.0, side * (best - ep) / ep)
        trades.append(dict(sym=a.sym, side=side, sig_bar=t, entry_bar=e, exit_bar=xb, entry_ts=int(ts[e]),
                           exit_ts=int(ts[xb]) if xb < n else int(ts[-1]), entry_px=ep, exit_px=exit_px_eff,
                           risk_frac=risk_frac, ret=float(net), mid_ret=float(mid_ret), fund=float(side * fsum),
                           cost=float(cost_frac), mae=float(mae), mfe=float(mfe), reason=reason,
                           hold=int(xb - e + 1), cum=cum))
        cool_until = xb + cool
        t = max(xb, t + 1)
    return trades


def run_event_symbols(panel, syms, sig_fn, ex, costs, warm=0):
    """sig_fn(asset)->Sig. Returns trades list pooled over symbols."""
    out = []
    for s in syms:
        a = panel[s]
        sig = sig_fn(a)
        out += simulate_symbol(a, sig, ex, costs, warm=warm)
    return out


def portfolio(trades, n, ts, sizing, syms, init=1.0):
    """Pooled sizing. sizing: risk_pct (equity fraction risked per trade), lev_cap (max notional/equity per trade),
    max_gross (sum of open notional / equity), max_heat (sum of open risk / equity).
    Equity is marked to market every bar. Returns dict(eq, pos (n x m exposure matrix), trades DataFrame)."""
    risk_pct = sizing.get("risk_pct", 0.0075)
    lev_cap = sizing.get("lev_cap", 3.0)
    max_gross = sizing.get("max_gross", 4.0)
    max_heat = sizing.get("max_heat", 0.04)
    col = {s: i for i, s in enumerate(syms)}
    order = sorted(range(len(trades)), key=lambda i: (trades[i]["entry_bar"], trades[i]["sym"]))
    by_entry = {}
    for i in order:
        by_entry.setdefault(trades[i]["entry_bar"], []).append(i)
    eq = np.full(n, np.nan)
    pos = np.zeros((n, len(syms)))
    real = init
    open_ = []  # (idx, N0 as fraction of equity-at-entry in absolute units)
    N0 = {}
    taken = {}
    if not trades:
        eq[:] = init
        return dict(eq=eq, pos=pos, df=pd.DataFrame())
    k0 = min(tr["entry_bar"] for tr in trades)
    k1 = max(tr["exit_bar"] for tr in trades)
    eq[:k0] = init
    prev_mtm = init
    for k in range(k0, min(k1, n - 1) + 1):
        # entries at bar k, sized on equity marked at k-1 close
        for i in by_entry.get(k, []):
            tr = trades[i]
            gross_open = sum(N0[j] for j in open_) / prev_mtm
            heat_open = sum(N0[j] * trades[j]["risk_frac"] for j in open_) / prev_mtm
            notional = min(risk_pct * prev_mtm / tr["risk_frac"], lev_cap * prev_mtm)
            room = max_gross - gross_open
            if room <= 1e-9 or heat_open + notional * tr["risk_frac"] / prev_mtm > max_heat + 1e-12:
                taken[i] = 0.0
                continue
            notional = min(notional, room * prev_mtm)
            N0[i] = notional
            taken[i] = notional / prev_mtm
            open_.append(i)
        mtm = real
        closing = []
        for i in open_:
            tr = trades[i]
            idx = k - tr["entry_bar"]
            if idx < len(tr["cum"]):
                mtm += N0[i] * tr["cum"][idx]
                pos[k, col[tr["sym"]]] += tr["side"] * N0[i] / prev_mtm
            if k >= tr["exit_bar"]:
                closing.append(i)
        for i in closing:
            real += N0[i] * trades[i]["cum"][-1]
            open_.remove(i)
        eq[k] = mtm
        prev_mtm = max(mtm, 1e-9)
    eq[min(k1, n - 1) + 1:] = real
    rows = []
    for i, tr in enumerate(trades):
        w = taken.get(i, 0.0)
        rows.append(dict(sym=tr["sym"], side=tr["side"], entry_bar=tr["entry_bar"], exit_bar=tr["exit_bar"],
                         entry_ts=tr["entry_ts"], exit_ts=tr["exit_ts"], ret=tr["ret"], mid_ret=tr["mid_ret"],
                         fund=tr["fund"], cost=tr["cost"], risk_frac=tr["risk_frac"], R=tr["ret"] / tr["risk_frac"],
                         mae=tr["mae"], mfe=tr["mfe"], mae_R=tr["mae"] / tr["risk_frac"], hold=tr["hold"],
                         reason=tr["reason"], w=w, pnl_eq=w * tr["ret"], pnl_abs=N0.get(i, 0.0) * tr["ret"]))
    return dict(eq=eq, pos=pos, df=pd.DataFrame(rows))


# =============================================================================== weights engine
def run_weights(panel, syms, W, costs: Costs, band=0.0, gross_cap=None, init=1.0):
    """W: (n, m) target weights decided at close t (NaN row => hold, no rebalance). Executed at the open of t+1.
    Returns per-bar net returns (open-to-open holding), equity, executed weights, turnover, and per-period returns."""
    n, m = W.shape
    ts = panel.ts
    O = np.column_stack([panel[s].o for s in syms])
    ret_oo = np.full((n, m), np.nan)
    ret_oo[:-1] = O[1:] / O[:-1] - 1.0
    F = np.column_stack([panel[s].fund_open for s in syms])
    side_cost = (costs.fee_bps + costs.slip_bps) / 1e4
    wx = np.zeros(m)  # executed weights drifting
    wpos = np.zeros((n, m))
    r = np.zeros(n)
    gross_pnl = np.zeros(n)
    turn = np.zeros(n)
    fund_pnl = np.zeros(n)
    costs_arr = np.zeros(n)
    reb_flag = np.zeros(n, dtype=bool)
    eq = np.empty(n)
    e = init
    for t in range(n):
        # weights held over [open t, open t+1) are those decided at close t-1
        if t >= 1:
            row = W[t - 1]
            if not np.all(np.isnan(row)):
                tgt = np.nan_to_num(row, nan=0.0)
                if gross_cap:
                    g = np.abs(tgt).sum()
                    if g > gross_cap:
                        tgt = tgt * gross_cap / g
                if band > 0:
                    keep = np.abs(tgt - wx) < band
                    # a position going to zero or flipping always trades
                    keep &= ~((tgt == 0) & (wx != 0))
                    keep &= ~(np.sign(tgt) * np.sign(wx) < 0)
                    tgt = np.where(keep, wx, tgt)
                tv = np.abs(tgt - wx).sum()
                turn[t] = tv
                costs_arr[t] = tv * side_cost
                reb_flag[t] = tv > 1e-12
                wx = tgt
        wpos[t] = wx
        rr = ret_oo[t]
        if np.isnan(rr).any():
            ok = ~np.isnan(rr)
            gp = float((wx[ok] * rr[ok]).sum())
            # asset NaN (not listed / halted): weight forced to zero next bar
            wx = np.where(ok, wx, 0.0)
        else:
            gp = float((wx * rr).sum())
        fp = -float((wx * F[min(t + 1, n - 1)]).sum()) if t + 1 < n else 0.0
        gross_pnl[t] = gp
        fund_pnl[t] = fp
        r[t] = gp + fp - costs_arr[t]
        # drift
        if np.isfinite(gp) and abs(1 + gp) > 1e-9:
            wx = np.where(np.isnan(rr), wx, wx * (1 + np.nan_to_num(rr)) / (1 + gp))
        e *= (1 + r[t])
        eq[t] = e
    return dict(r=r, eq=eq, w=wpos, turn=turn, gross=gross_pnl, fund=fund_pnl, cost=costs_arr, reb=reb_flag, ret_oo=ret_oo)


def to_daily(eq, ts):
    """Last equity of each UTC day -> daily returns (array) and day ids."""
    d = (np.asarray(ts) // DAY_MS).astype(np.int64)
    s = pd.Series(eq).groupby(d).last()
    ret = s.pct_change().dropna()
    return ret.to_numpy(), s.index.to_numpy()[1:]


def to_daily_returns_from_r(r, ts):
    d = (np.asarray(ts) // DAY_MS).astype(np.int64)
    s = pd.Series(np.log1p(np.asarray(r))).groupby(d).sum()
    return np.expm1(s.to_numpy()), s.index.to_numpy()
