"""test_backtest.py -- the proofs that backtest.py computes what it says.

    python test_backtest.py

Three kinds of proof, in order of strength:
  1. EQUIVALENCE  the fast simulator against a slow one written bar by bar,
                  on random data, random positions, random exits, random funding;
  2. KNOWN ANSWERS  hand-computed trades: fees, stop-first, gaps, funding sign,
                  one trade per episode, flip, time stop, end of data, sizing;
  3. INTEGRATION  real data from data/, the accounting identity, the cache.
"""
from __future__ import annotations

import time

import numpy as np

import backtest as bt
from strategies import STRATEGIES

H = 3_600_000
T0 = 1_600_000_000_000
PASSED = []


def ok(name, cond, detail=""):
    if not cond:
        raise AssertionError(f"FAIL {name} {detail}")
    PASSED.append(name)


def mk(o, h, l, c, symbol="TESTUSDT", tf="1h"):
    o, h, l, c = (np.array(x, dtype=np.float64) for x in (o, h, l, c))
    ts = T0 + H * np.arange(len(o))
    return bt.Bars(symbol, tf, None, ts, o, h, l, c, np.zeros(len(o)), 0)


# =============================================================================
# 1. the slow simulator: one loop over the bars, no shortcuts
# =============================================================================
def reference(b, plan, fee_bps=bt.FEE_BPS, slip_bps=bt.SLIP_BPS, funding=None, cash0=bt.CASH0, size=1.0,
             risk=None):
    o, h, l, c, ts = (x.tolist() for x in (b.open, b.high, b.low, b.close, b.ts))
    n = len(ts)
    pos = [1 if x > 0 else (-1 if x < 0 else 0) for x in plan["pos"]]
    stop, tgt, sd, td, mb = (plan.get("stop"), plan.get("target"), plan.get("stop_dist"),
                             plan.get("target_dist"), plan.get("max_bars"))
    at = lambda x, i: float(x[i]) if isinstance(x, np.ndarray) else float(x)   # noqa: E731
    rate = (fee_bps + slip_bps) / 1e4
    # every settlement belongs to the bar that contains it: at its open, or strictly inside it.
    # It is charged on that bar's open, the last price before the settlement.
    at_open, inside = {}, {}
    if funding is not None:
        for t, r in zip(funding[0].tolist(), np.diff(funding[1]).tolist()):
            i = int(np.searchsorted(b.ts, t, side="right")) - 1
            if i < 0:
                continue
            if t == b.ts[i]:
                at_open[t] = at_open.get(t, 0.0) + r * o[i]
            elif i < n - 1:
                inside[i] = inside.get(i, 0.0) + r * o[i]

    eq, trades, held, traded_ep = cash0, [], None, -1
    peak, mdd, ruined = cash0, 0.0, False

    def close(p, px, i, reason):
        nonlocal eq
        co = p["qty"] * px * rate
        pnl = p["side"] * p["qty"] * (px - p["fill"]) - p["ci"] - co + p["fund"]
        if eq + pnl <= 0.0:                          # liquidation at zero, no debt
            pnl = -eq
        eqb = eq
        eq += pnl
        trades.append(dict(eb=p["e"], xb=i, side=p["side"], entry=p["fill"], exit=px, qty=p["qty"],
                           pnl=pnl, eq_before=eqb, eq_after=eq, cost=p["ci"] + co, funding=p["fund"],
                           reason=reason))

    ep_prev = 0                                       # the episode bar i-1 belongs to
    for i in range(n):
        ep_now = ep_prev + (1 if i > 0 and pos[i] != pos[i - 1] else 0)
        if eq <= 0.0:
            ruined = True
            break
        # decided on the previous close: leave at this open
        if held is not None and i > 0 and pos[i - 1] != held["side"]:
            close(held, o[i], i, "signal")
            held = None
        # time stop: out at this open
        if held is not None and mb and i - held["e"] >= mb:
            close(held, o[i], i, "time")
            held = None
        # decided on the previous close: enter at this open, once per episode
        if held is None and i > 0 and pos[i - 1] != 0 and ep_prev != traded_ep:
            d, fill = pos[i - 1], o[i]
            if risk is not None and sd is not None:
                dist = abs(at(sd, i - 1))
                qty = min(eq * risk / dist, eq / fill) if dist > 0.0 else 0.0
            else:
                qty = eq * size / fill
            if qty > 0.0:
                sl = at(stop, i) if stop is not None else (fill - d * at(sd, i - 1) if sd is not None else None)
                tg = at(tgt, i) if tgt is not None else (fill + d * at(td, i - 1) if td is not None else None)
                held = dict(side=d, e=i, fill=fill, qty=qty, sl=sl, tg=tg, ci=qty * fill * rate, fund=0.0)
            traded_ep = ep_prev
        # funding at this bar's open: a position opened before this bar pays
        if held is not None and held["e"] < i and ts[i] in at_open:
            held["fund"] -= held["side"] * held["qty"] * at_open[ts[i]]
        # inside the bar: the stop first, then the target
        if held is not None:
            d = held["side"]
            sl = at(stop, i) if stop is not None else held["sl"]
            tg = at(tgt, i) if tgt is not None else held["tg"]
            sh = sl is not None and sl == sl and ((l[i] <= sl) if d > 0 else (h[i] >= sl))
            th = tg is not None and tg == tg and ((h[i] >= tg) if d > 0 else (l[i] <= tg))
            if sh:
                close(held, (min(o[i], sl) if d > 0 else max(o[i], sl)), i, "stop")
                held = None
            elif th:
                close(held, (max(o[i], tg) if d > 0 else min(o[i], tg)), i, "target")
                held = None
        # a settlement inside the bar is paid only by a position still open at the close
        if held is not None and i in inside:
            held["fund"] -= held["side"] * held["qty"] * inside[i]
        mark = eq + (held["side"] * held["qty"] * (c[i] - held["fill"]) if held is not None else 0.0)
        mark = max(mark, 0.0)                         # an account cannot be marked below zero
        peak = max(peak, mark)
        mdd = min(mdd, mark / peak - 1.0)
        ep_prev = ep_now
    if held is not None:
        close(held, c[n - 1], n - 1, "eod")
    return dict(eb=np.array([t["eb"] for t in trades], dtype=np.int64),
                xb=np.array([t["xb"] for t in trades], dtype=np.int64),
                side=np.array([t["side"] for t in trades], dtype=np.int64),
                entry=np.array([t["entry"] for t in trades]), exit=np.array([t["exit"] for t in trades]),
                qty=np.array([t["qty"] for t in trades]), pnl=np.array([t["pnl"] for t in trades]),
                reason=[t["reason"] for t in trades], eq_final=eq, max_dd=mdd, ruined=ruined,
                n_trades=len(trades))


def random_bars(rng, n):
    c = 100.0 * np.exp(np.cumsum(rng.normal(0.0, 0.01, n)))
    o = c * (1.0 + rng.normal(0.0, 0.004, n))
    hi = np.maximum(o, c) * (1.0 + np.abs(rng.normal(0.0, 0.005, n)))
    lo = np.minimum(o, c) * (1.0 - np.abs(rng.normal(0.0, 0.005, n)))
    return bt.Bars("TESTUSDT", "1h", None, T0 + H * np.arange(n), o, hi, lo, c, np.zeros(n), 0)


def test_equivalence():
    rng = np.random.default_rng(20261204)
    n = 2500
    b = random_bars(rng, n)
    atr = b.atr(14)
    for case in range(80):
        r = np.random.default_rng(case)
        change = r.random(n) < 0.012
        vals = r.choice([-1.0, 0.0, 1.0], n)
        pos = np.nan_to_num(bt.Bars.ffill(np.where(change, vals, np.nan)), nan=0.0)
        if case % 7 == 0:                             # one long episode that runs to the end
            pos = np.zeros(n)
            pos[5:] = 1.0
        plan = {"pos": pos}
        kind = case % 10
        if kind in (1, 4, 7):
            plan["stop_dist"] = float(2.0 * np.nanmedian(atr)) if kind != 4 else atr * 1.5
        if kind in (2, 4, 8):
            plan["target_dist"] = float(4.0 * np.nanmedian(atr)) if kind != 4 else atr * 3.0
        if kind in (3, 7):
            plan["stop"] = np.where(r.random(n) < 0.99, b.close - 3.0 * atr, np.nan)
        if kind == 5:
            plan["target"] = b.close + 5.0 * atr
        if kind in (6, 8, 9):
            plan["max_bars"] = int(r.integers(1, 40))
        fund = None
        if case % 3 == 0:
            # every 8 bars; on odd cases each instant is 1 ms AFTER the bar's open, as in the real BTC file
            ft = T0 + H * np.arange(0, n, 8) + (1 if case % 2 else 0)
            fr = r.normal(0.0001, 0.0003, len(ft))
            ft = np.concatenate((ft, ft[5:5 + 1]))       # one duplicated instant
            fr = np.concatenate((fr, [0.0005]))
            order = np.argsort(ft, kind="stable")
            fund = (ft[order], np.concatenate(([0.0], np.cumsum(fr[order]))))
        kw = dict(fee_bps=5.0 if case % 2 else 0.0, slip_bps=0.5, funding=fund,
                  risk=0.01 if kind == 4 else None)
        a, e = bt.simulate(b, plan, **kw), reference(b, plan, **kw)
        same = (a["n_trades"] == e["n_trades"]
                and np.array_equal(a["eb"], e["eb"]) and np.array_equal(a["xb"], e["xb"])
                and np.array_equal(a["side"], e["side"]) and list(a["reason"]) == list(e["reason"]))
        if same and a["n_trades"]:
            same = all(np.allclose(a[k], e[k], rtol=1e-9, atol=1e-9) for k in ("entry", "exit", "qty", "pnl"))
            same = same and abs(a["eq_final"] - e["eq_final"]) <= 1e-7 * bt.CASH0
        dd = abs(a["max_dd"] - e["max_dd"]) < 1e-12
        ok(f"equivalence case {case} ({a['n_trades']} trades)", same and dd,
           f"fast {a['n_trades']} trades / slow {e['n_trades']}; maxdd {a['max_dd']} vs {e['max_dd']}")


# =============================================================================
# 2. hand-computed trades
# =============================================================================
def one(plan, bars=None, **kw):
    """Zero costs unless the test says otherwise."""
    b = bars or mk([99, 100, 105, 110], [100, 101, 106, 111], [98, 99, 104, 109], [99.5, 100.5, 105.5, 110.5])
    kw.setdefault("fee_bps", 0.0)
    kw.setdefault("slip_bps", 0.0)
    return b, bt.simulate(b, plan, **kw)


SEVEN = dict(o=[99, 100, 105, 110, 108, 109, 109], h=[100, 101, 106, 111, 109, 110, 110],
             l=[98, 99, 104, 109, 107, 108, 108], c=[99.5, 100.5, 105.5, 110.5, 108.5, 109.5, 109.5])


def test_known_answers():
    # fees on both sides, long and short
    b, s = one({"pos": [1, 1, 0, 0]}, fee_bps=10.0)
    ok("long fees", s["n_trades"] == 1 and abs(s["pnl"][0] - 979.0) < 1e-9, s["pnl"])
    b, s = one({"pos": [-1, -1, 0, 0]}, fee_bps=10.0)
    ok("short fees are charged, not credited", abs(s["pnl"][0] - (-1021.0)) < 1e-9, s["pnl"])

    # the fill is the NEXT open, never the signal close
    b, s = one({"pos": [0, 1, 0, 0]})
    ok("entry at next open", s["eb"][0] == 2 and s["xb"][0] == 3 and s["entry"][0] == 105.0)

    # a bar that touches both levels fills the stop
    tie = mk([100] * 4, [101, 101, 112, 112], [99, 99, 94, 94], [100] * 4)
    _, s = one({"pos": [1, 1, 1, 0], "stop_dist": 5.0, "target_dist": 10.0}, tie)
    ok("stop first on a tie", s["reason"][0] == "stop" and s["exit"][0] == 95.0 and s["pnl"][0] == -500.0)
    # a stop with no target, a target with no stop
    _, s = one({"pos": [1, 1, 1, 0], "stop_dist": 5.0}, tie)
    ok("stop only", s["reason"][0] == "stop")
    _, s = one({"pos": [1, 1, 1, 0], "target_dist": 10.0}, tie)
    ok("target only", s["reason"][0] == "target" and s["exit"][0] == 110.0)

    # the same three for a SHORT: the stop lives at the high, the target at the low
    shr = mk([100] * 4, [101, 101, 106, 106], [99, 99, 99, 99], [100] * 4)
    _, s = one({"pos": [-1, -1, -1, 0], "stop_dist": 5.0}, shr)
    ok("short stop at the high", s["reason"][0] == "stop" and s["exit"][0] == 105.0 and s["pnl"][0] == -500.0)
    _, s = one({"pos": [-1, -1, -1, 0], "target_dist": 10.0},
               mk([100] * 4, [101, 101, 101, 101], [99, 99, 89, 89], [100] * 4))
    ok("short target at the low", s["reason"][0] == "target" and s["exit"][0] == 90.0 and s["pnl"][0] == 1000.0)
    dip = mk([100] * 5, [101, 101, 104, 104, 104], [99, 99, 94, 94, 94], [100] * 5)
    _, s = one({"pos": [-1, -1, -1, 0, 0], "stop_dist": 5.0}, dip)
    ok("a short is not stopped by a low (its stop is 5 ABOVE)", s["reason"][0] == "signal" and s["xb"][0] == 4
       and s["pnl"][0] == 0.0, (s["reason"], s["pnl"]))
    _, s = one({"pos": [-1, -1, -1, 0, 0], "target_dist": 10.0},
               mk([100] * 5, [101, 101, 112, 112, 112], [99, 99, 94, 94, 94], [100] * 5))
    ok("a short target 10 below is not reached by a low 6 below",
       s["reason"][0] == "signal" and s["pnl"][0] == 0.0, (s["reason"], s["pnl"]))

    # gaps: a bad gap fills at the open, a good one too
    gap = mk([100, 100, 90, 90], [101, 101, 92, 92], [99, 99, 89, 89], [100, 100, 91, 91])
    _, s = one({"pos": [1, 1, 1, 0], "stop_dist": 5.0}, gap)
    ok("gap through the stop fills at the open", s["exit"][0] == 90.0 and s["pnl"][0] == -1000.0)
    gap = mk([100, 100, 115, 115], [101, 101, 116, 116], [99, 99, 114, 114], [100, 100, 115.5, 115.5])
    _, s = one({"pos": [1, 1, 1, 0], "target_dist": 10.0}, gap)
    ok("gap over the target fills at the open", s["exit"][0] == 115.0 and s["pnl"][0] == 1500.0)

    # funding: paid at every settlement while open, on that bar's open; the entry instant is not paid.
    # Here the settlement inside the trade falls on bar 2, whose open is 105: 100 units x 105 x 0.002 = 21
    fund = (np.array([T0 + H, T0 + 2 * H, T0 + 3 * H]), np.array([0.0, 0.001, 0.003, 0.007]))
    b, s = one({"pos": [1, 1, 0, 0]}, funding=fund)
    ok("long pays funding", abs(s["funding"][0] - (-21.0)) < 1e-9 and abs(s["pnl"][0] - 979.0) < 1e-9)
    _, s = one({"pos": [-1, -1, 0, 0]}, funding=fund)
    ok("short receives funding", abs(s["funding"][0] - 21.0) < 1e-9)
    stopbar = mk([100] * 4, [101, 101, 101, 101], [99, 99, 94, 94], [100] * 4)
    _, s = one({"pos": [1, 1, 1, 0], "stop_dist": 5.0}, stopbar, funding=fund)
    ok("an intrabar exit pays the settlement of its own bar",
       s["xb"][0] == 2 and abs(s["funding"][0] - (-20.0)) < 1e-9 and abs(s["pnl"][0] - (-520.0)) < 1e-9)
    _, s = one({"pos": [1, 1, 1, 1]}, stopbar, funding=fund)
    ok("end of data closes at the last close and pays both settlements after the entry",
       s["reason"][0] == "eod" and s["exit"][0] == 100.0 and abs(s["funding"][0] - (-60.0)) < 1e-9,
       s["funding"])

    # one trade per episode: a stop does not re-enter inside the same signal
    again = mk([100] * 8, [101, 101, 101, 103, 104, 105, 106, 107], [99, 99, 94, 99, 99, 99, 99, 99],
               [100] * 8)
    _, s = one({"pos": [1, 1, 1, 1, 1, 0, 1, 1], "stop_dist": 5.0}, again)
    ok("one trade per episode", s["n_trades"] == 2 and list(s["eb"]) == [1, 7] and list(s["reason"]) == ["stop", "eod"])

    # a flip leaves and enters at the same open
    seven = mk(**SEVEN)
    _, s = one({"pos": [1, 1, -1, -1, -1, 0, 0]}, seven)
    ok("flip at one open", s["n_trades"] == 2 and list(s["eb"]) == [1, 3] and list(s["xb"]) == [3, 6]
       and list(s["side"]) == [1, -1] and abs(s["pnl"][0] - 1000.0) < 1e-9 and abs(s["pnl"][1] - 100.0) < 1e-9,
       f"{list(s['eb'])} {list(s['xb'])} {list(s['pnl'])}")

    # time stop
    _, s = one({"pos": [1, 1, 1, 1, 1, 0, 0], "max_bars": 2}, seven)
    ok("time stop", s["reason"][0] == "time" and s["eb"][0] == 1 and s["xb"][0] == 3 and s["exit"][0] == 110.0)

    # sizing by risk: 1% of the equity lost when the stop is hit
    _, s = one({"pos": [1, 1, 1, 0], "stop_dist": 5.0}, tie, risk=0.01)
    ok("risk sizing loses the risk", abs(s["qty"][0] - 20.0) < 1e-9 and abs(s["pnl"][0] - (-100.0)) < 1e-9)

    # the accounting identity and the ruin stop
    b, s = one({"pos": [1, 1, 0, 0]}, fee_bps=10.0)
    ok("equity equals cash plus the sum of trade results",
       abs(s["eq_final"] - bt.CASH0 - float(s["pnl"].sum())) < 1e-9)
    # a short whose loss exceeds the account is closed at zero and nothing follows
    bust = mk([100, 100, 100, 300, 300, 300], [101, 101, 101, 301, 301, 301], [99, 99, 99, 299, 99, 99],
              [100, 100, 100, 300, 300, 100])
    _, s = one({"pos": [-1, -1, -1, 0, 0, 1]}, bust)
    ok("liquidation at zero", s["ruined"] and s["n_trades"] == 1 and s["eq_final"] == 0.0 and s["pnl"][0] == -bt.CASH0
       and s["max_dd"] == -1.0, (s["ruined"], s["n_trades"], s["eq_final"], s["pnl"], s["max_dd"]))
    # the same short sized to risk 1% to its stop: the gap through the stop still fills at 300
    _, s = one({"pos": [-1, -1, -1, 0, 0, 0], "stop_dist": 5.0}, bust, risk=0.01)
    ok("a short sized to its risk loses 40R on that gap and keeps the account",
       not s["ruined"] and s["n_trades"] == 1 and abs(s["pnl"][0] - (-4000.0)) < 1e-9
       and abs(s["eq_final"] - 6000.0) < 1e-9, (s["ruined"], s["n_trades"], s["pnl"], s["eq_final"]))
    try:
        bt.simulate(b, {"pos": [1, 1, 0, 0]}, size=2.0)
        raised = False
    except ValueError:
        raised = True
    ok("no leverage", raised)


# =============================================================================
# 3. metrics, verdict, cache, real data
# =============================================================================
def fake_sim(pnl, eb, xb, ts, cash0=bt.CASH0):
    eqb = np.empty(len(pnl))
    eq = cash0
    for i, p in enumerate(pnl):
        eqb[i] = eq
        eq += p
    return {"pnl": np.array(pnl, dtype=float), "eb": np.array(eb, dtype=np.int64), "xb": np.array(xb, dtype=np.int64),
            "side": np.ones(len(pnl)), "qty": np.ones(len(pnl)), "entry": np.ones(len(pnl)),
            "exit": np.ones(len(pnl)), "eq_before": eqb, "eq_after": None, "cost": np.zeros(len(pnl)),
            "funding": np.zeros(len(pnl)), "eq_final": eq, "max_dd": -0.1, "bars_in_pos": len(pnl),
            "ruined": False, "cash0": cash0, "n_bars": len(ts)}


def test_metrics():
    ts = T0 + H * np.arange(100)
    b = bt.Bars("X", "1h", None, ts, np.full(100, 100.0), np.full(100, 101.0), np.full(100, 99.0),
                np.linspace(100.0, 200.0, 100), np.zeros(100), 0)
    sim = fake_sim([100.0, -50.0, 30.0, -20.0, 5.0], [5, 35, 65, 69, 95], [6, 36, 66, 70, 96], ts)
    m = bt.summarize(sim, b)
    ok("profit factor", abs(m["pf"] - 135.0 / 70.0) < 1e-12, m["pf"])
    ok("net", abs(m["net"] - 65.0 / bt.CASH0) < 1e-12)
    r = np.array([100.0, -50.0, 30.0, -20.0, 5.0]) / np.array([10000.0, 10100.0, 10050.0, 10080.0, 10060.0])
    exp = [np.prod(1 + r[:1]) - 1, np.prod(1 + r[1:3]) - 1, np.prod(1 + r[3:]) - 1]
    ok("thirds by entry time (bars 5 | 35, 65 | 69, 95)", np.allclose(m["thirds"], exp, rtol=0, atol=1e-15), (m["thirds"], exp))
    # the cut sits at 70% of the window = bar 69.3: the trade opened at 69 and closed at 70 straddles it
    ok("out of sample purges the straddling trade",
       m["oos"]["n"] == 1 and m["is"]["n"] == 3 and m["oos"]["purged"] == 1 and m["oos"]["pf"] == float("inf"))
    ok("buy and hold", abs(m["bh"]["net"] - 1.0) < 1e-12 and abs(m["bh"]["max_dd"]) < 1e-12)
    ok("empty book", bt.summarize(fake_sim([], [], [], ts), b)["n"] == 0)
    empty = bt.summarize(fake_sim([], [], [], ts), b)
    checks = bt.verdict(empty, empty)
    ok("an empty book fails every check", not any(x["pass"] for x in checks))
    good = dict(empty, n=100, pf=2.0, net=0.5, thirds=[0.1, 0.2, -0.1], top5_share=0.4,
                oos={"n": 30, "pf": 1.5, "net": 0.1, "purged": 0},
                bootstrap={"mean_r": 0.01, "ci_low": 0.001, "ci_high": 0.02, "p_le_0": 0.01})
    ok("a clean book passes", all(x["pass"] for x in bt.verdict(good, dict(good, pf=1.1))))
    ok("a negative confidence bound fails",
       not bt.verdict(dict(good, bootstrap=dict(good["bootstrap"], ci_low=-0.0001)), good)[6]["pass"])


def test_guards():
    from pathlib import Path
    ok("a perp without a funding file cannot pass",
       bt.funding_ok("BTCUSDT", Path("data/binance_klines_1h/BTCUSDT_1h.csv"), None) is False)
    ok("a perp with its funding file is fine",
       bt.funding_ok("BTCUSDT", Path("data/binance_klines_1h/BTCUSDT_1h.csv"), (np.array([1]), np.array([0.0]))))
    ok("a stock needs no funding file",
       bt.funding_ok("AAPL", Path("data/alpaca_1d/AAPL_1d.csv"), None))
    from strategies import _funding_gate_long
    raised = False
    try:
        _funding_gate_long(mk([1, 2], [1, 2], [1, 2], [1, 2], symbol="NOSUCHFUNDINGTEST"))
    except FileNotFoundError:
        raised = True
    ok("the JUP funding gate raises when its file is missing (no silent open gate)", raised)
    import feed_ws_server as F
    ok("the feed serves only whitelisted symbols",
       F.resolve_symbol("xrpusdt") == "XRPUSDT" and F.resolve_symbol("DOGEUSDT") == F.SYMBOL
       and F.resolve_symbol(None) == F.SYMBOL and "DOGEUSDT" not in F.SYMBOLS)


def trend_bars(rng, n):
    """Upward-drifting bars with volume, so JUP entries (breakouts, VWAP, CVD) fire."""
    c = 100.0 * np.exp(np.cumsum(rng.normal(0.002, 0.012, n)))
    o = np.concatenate(([c[0]], c[:-1])) * (1.0 + rng.normal(0.0, 0.002, n))
    hi = np.maximum(o, c) * (1.0 + np.abs(rng.normal(0.0, 0.004, n)))
    lo = np.minimum(o, c) * (1.0 - np.abs(rng.normal(0.0, 0.004, n)))
    deep = rng.random(n) < 0.05                                   # occasional deep intrabar wicks
    lo = np.where(deep, np.minimum(lo, c * (1.0 - rng.uniform(0.02, 0.06, n))), lo)
    vol = rng.uniform(100.0, 1000.0, n)
    return bt.Bars("TESTUSDT", "1h", None, T0 + H * np.arange(n), o, hi, lo, c, vol, 0)


def test_jup_trail_is_causal():
    """The JUP trailing stop must decide each bar's exit from stops set by
    earlier bars only: exit on bar i iff low[i] <= stop[i-1]. The old code
    ratcheted with close[i] before checking low[i], so a bar could exit on a
    stop its own close had just raised."""
    import strategies as S
    orig = S._funding_gate_long
    S._funding_gate_long = lambda b, *a, **k: np.ones(len(b), dtype=bool)   # no funding file needed
    try:
        rng = np.random.default_rng(7)
        b = trend_bars(rng, 4000)
        p = S.jup_regime(b)
        pos, stop, low = p["pos"], p["stop"], b.low
        ok("JUP regime takes positions on the test data", pos.sum() > 0)
        checked = exits = 0
        for i in range(1, len(b)):
            if pos[i - 1] == 1.0 and np.isfinite(stop[i - 1]):
                checked += 1
                hit = low[i] <= stop[i - 1]
                exits += hit
                ok(f"bar {i}: exit decided by the prior stop",
                   (pos[i] == 0.0) == bool(hit), f"low={low[i]} prior_stop={stop[i-1]} pos={pos[i]}")
        ok("causal exit check covered held bars", checked > 100, f"{checked} bars")
        print(f"       held-bar exits checked: {exits} of {checked}")
        # future independence: changing bars >= k must not change anything before k
        k = 2500
        b2 = trend_bars(np.random.default_rng(7), 4000)
        for arr in (b2.close, b2.high, b2.low, b2.open, b2.volume):
            arr[k:] = arr[k:] * 1.7 + 3.0
        b2.high[k:] = np.maximum(b2.high[k:], b2.close[k:])
        b2.low[k:] = np.minimum(b2.low[k:], b2.close[k:])
        p2 = S.jup_regime(b2)
        same_pos = np.array_equal(pos[:k], p2["pos"][:k], equal_nan=False)
        same_stop = np.array_equal(stop[:k], p2["stop"][:k], equal_nan=True)
        ok("changing future bars does not change past positions or stops", same_pos and same_stop)
    finally:
        S._funding_gate_long = orig


def test_real_data():
    if bt.find_file("BTCUSDT", "1h") is None:
        print("       skipped: no data/ in this checkout (run where the kline files live)")
        return
    for name in ("hold_perp", "never", "ema_cross", "donchian", "rsi_reversion", "supertrend", "random"):
        ok(f"strategy {name} is registered", name in STRATEGIES)
    b = bt.load_bars("BTCUSDT", "1h")
    ok("bars are strictly increasing", np.all(np.diff(b.ts) > 0))
    # the fast CSV parser (pyarrow) must read the same numbers as pandas' own
    import pandas as pd
    if bt.find_spec("pyarrow") is not None:
        cols = ["open_ts", "open", "high", "low", "close", "volume"]
        fast = pd.read_csv(b.path, usecols=cols, engine="pyarrow")
        slow = pd.read_csv(b.path, usecols=cols)
        ok("the pyarrow reader and the pandas reader see the same bars",
           all(np.array_equal(fast[k].to_numpy(), slow[k].to_numpy()) for k in cols),
           [k for k in cols if not np.array_equal(fast[k].to_numpy(), slow[k].to_numpy())])
    # hold_perp: one trade, the whole window, fees and funding exactly as declared
    fund = bt.load_funding("BTCUSDT")
    s = bt.simulate(b, STRATEGIES["hold_perp"](b), funding=fund)
    rate = (bt.FEE_BPS + bt.SLIP_BPS) / 1e4          # per side: 5.5 bps
    R = b.close[-1] / b.open[1] - 1.0
    # every settlement after the entry and up to the last bar, charged at the open of its bar
    paid = [r * float(b.open[int(np.searchsorted(b.ts, t, side="right")) - 1])
            for t, r in zip(fund[0].tolist(), np.diff(fund[1]).tolist()) if b.ts[1] < t <= b.ts[-1]]
    expected = 1.0 + R - rate * (1.0 + (1.0 + R)) - sum(paid) / b.open[1]  # a side on entry, a side on exit
    ok("a long perp held over BTC 1h reproduces buy and hold minus fees and funding",
       s["n_trades"] == 1 and s["reason"][0] == "eod" and abs(s["eq_final"] / bt.CASH0 - expected) < 1e-12,
       f"{s['eq_final'] / bt.CASH0} vs {expected}")
    for name in ("ema_cross", "donchian", "rsi_reversion", "bb_reversion", "supertrend", "momentum", "dip_buy"):
        plan = STRATEGIES[name](b)
        for kw in ({}, {"risk": 0.01}, {"size": 0.5}):
            if kw.get("risk") and "stop_dist" not in plan:
                continue
            s = bt.simulate(b, plan, funding=fund, **kw)
            ok(f"{name} {kw or 'default'}: equity equals cash plus the sum of trade results",
               abs(s["eq_final"] - bt.CASH0 - float(s["pnl"].sum())) < 1e-6 * bt.CASH0)
            ok(f"{name} {kw or 'default'}: never levered", np.all(s["qty"] * s["entry"] <= s["eq_before"] * (1 + 1e-12)))
    e = reference(b, STRATEGIES["donchian"](b), funding=fund)
    f = bt.simulate(b, STRATEGIES["donchian"](b), funding=fund)
    ok("donchian on BTC 1h: fast equals slow on real data",
       f["n_trades"] == e["n_trades"] and np.array_equal(f["eb"], e["eb"]) and np.array_equal(f["xb"], e["xb"])
       and abs(f["eq_final"] - e["eq_final"]) < 1e-6 * bt.CASH0)
    # the cache: same command, same file; any change, another file
    fn = STRATEGIES["ema_cross"]
    k1 = bt.cache_key(fn, "BTCUSDT", "1h", {}, 1.0, None, bt.FEE_BPS, bt.SLIP_BPS, b)
    k2 = bt.cache_key(fn, "BTCUSDT", "1h", {}, 1.0, None, bt.FEE_BPS, bt.SLIP_BPS, b)
    k3 = bt.cache_key(fn, "BTCUSDT", "1h", {"fast": 20}, 1.0, None, bt.FEE_BPS, bt.SLIP_BPS, b)
    k4 = bt.cache_key(fn, "BTCUSDT", "1h", {}, 1.0, None, bt.FEE_BPS, bt.SLIP_BPS, b, flip=True)
    k5 = bt.cache_key(STRATEGIES["macd_cross"], "BTCUSDT", "1h", {}, 1.0, None, bt.FEE_BPS, bt.SLIP_BPS, b)
    ok("cache key stable, and different for another parameter, a flip or another strategy",
       k1 == k2 and len({k1, k3, k4, k5}) == 4)
    r1, c1 = bt.run_cell("ema_cross", "BTCUSDT", "1h", fresh=True)   # computed even if an older file exists
    r2, c2 = bt.run_cell("ema_cross", "BTCUSDT", "1h")
    ok("the second identical run is loaded, not recomputed", (not c1) and c2 and r1["key"] == r2["key"])
    ok("the saved file holds every trade", len(r2["trades"]["pnl"]) == r2["m"]["n"])


def test_verdict_rejects_noise():
    rng = np.random.default_rng(11)
    b = random_bars(rng, 3000)
    fails = 0
    for seed in range(1, 13):
        plan = STRATEGIES["random"](b, seed=seed, flip_every=60)
        m = bt.summarize(bt.simulate(b, plan), b)
        fails += not all(x["pass"] for x in bt.verdict(m, m))
    print(f"       random positions failing the battery: {fails} of 12")
    ok("random positions fail the battery", fails >= 11, f"{fails} of 12")


if __name__ == "__main__":
    t0 = time.perf_counter()
    for fn in (test_equivalence, test_known_answers, test_metrics, test_verdict_rejects_noise, test_guards, test_jup_trail_is_causal, test_real_data):
        t1 = time.perf_counter()
        before = len(PASSED)
        try:
            fn()
        except AssertionError as e:
            print(e)
            print(f"\nFAILED after {len(PASSED)} checks ({time.perf_counter() - t0:.1f} s)")
            raise SystemExit(1)
        print(f"{fn.__name__:<30} {len(PASSED) - before:>4} checks  {time.perf_counter() - t1:.2f} s")
    print(f"\nALL PASS: {len(PASSED)} checks in {time.perf_counter() - t0:.1f} s")
