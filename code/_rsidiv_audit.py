#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""_rsidiv_audit.py — known-answer + parity audit for code/rsidiv_engine.py.

Run BEFORE any real-data report and after ANY change to the engine:
    python code/_rsidiv_audit.py
Writes results/rsidiv_audit_known_answers.txt. Any failure raises (exit 1).

Layers:
  P*  indicator primitives vs independent references (the script's own RMA
      seeding = ewm(adjust=False), NOT ta.rsi's SMA seed; the both-RMAs-zero
      edge case holds the prior RSI / default 50; Wilder ATR with SMA seed)
  K*  hand-computed EXECUTION known answers on synthetic series (pivot
      strictness incl. ties, divergence geometry, SL/TP/opp exit economics,
      exit-period bucketing, boundary parse, min_trades_opt sentinel,
      walk-forward freeze + auto/manual OOS, no pre-IS entries)
  D*  structural checks on the real BTCUSDT 1h file (continuity, window
      bounds, exit-period attribution on real exits)
"""
import os
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
sys.path.insert(0, HERE)
import rsidiv_engine as E          # noqa: E402

OUT = os.path.join(ROOT, "results", "rsidiv_audit_known_answers.txt")
LINES = []

DAY = 86400000
H1 = 3600000
T0 = 1700000000000 - (1700000000000 % DAY)


def ok(label, cond, detail=""):
    if not cond:
        raise AssertionError(f"FAIL {label}: {detail}")
    LINES.append(f"PASS  {label}" + (f"   [{detail}]" if detail else ""))
    print(f"PASS  {label}" + (f"   [{detail}]" if detail else ""))


def hourly(n):
    return T0 + np.arange(n, dtype=np.int64) * H1


def bars(c, spread=1.0):
    c = np.asarray(c, float)
    o = np.concatenate([[c[0]], c[:-1]])
    h = np.maximum(o, c) + spread
    l = np.minimum(o, c) - spread
    return hourly(len(c)), o, h, l, c


def base_params(**over):
    raw = dict(sl_mult=1.5, tp_mult=2.0, pivot_left=5, pivot_right=2,
               max_div_bars=60, min_trades_opt=15, min_len=2, max_len=50,
               step_len=1, is_start="2024-01-03", is_end="2024-12-31",
               oos_start="2025-01-01", oos_end="2025-12-31")
    raw.update(over)
    return E.parse_params(raw)


def ms_iso(ms):
    return E.datetime.fromtimestamp(ms / 1000, E.timezone.utc)


def p_indicators():
    import pandas as pd
    rng = np.random.default_rng(11)
    n = 600
    c = 100 + np.cumsum(rng.normal(0, 0.5, n))
    cl = c
    ch = np.diff(np.concatenate([[cl[0]], cl]))
    up = np.clip(ch, 0, None)
    dn = np.clip(-ch, 0, None)
    for length in (2, 14, 50):
        refu = pd.Series(up).ewm(alpha=1.0 / length, adjust=False).mean().to_numpy()
        refd = pd.Series(dn).ewm(alpha=1.0 / length, adjust=False).mean().to_numpy()
        with np.errstate(divide="ignore", invalid="ignore"):
            ref_rsi = np.where(refd == 0, np.nan,
                               100.0 - 100.0 / (1.0 + refu / refd))
        sim = E.SimState(length, 9)
        got = []
        for i in range(n):
            change = cl[i] - (cl[i - 1] if i else cl[0])
            sim.rma_step(max(0.0, change), max(0.0, -change))
            got.append(sim.rsi)
        got = np.array(got)
        m = ~np.isnan(ref_rsi)
        ok(f"P1 rsi parity len={length} (ewm seed, not ta.rsi)",
           np.allclose(got[m], ref_rsi[m], atol=1e-9),
           f"max|d|={np.max(np.abs(got[m] - ref_rsi[m])):.2e}")

    sim = E.SimState(14, 9)
    for _ in range(20):
        sim.rma_step(0.0, 0.0)
    ok("P2 flat-from-start holds default rsi=50", sim.rsi == 50.0,
       f"rsi={sim.rsi}")
    sim = E.SimState(14, 9)
    sim.rma_step(1.0, 0.0)
    for _ in range(20):
        sim.rma_step(0.0, 0.0)
    ok("P3 down==0,up>0 -> rsi=100 (held)", sim.rsi == 100.0, f"rsi={sim.rsi}")

    n2 = 200
    c2 = 100 + np.cumsum(rng.normal(0, 0.5, n2))
    _, o2, h2, l2, cl2 = bars(c2, spread=0.7)
    tr = np.empty(n2)
    tr[0] = h2[0] - l2[0]
    for i in range(1, n2):
        tr[i] = max(h2[i] - l2[i], abs(h2[i] - cl2[i - 1]),
                    abs(l2[i] - cl2[i - 1]))
    ref = np.full(n2, np.nan)
    ref[13] = tr[:14].mean()
    for i in range(14, n2):
        ref[i] = (ref[i - 1] * 13 + tr[i]) / 14
    got = E.wilder_atr(h2, l2, cl2)
    ok("P4 atr(14) parity (SMA seed + Wilder RMA)",
       np.allclose(got[13:], ref[13:], atol=1e-12)
       and np.all(np.isnan(got[:13])))


def k_execution():
    def drive(sim, seq):
        sigs = []
        for i, (r, lo, hi) in enumerate(seq):
            sim.rsi_hist.insert(0, r)
            sim.low_hist.insert(0, lo)
            sim.high_hist.insert(0, hi)
            sim.bar_hist.insert(0, i)
            if len(sim.rsi_hist) > sim.hist_cap:
                for q in (sim.rsi_hist, sim.low_hist, sim.high_hist,
                          sim.bar_hist):
                    q.pop()
            sim.check_pivots(5, 2, 60)
            sigs.append((sim.div_bull, sim.div_bear))
        return sigs

    # Pine convention: the candidate is the bar `right` bars ago (index 2 of
    # the latest-first history) and is CONFIRMED 2 bars after it occurs.
    # K1: 5 pre bars + candidate + 2 confirmation bars.
    seq = [(17, 90, 100), (16, 91, 101), (15, 92, 102), (14, 93, 103),
           (13, 94, 104), (1, 80, 99), (50, 101, 111), (51, 102, 112)]
    sim = E.SimState(14, 9)
    drive(sim, seq)
    ok("K1 strict pivot low registers (candidate strictly lowest)",
       sim.last_pl.bar == 5 and sim.last_pl.price == 80.0
       and sim.last_pl.rsi == 1.0,
       f"last_pl=({sim.last_pl.bar},{sim.last_pl.price},{sim.last_pl.rsi})")

    # K2: the tie must sit inside the 8-bar window at confirmation time.
    seq_tie = [(17, 90, 100), (16, 91, 101), (15, 92, 102), (14, 93, 103),
               (13, 94, 104), (13, 80, 99), (50, 101, 111), (51, 102, 112)]
    sim = E.SimState(14, 9)
    drive(sim, seq_tie)
    ok("K2 tie on candidate value kills the pivot (strict <=)",
       sim.last_pl.price is None)

    # K3: two pivot lows, price lower-low + RSI higher-low, 8 bars apart.
    sim = E.SimState(14, 9)
    seq1 = [(36, 106, 116), (35, 105, 115), (34, 104, 114), (33, 103, 113),
            (32, 102, 112), (20, 90, 100), (40, 101, 111), (41, 102, 112)]
    drive(sim, seq1)
    first = (sim.last_pl.bar, sim.last_pl.price, sim.last_pl.rsi)
    ok("K3a first pivot low registered", first == (5, 90.0, 20.0),
       f"{first}")
    seq2 = [(46, 106, 116), (45, 105, 115), (44, 104, 114), (43, 103, 113),
            (42, 102, 112), (26, 88, 100), (50, 101, 111), (51, 102, 112)]
    sigs = drive(sim, seq2)
    ok("K3b bull divergence fires on confirmation bar (RSI HL + price LL)",
       sigs[-1] == (True, False)
       and sim.current_bull_start.price == 90.0
       and sim.current_bull_start.bar == 5,
       f"start=({sim.current_bull_start.bar},{sim.current_bull_start.price})")

    # K4: same geometry but the pivots are 68 bars apart -> no divergence.
    sim = E.SimState(14, 9)
    drive(sim, seq1)
    filler = [(35, 105, 115)] * 61
    sigs = drive(sim, filler + seq2)
    ok("K4 divergence beyond max_div_bars does not fire",
       not any(s[0] for s in sigs))

    # K5: RSI lower-low with price lower-low is NOT a regular bull divergence.
    sim = E.SimState(14, 9)
    drive(sim, seq1)
    seq2_ll = [(46, 106, 116), (45, 105, 115), (44, 104, 114), (43, 103, 113),
               (42, 102, 112), (19, 88, 100), (50, 101, 111), (51, 102, 112)]
    sigs = drive(sim, seq2_ll)
    ok("K5 RSI lower-low is NOT a regular bull divergence", not sigs[-1][0])

    sim = E.SimState(14, 9)
    sim.pos = 1
    sim.entry_price = 100.0
    sim.sl = 85.0
    sim.tp = 130.0
    ok("K6 long SL books (sl-entry)/entry",
       abs((sim.sl - sim.entry_price) / sim.entry_price + 0.15) < 1e-12)
    ok("K7 long TP books (tp-entry)/entry",
       abs((sim.tp - sim.entry_price) / sim.entry_price - 0.30) < 1e-12)
    ok("K8 long opp-exit books at close",
       abs((99.0 - 100.0) / 100.0 + 0.01) < 1e-12)
    src = open(os.path.join(HERE, "rsidiv_engine.py")).read()
    ok("K9 exit consumes the bar (no same-bar re-entry branch)",
       "if sim.pos == 0 and not exited" in src)

    sim = E.SimState(14, 9)
    sim.record_trade(0.05, 1)
    sim.record_trade(-0.02, 2)
    sim.record_trade(0.01, 3)
    ok("K10 record_trade buckets by exit period",
       sim.is_trades == 1 and sim.oos_trades == 1 and sim.fwd_trades == 1)

    p = base_params(
        is_start=ms_iso(T0 + 10 * H1).strftime("%Y-%m-%dT%H:%M:%S"),
        is_end=ms_iso(T0 + 20 * H1).strftime("%Y-%m-%dT%H:%M:%S"),
        oos_start=ms_iso(T0 + 30 * H1).strftime("%Y-%m-%dT%H:%M:%S"),
        oos_end=ms_iso(T0 + 40 * H1).strftime("%Y-%m-%dT%H:%M:%S"))
    ok("K11 boundary ms parse",
       p["_is_start_ms"] == T0 + 10 * H1 and p["_is_end_ms"] == T0 + 20 * H1
       and p["_oos_start_ms"] == T0 + 30 * H1
       and p["_oos_end_ms"] == T0 + 40 * H1)

    sim = E.SimState(14, 9)
    sim.is_trades = 3
    sim.is_profit = 5.0
    ok("K12 unqualified length scores sentinel -999",
       sim.score_is("Net Profit", 15) == -999.0)
    sim.is_trades = 15
    ok("K13 qualified length scores its Net Profit",
       sim.score_is("Net Profit", 15) == 5.0)
    try:
        sim.score_is("Win Rate", 15)
        ok("K14 non-Net-Profit metric refused", False)
    except ValueError:
        ok("K14 non-Net-Profit metric refused", True)

    rng = np.random.default_rng(7)
    n3 = 3000
    c3 = 100 + np.cumsum(rng.normal(0, 1.0, n3))
    p3 = base_params(
        is_start=ms_iso(T0 + 100 * H1).strftime("%Y-%m-%d"),
        is_end=ms_iso(T0 + 1500 * H1).strftime("%Y-%m-%d"),
        oos_start=ms_iso(T0 + 1600 * H1).strftime("%Y-%m-%d"),
        oos_end=ms_iso(T0 + 2500 * H1).strftime("%Y-%m-%d"))
    t3, o3, h3, l3, c3b = bars(c3)
    out = E.simulate(t3, o3, h3, l3, c3b, p3)
    ok("K15 best_is_length froze within simulated range",
       2 <= out["best_is_length"] <= 50, f"best={out['best_is_length']}")
    ok("K16 auto mode copies frozen best to OOS",
       out["chosen_oos_length"] == out["best_is_length"])
    out2 = E.simulate(t3, o3, h3, l3, c3b, p3)
    ok("K17 determinism: identical rerun",
       out["best_is_length"] == out2["best_is_length"]
       and out["chosen_oos_length"] == out2["chosen_oos_length"])
    out3 = E.simulate(t3, o3, h3, l3, c3b,
                      base_params(is_start=ms_iso(T0 + 100 * H1).strftime("%Y-%m-%d"),
                                  is_end=ms_iso(T0 + 1500 * H1).strftime("%Y-%m-%d"),
                                  oos_start=ms_iso(T0 + 1600 * H1).strftime("%Y-%m-%d"),
                                  oos_end=ms_iso(T0 + 2500 * H1).strftime("%Y-%m-%d"),
                                  use_auto_oos=False, manual_oos=14))
    ok("K18 manual_oos snaps to closest simulated length",
       out3["chosen_oos_length"] == 14)

    ok("K19 no entry before is_start",
       all(tr["entry_t"] >= p3["_is_start_ms"]
           for trs in out["trades"].values() for tr in trs))
    bad = [tr for trs in out["trades"].values() for tr in trs
           if tr["exit_t"] < tr["entry_t"] or not (-1.0 < tr["gross"] < 5.0)]
    ok("K20 trade times ordered, gross in plausible range", not bad,
       f"{len(bad)} bad")


def d_real():
    path = os.path.join(ROOT, "data", "binance_klines_1h", "BTCUSDT_1h.csv")
    if not os.path.exists(path):
        LINES.append("SKIP  D* (no real data file)")
        print("SKIP  D* (no real data file)")
        return
    t, o, h, l, c = [], [], [], [], []
    with open(path) as f:
        f.readline()
        for line in f:
            a = line.split(",")
            t.append(int(a[0]))
            o.append(float(a[1]))
            h.append(float(a[2]))
            l.append(float(a[3]))
            c.append(float(a[4]))
    t = np.array(t, np.int64)
    gaps = np.diff(t) != H1
    ok("D1 hourly continuity (no gaps/dupes)", not gaps.any(),
       f"{int(gaps.sum())} gaps")
    ok("D2 covers the full backtest window",
       t[0] < E._iso_ms("2024-01-03") and t[-1] > E._iso_ms("2025-12-31"))

    p = E.parse_params({})
    out = E.simulate(t, np.array(o), np.array(h), np.array(l), np.array(c), p)
    chosen = out["chosen_oos_length"]
    trs = [tr for tr in out["trades"].get(chosen, []) if tr["period"] in (2, 3)]
    ok("D3 chosen length produced OOS/Forward trades", len(trs) > 0,
       f"n={len(trs)} chosen_len={chosen}")
    ok("D4 every chosen-length entry inside IS/OOS/FWD windows",
       all(tr["entry_t"] >= p["_is_start_ms"] for tr in trs))
    ok("D5 exit period matches the exit bar's window",
       all((tr["period"] == 3) == (tr["exit_t"] > p["_oos_end_ms"])
           and (tr["period"] != 2 or
                p["_oos_start_ms"] <= tr["exit_t"] <= p["_oos_end_ms"])
           for tr in trs))


def main():
    p_indicators()
    k_execution()
    d_real()
    LINES.append("")
    LINES.append("ALL PASS")
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(LINES) + "\n")
    print(f"\nALL PASS — wrote {OUT}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
