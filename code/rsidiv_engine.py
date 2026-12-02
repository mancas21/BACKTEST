#!/usr/bin/env python
"""rsidiv_engine.py — faithful port of "RSI Divergence: Out-of-Sample
Optimizer [LuxAlgo]" (Pine v6, CC BY-NC-SA 4.0, (c) LuxAlgo), audited-fixes
version (min_trades_opt gate, exit-period attribution, shared score_is()).

Source of truth is the script's own semantics, NOT ta.rsi():
  - RSI: the script's private RMA seeds with the FIRST change value
    (na(prev_up) ? up_val : alpha*up_val + (1-alpha)*prev_up), so the parity
    reference is ewm(alpha=1/len, adjust=False), not ta.rsi's SMA seed.
    Both-RMAs-zero edge case holds the prior RSI (default 50), where ta.rsi
    would return 100 (the script's own disclosed limitation).
  - Pivots on the RSI history: candidate at index `right` of the
    latest-first deque (cap left+right+2), STRICT inequality (any other
    value <= (low pivot) / >= (high pivot) the candidate kills the pivot).
  - Regular divergence: bull = RSI higher-low + price lower-low within
    max_div_bars of the previous confirmed pivot low; signal fires on the
    bar that CONFIRMS the pivot (right bars after the extremum).
  - Trades: entry at the confirming bar's CLOSE (zero latency — the
    script's disclosed limitation, declared in metrics.fill_model);
    per-bar exit order SL -> TP -> opposite signal at close; a bar that
    exited cannot re-enter the same bar; exits are attributed to the
    EXIT bar's period (in_is ? 1 : in_oos ? 2 : 3), so the Dec-31 gap
    between is_end and oos_start buckets as Forward exactly as Pine does.
  - Walk-forward: every bar the best length is re-scored with the shared,
    min-trades-gated score_is() ("Net Profit" only in this port — the
    script's default; other metrics REFUSED, never silently different);
    best_is_length freezes at the last bar with time <= is_end and is
    copied to OOS and Forward (auto mode).
  - P&L is ADDITIVE simple returns (exit-entry)/entry, not compounded.
  - Costs: cost_mode=repo charges 11 bps round trip (fee 5 + slip 0.5 per
    side) as a per-trade return deduction; cost_mode=zero is the control.
    Funding is NOT charged (declared: funding_model, kline-only pack).
  - Headline artifact metrics are NET of costs on the chosen length's
    OOS+Forward book; the Pine dashboard's own GROSS per-period stats are
    carried alongside as is_*/oos_*/fwd_* diagnostics.

Audit: code/_rsidiv_audit.py — known answers on synthetic data, ALL PASS
before any real-data artifact.
"""
from __future__ import annotations

import math
import os
from datetime import datetime, timezone

import numpy as np

REPO = (5.0, 0.5)
ZERO = (0.0, 0.0)
COSTS = {"repo": REPO, "zero": ZERO}
ATR_LEN = 14


def _iso_ms(s: str) -> int:
    d = datetime.fromisoformat(str(s)).replace(tzinfo=timezone.utc)
    return int(d.timestamp() * 1000)


def _rd(v, nd=4):
    if v is None:
        return None
    try:
        v = float(v)
    except (TypeError, ValueError):
        return None
    if not math.isfinite(v):
        return None
    return round(v, nd)


class Pivot:
    __slots__ = ("bar", "price", "rsi")

    def __init__(self, bar=None, price=None, rsi=None):
        self.bar = bar
        self.price = price
        self.rsi = rsi


class SimState:
    """One simulated RSI length: the Pine type, field for field."""

    def __init__(self, length, hist_cap):
        self.length = length
        self.prev_up = None
        self.prev_down = None
        self.rsi = None
        self.rsi_hist = []
        self.low_hist = []
        self.high_hist = []
        self.bar_hist = []
        self.hist_cap = hist_cap
        self.last_ph = Pivot()
        self.last_pl = Pivot()
        self.current_bull_start = Pivot()
        self.current_bear_start = Pivot()
        self.div_bull = False
        self.div_bear = False
        self.pos = 0
        self.entry_price = None
        self.sl = None
        self.tp = None
        self.entry_t = None
        self.mae = 0.0
        for pfx in ("is", "oos", "fwd"):
            setattr(self, pfx + "_profit", 0.0)
            setattr(self, pfx + "_gross_profit", 0.0)
            setattr(self, pfx + "_gross_loss", 0.0)
            setattr(self, pfx + "_trades", 0)
            setattr(self, pfx + "_wins", 0)
            setattr(self, pfx + "_peak", 1.0)
            setattr(self, pfx + "_dd", 0.0)
            setattr(self, pfx + "_profit_sq", 0.0)
            setattr(self, pfx + "_runs", 0)
            setattr(self, pfx + "_last_sign", 0)

    def rma_step(self, up_val, down_val):
        a = 1.0 / self.length
        self.prev_up = up_val if self.prev_up is None else \
            a * up_val + (1 - a) * self.prev_up
        self.prev_down = down_val if self.prev_down is None else \
            a * down_val + (1 - a) * self.prev_down
        if self.prev_down == 0:
            if self.prev_up == 0:
                self.rsi = 50.0 if self.rsi is None else self.rsi
            else:
                self.rsi = 100.0
        else:
            self.rsi = 100.0 - 100.0 / (1.0 + self.prev_up / self.prev_down)

    def hist_push(self, rsi, low, high, bar):
        self.rsi_hist.insert(0, rsi)
        self.low_hist.insert(0, low)
        self.high_hist.insert(0, high)
        self.bar_hist.insert(0, bar)
        if len(self.rsi_hist) > self.hist_cap:
            self.rsi_hist.pop()
            self.low_hist.pop()
            self.high_hist.pop()
            self.bar_hist.pop()

    def check_pivots(self, left, right, max_bars):
        self.div_bull = False
        self.div_bear = False
        if len(self.rsi_hist) < left + right + 1:
            return
        # Pivot Low: the candidate must be strictly BELOW every other value
        rsi_cand = self.rsi_hist[right]
        is_pl = all(self.rsi_hist[i] > rsi_cand
                    for i in range(left + right + 1) if i != right)
        if is_pl:
            price_cand = self.low_hist[right]
            p_bar = self.bar_hist[right]
            lp = self.last_pl
            if lp.price is not None:
                if (rsi_cand > lp.rsi and price_cand < lp.price
                        and (p_bar - lp.bar) <= max_bars):
                    self.div_bull = True
                    self.current_bull_start = Pivot(lp.bar, lp.price, lp.rsi)
            self.last_pl = Pivot(p_bar, price_cand, rsi_cand)
        # Pivot High: strictly ABOVE every other value
        is_ph = all(self.rsi_hist[i] < rsi_cand
                    for i in range(left + right + 1) if i != right)
        if is_ph:
            price_cand = self.high_hist[right]
            p_bar = self.bar_hist[right]
            hp = self.last_ph
            if hp.price is not None:
                if (rsi_cand < hp.rsi and price_cand > hp.price
                        and (p_bar - hp.bar) <= max_bars):
                    self.div_bear = True
                    self.current_bear_start = Pivot(hp.bar, hp.price, hp.rsi)
            self.last_ph = Pivot(p_bar, price_cand, rsi_cand)

    def record_trade(self, profit, period):
        pfx = ("is", "oos", "fwd")[period - 1]
        sign = 1 if profit > 0 else -1
        n = getattr(self, pfx + "_trades")
        last = getattr(self, pfx + "_last_sign")
        if n > 0 and last != 0 and last != sign:
            setattr(self, pfx + "_runs", getattr(self, pfx + "_runs") + 1)
        if n == 0:
            setattr(self, pfx + "_runs", 1)
        setattr(self, pfx + "_last_sign", sign)
        setattr(self, pfx + "_profit_sq",
                getattr(self, pfx + "_profit_sq") + profit * profit)
        setattr(self, pfx + "_trades", n + 1)
        if profit > 0:
            setattr(self, pfx + "_wins", getattr(self, pfx + "_wins") + 1)
            setattr(self, pfx + "_gross_profit",
                    getattr(self, pfx + "_gross_profit") + profit)
        else:
            setattr(self, pfx + "_gross_loss",
                    getattr(self, pfx + "_gross_loss") + abs(profit))
        setattr(self, pfx + "_profit", getattr(self, pfx + "_profit") + profit)
        eq = 1.0 + getattr(self, pfx + "_profit")
        peak = getattr(self, pfx + "_peak")
        if eq > peak:
            peak = eq
            setattr(self, pfx + "_peak", eq)
        dd = (peak - eq) / max(peak, 1e-6)
        if dd > getattr(self, pfx + "_dd"):
            setattr(self, pfx + "_dd", dd)

    def score_is(self, metric, min_trades):
        if metric == "Net Profit":
            return self.is_profit if self.is_trades >= min_trades else -999.0
        raise ValueError(f"rsidiv: opt_metric {metric!r} not ported "
                         "(this port optimizes 'Net Profit' only)")


def wilder_atr(high, low, close, length=ATR_LEN):
    """Pine ta.atr: RMA of true range, seeded with the SMA of the first
    `length` TRs (na before that)."""
    n = len(close)
    tr = np.empty(n)
    tr[0] = high[0] - low[0]
    for i in range(1, n):
        tr[i] = max(high[i] - low[i],
                    abs(high[i] - close[i - 1]),
                    abs(low[i] - close[i - 1]))
    atr = np.full(n, np.nan)
    if n < length:
        return atr
    atr[length - 1] = float(np.mean(tr[:length]))
    a = 1.0 / length
    for i in range(length, n):
        atr[i] = a * tr[i] + (1 - a) * atr[i - 1]
    return atr


def simulate(t, o, h, l, c, params):
    """Bar-by-bar port of the script's Core Logic. Returns the per-length
    SimStates, the chosen length, the frozen best IS length and every
    trade of every length (for the chosen-length book assembly)."""
    p = params
    left, right = int(p["pivot_left"]), int(p["pivot_right"])
    max_div = int(p["max_div_bars"])
    sl_m, tp_m = float(p["sl_mult"]), float(p["tp_mult"])
    opp_exit = bool(p["opp_exit"])
    opt_metric = str(p["opt_metric"])
    min_trades_opt = int(p["min_trades_opt"])
    is_start, is_end = p["_is_start_ms"], p["_is_end_ms"]
    oos_start, oos_end = p["_oos_start_ms"], p["_oos_end_ms"]

    atr = wilder_atr(h, l, c)
    n = len(c)
    sims = [SimState(length, left + right + 2)
            for length in range(int(p["min_len"]), int(p["max_len"]) + 1,
                                int(p["step_len"]))]

    best_is_length = None
    chosen_oos_length = None
    all_trades = {}

    for i in range(n):
        ti = int(t[i])
        ci, hi, li = c[i], h[i], l[i]
        change = ci - (c[i - 1] if i > 0 else ci)
        up_val = max(0.0, change)
        down_val = max(0.0, -change)
        in_is = is_start <= ti <= is_end
        in_oos = oos_start <= ti <= oos_end
        in_fwd = ti > oos_end
        atr_val = atr[i]
        exit_period = 1 if in_is else (2 if in_oos else 3)

        for sim in sims:
            sim.rma_step(up_val, down_val)
            sim.hist_push(sim.rsi, li, hi, i)
            sim.check_pivots(left, right, max_div)

            exited = False
            if sim.pos == 1:
                sim.mae = max(sim.mae, (sim.entry_price - li) / sim.entry_price)
                if li <= sim.sl:
                    profit = (sim.sl - sim.entry_price) / sim.entry_price
                    sim.record_trade(profit, exit_period)
                    all_trades.setdefault(sim.length, []).append(
                        dict(entry_t=sim.entry_t, exit_t=ti, side=1,
                             gross=profit, period=exit_period,
                             reason="sl", mae=sim.mae))
                    sim.pos = 0
                    exited = True
                elif hi >= sim.tp:
                    profit = (sim.tp - sim.entry_price) / sim.entry_price
                    sim.record_trade(profit, exit_period)
                    all_trades.setdefault(sim.length, []).append(
                        dict(entry_t=sim.entry_t, exit_t=ti, side=1,
                             gross=profit, period=exit_period,
                             reason="tp", mae=sim.mae))
                    sim.pos = 0
                    exited = True
                elif opp_exit and sim.div_bear:
                    profit = (ci - sim.entry_price) / sim.entry_price
                    sim.record_trade(profit, exit_period)
                    all_trades.setdefault(sim.length, []).append(
                        dict(entry_t=sim.entry_t, exit_t=ti, side=1,
                             gross=profit, period=exit_period,
                             reason="opp", mae=sim.mae))
                    sim.pos = 0
                    exited = True
            elif sim.pos == -1:
                sim.mae = max(sim.mae, (hi - sim.entry_price) / sim.entry_price)
                if hi >= sim.sl:
                    profit = (sim.entry_price - sim.sl) / sim.entry_price
                    sim.record_trade(profit, exit_period)
                    all_trades.setdefault(sim.length, []).append(
                        dict(entry_t=sim.entry_t, exit_t=ti, side=-1,
                             gross=profit, period=exit_period,
                             reason="sl", mae=sim.mae))
                    sim.pos = 0
                    exited = True
                elif li <= sim.tp:
                    profit = (sim.entry_price - sim.tp) / sim.entry_price
                    sim.record_trade(profit, exit_period)
                    all_trades.setdefault(sim.length, []).append(
                        dict(entry_t=sim.entry_t, exit_t=ti, side=-1,
                             gross=profit, period=exit_period,
                             reason="tp", mae=sim.mae))
                    sim.pos = 0
                    exited = True
                elif opp_exit and sim.div_bull:
                    profit = (sim.entry_price - ci) / sim.entry_price
                    sim.record_trade(profit, exit_period)
                    all_trades.setdefault(sim.length, []).append(
                        dict(entry_t=sim.entry_t, exit_t=ti, side=-1,
                             gross=profit, period=exit_period,
                             reason="opp", mae=sim.mae))
                    sim.pos = 0
                    exited = True

            if sim.pos == 0 and not exited:
                if in_is or in_oos or in_fwd:
                    if sim.div_bull and atr_val == atr_val:
                        sim.pos = 1
                        sim.entry_price = ci
                        sim.sl = ci - atr_val * sl_m
                        sim.tp = ci + atr_val * tp_m
                        sim.entry_t = ti
                        sim.mae = (sim.entry_price - li) / sim.entry_price
                    elif sim.div_bear and atr_val == atr_val:
                        sim.pos = -1
                        sim.entry_price = ci
                        sim.sl = ci + atr_val * sl_m
                        sim.tp = ci - atr_val * tp_m
                        sim.entry_t = ti
                        sim.mae = (hi - sim.entry_price) / sim.entry_price

        # walk-forward best (every bar, shared score_is, Pine tie-breaks)
        current_best = None
        best_val = -999999.0
        best_np = -999999.0
        best_tr = -1
        for sim in sims:
            val = sim.score_is(opt_metric, min_trades_opt)
            if current_best is None or val > best_val:
                upd = True
            elif val == best_val:
                if sim.is_profit > best_np:
                    upd = True
                elif sim.is_profit == best_np and sim.is_trades > best_tr:
                    upd = True
                else:
                    upd = False
            else:
                upd = False
            if upd:
                best_val = val
                current_best = sim.length
                best_np = sim.is_profit
                best_tr = sim.is_trades
        if ti <= is_end or best_is_length is None:
            best_is_length = current_best

    if best_is_length is None:
        raise ValueError("rsidiv: no bar with time <= is_end; "
                         "best_is_length never froze")
    if bool(p["use_auto_oos"]):
        chosen = best_is_length
    else:
        manual = int(p["manual_oos"])
        chosen = None
        min_diff = None
        for sim in sims:
            diff = abs(sim.length - manual)
            if min_diff is None or diff < min_diff:
                min_diff = diff
                chosen = sim.length
    return {"sims": sims, "best_is_length": best_is_length,
            "chosen_oos_length": chosen, "trades": all_trades,
            "atr": atr}


def _pf(rets):
    wins = sum(x for x in rets if x > 0)
    losses = -sum(x for x in rets if x <= 0)
    if losses == 0:
        return None if not rets or wins == 0 else 999.0
    return wins / losses


def _dd_pct(rets):
    eq, peak, dd = 1.0, 1.0, 0.0
    for x in rets:
        eq += x
        if eq > peak:
            peak = eq
        d = (peak - eq) / max(peak, 1e-6)
        if d > dd:
            dd = d
    return dd * 100.0


def parse_params(raw):
    p = dict(raw or {})
    p.pop("tf", None)
    out = {}
    out["_cost_mode"] = str(p.pop("cost_mode", "repo"))
    if out["_cost_mode"] not in COSTS:
        raise ValueError(f"rsidiv: unknown cost_mode {out['_cost_mode']!r} "
                         "(repo | zero)")
    for k, dflt in (("is_start", "2024-01-03"), ("is_end", "2024-12-31"),
                    ("oos_start", "2025-01-01"), ("oos_end", "2025-12-31")):
        v = str(p.pop(k, dflt))
        out["_" + k + "_ms"] = _iso_ms(v if len(v) > 10 else v + "T00:00:00")
    for k, dflt, typ in (("min_len", 2, int), ("max_len", 50, int),
                         ("step_len", 1, int), ("min_trades_opt", 15, int),
                         ("pivot_left", 5, int), ("pivot_right", 2, int),
                         ("max_div_bars", 60, int)):
        out[k] = typ(p.pop(k, dflt))
    for k, dflt, typ in (("sl_mult", 1.5, float), ("tp_mult", 2.0, float)):
        out[k] = typ(p.pop(k, dflt))
    out["opp_exit"] = bool(p.pop("opp_exit", True))
    out["use_auto_oos"] = bool(p.pop("use_auto_oos", True))
    out["manual_oos"] = int(p.pop("manual_oos", 14))
    out["opt_metric"] = str(p.pop("opt_metric", "Net Profit"))
    if out["opt_metric"] != "Net Profit":
        raise ValueError("rsidiv: opt_metric must be 'Net Profit' in this port")
    if p:
        raise ValueError(f"unknown rsidiv params: {sorted(p)}")
    return out


def run_symbol(paths, params):
    p = parse_params(params)
    cost_mode = p["_cost_mode"]

    t, o, h, l, c = [], [], [], [], []
    with open(paths[0]) as f:
        f.readline()
        for line in f:
            a = line.split(",")
            if len(a) < 6:
                continue
            try:
                t.append(int(a[0]))
                o.append(float(a[1]))
                h.append(float(a[2]))
                l.append(float(a[3]))
                c.append(float(a[4]))
            except ValueError:
                continue
    t = np.array(t, np.int64)
    o = np.array(o)
    h = np.array(h)
    l = np.array(l)
    c = np.array(c)
    n = len(c)
    if n < 500:
        raise ValueError(f"rsidiv: only {n} bars in {paths[0]}")

    fee, slip = COSTS[cost_mode]
    cost_rt = (fee + slip) * 2.0 / 1e4
    symbol = os.path.basename(paths[0]).split("_")[0].upper()

    out = simulate(t, o, h, l, c, p)
    sims = {s.length: s for s in out["sims"]}
    chosen = out["chosen_oos_length"]
    best_is = out["best_is_length"]
    bs_is, bs_oos = sims[best_is], sims[chosen]

    raw = [tr for tr in out["trades"].get(chosen, [])
           if tr["period"] in (2, 3)]
    raw.sort(key=lambda x: (x["exit_t"], x["entry_t"]))
    rows = []
    for tr in raw:
        rows.append(dict(
            entry_time=datetime.fromtimestamp(tr["entry_t"] / 1000,
                                              timezone.utc).isoformat(),
            exit_time=datetime.fromtimestamp(tr["exit_t"] / 1000,
                                             timezone.utc).isoformat(),
            symbol=symbol,
            side=tr["side"],
            gross_ret=_rd(tr["gross"], 8),
            cost_ret=_rd(cost_rt, 8),
            funding_ret=0.0,
            mae=_rd(max(tr["mae"], 0.0), 8),
            exit_reason=tr["reason"]))

    def _book(sel):
        g = [tr["gross"] for tr in sel]
        net = [x - cost_rt for x in g]
        return g, net

    oos_sel = [tr for tr in raw if tr["period"] == 2]
    fwd_sel = [tr for tr in raw if tr["period"] == 3]
    g_all, net_all = _book(raw)
    _, net_oos = _book(oos_sel)
    _, net_fwd = _book(fwd_sel)
    n_tr = len(net_all)
    total = sum(net_all)
    srt = sorted(net_all, reverse=True)
    best5 = sum(x for x in srt[:5] if x > 0)
    conc_share = 100.0 * best5 / total if total > 0 else None
    conc_without = 100.0 * (total - best5) / total if total > 0 else None

    k = max(1, n_tr // 3)
    thirds = [sum(net_all[i * k:(i + 1) * k if i < 2 else n_tr])
              for i in range(3)]

    import quant_metrics as qm
    if n_tr >= 5:
        boot = qm.block_bootstrap(net_all, draws=6000, seed=20261027)
        boot_ci_lo = _rd(boot.get("ci_lo"))
        boot_ci_hi = _rd(boot.get("ci_hi"))
    else:
        boot_ci_lo = boot_ci_hi = None

    bh = (c[-1] / c[0] - 1.0) * 100.0

    def _pine_stats(sim, pfx):
        trades = getattr(sim, pfx + "_trades")
        gp = getattr(sim, pfx + "_gross_profit")
        gl = getattr(sim, pfx + "_gross_loss")
        pf = None if trades == 0 else (999.0 if gl == 0 and gp > 0 else
                                       (0.0 if gl == 0 else gp / gl))
        return dict(
            trades=trades,
            profit_pct=_rd(getattr(sim, pfx + "_profit") * 100.0),
            win_rate=_rd(100.0 * getattr(sim, pfx + "_wins") / trades)
            if trades else None,
            pf=_rd(pf) if pf is not None and pf < 998 else pf,
            dd_pct=_rd(getattr(sim, pfx + "_dd") * 100.0))

    is_st, oos_st, fwd_st = (_pine_stats(bs_is, "is"),
                             _pine_stats(bs_oos, "oos"),
                             _pine_stats(bs_oos, "fwd"))

    tables = [dict(kind="trades_v2", rows=rows)]
    wf_rows = []
    for s in out["sims"]:
        st = _pine_stats(s, "is")
        so = _pine_stats(s, "oos")
        sf = _pine_stats(s, "fwd")
        wf_rows.append(dict(
            length=s.length, is_trades=st["trades"],
            eligible=bool(st["trades"] >= int(p["min_trades_opt"])),
            is_profit_pct=st["profit_pct"], is_pf=st["pf"],
            is_dd_pct=st["dd_pct"], oos_trades=so["trades"],
            oos_profit_pct=so["profit_pct"], fwd_trades=sf["trades"],
            fwd_profit_pct=sf["profit_pct"]))
    tables.append(dict(kind="walkforward", rows=wf_rows))
    for per, sel in (("oos", oos_sel), ("fwd", fwd_sel)):
        tables.append(dict(
            kind="period_summary", period=per,
            trades=len(sel),
            gross_profit_pct=_rd(sum(tr["gross"] for tr in sel
                                     if tr["gross"] > 0) * 100.0),
            gross_loss_pct=_rd(-sum(tr["gross"] for tr in sel
                                    if tr["gross"] <= 0) * 100.0)))

    m = dict(
        cost_mode=cost_mode,
        opt_metric=p["opt_metric"],
        optimization_basis="gross IS net-profit (Pine parity, cost-blind "
                           "optimizer); headline metrics are net of costs",
        best_is_length=int(best_is),
        chosen_oos_length=int(chosen),
        use_auto_oos=bool(p["use_auto_oos"]),
        min_trades_opt=int(p["min_trades_opt"]),
        bars=int(n),
        first_bar_utc=datetime.fromtimestamp(int(t[0]) / 1000,
                                             timezone.utc).isoformat(),
        last_bar_utc=datetime.fromtimestamp(int(t[-1]) / 1000,
                                            timezone.utc).isoformat(),
        is_start=datetime.fromtimestamp(p["_is_start_ms"] / 1000,
                                        timezone.utc).isoformat(),
        is_end=datetime.fromtimestamp(p["_is_end_ms"] / 1000,
                                      timezone.utc).isoformat(),
        oos_start=datetime.fromtimestamp(p["_oos_start_ms"] / 1000,
                                         timezone.utc).isoformat(),
        oos_end=datetime.fromtimestamp(p["_oos_end_ms"] / 1000,
                                       timezone.utc).isoformat(),
        n_trades=n_tr,
        return_pct=_rd(total * 100.0),
        profit_factor=_rd(_pf(net_all)),
        win_rate=_rd(100.0 * sum(1 for x in net_all if x > 0) / n_tr)
        if n_tr else None,
        expectancy=_rd(total / n_tr) if n_tr else None,
        max_dd_pct=_rd(_dd_pct(net_all)),
        n_periods_green=int(sum(1 for x in thirds if x > 0)),
        period1_pct=_rd(thirds[0] * 100.0),
        period2_pct=_rd(thirds[1] * 100.0),
        period3_pct=_rd(thirds[2] * 100.0),
        oos_trades=len(net_oos),
        oos_return_pct=_rd(sum(net_oos) * 100.0),
        oos_profit_factor=_rd(_pf(net_oos)),
        fwd_trades=len(net_fwd),
        fwd_return_pct=_rd(sum(net_fwd) * 100.0),
        fwd_profit_factor=_rd(_pf(net_fwd)),
        best5_share_pct=_rd(conc_share),
        net_without_top5_pct=_rd(conc_without),
        boot_ci_lo=boot_ci_lo,
        boot_ci_hi=boot_ci_hi,
        boot_draws=6000,
        bh_return_pct=_rd(bh),
        beats_bh=bool(total * 100.0 > bh),
        cost_bp_roundtrip=_rd((fee + slip) * 2.0, 2),
        fee_bps_per_side=_rd(fee, 2),
        slippage_bps_per_side=_rd(slip, 2),
        funding_model="none (declared, kline-only pack)",
        fill_model="signal_close_zero_latency (declared Pine limitation)",
        accounting="additive simple returns, not compounded (declared)",
        is_=is_st, oos_=oos_st, fwd_=fwd_st,
        flag="OK" if n_tr >= 30 else "INSUFFICIENT_SAMPLE",
    )
    return {"metrics": m, "tables": tables}


if __name__ == "__main__":
    print(__doc__)
