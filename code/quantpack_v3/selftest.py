"""selftest.py - SYNTHETIC verification of the pack. Nothing printed here is a performance claim.
    python selftest.py [--quick] [--null-seeds N]
Checks: (1) registry integrity (2) truncation invariance for ALL 100 strategies (3) accounting identity
(4) hand-computed known answers, long and short (5) weights-engine known answer (6) stats null behaviour (PBO/RC/PSR)
(7) strategy null calibration (net expectancy ~ -cost, G1 false-pass, joint-gate false-pass) (8) planted-edge power check."""
import sys, os, time, argparse, warnings
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
warnings.filterwarnings("ignore")
import numpy as np
import registry as R, templates as T, engine as E, stats as S, synth, run
from core import Asset, Panel

FAILS, PASSES = [], 0


def check(name, ok, detail=""):
    global PASSES
    if ok:
        PASSES += 1
        print(f"  PASS {name} {detail}")
    else:
        FAILS.append(name)
        print(f"  FAIL {name} {detail}")


def eq_nan(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    return a.shape == b.shape and np.allclose(a, b, equal_nan=True, rtol=1e-9, atol=1e-9)


def sigs_for(S_, panel, p=None):
    X = T.Ctx(panel)
    p = p or S_["p"]
    out = {}
    for s in [x for x in R.UNIVERSE[S_["uni"]] if x in panel.assets]:
        sg = T.EVENT[S_["tpl"]](panel[s], X, p)
        sg = T.apply_filters(sg, panel[s], X, S_["f"], S_["side"])
        out[s] = sg
    return out


# ------------------------------------------------------------------------------------------------ 1. registry
def t_registry():
    print("[1] registry integrity")
    ids = [s["id"] for s in R.REG]
    check("100 unique ids", len(set(ids)) == 100)
    check("all templates exist", all((s["tpl"] in T.EVENT) if s["mode"] == "event" else (s["tpl"] in T.WEIGHTS) for s in R.REG))
    check("<=3 free params per strategy", all(len(s["grid"]) <= 3 for s in R.REG), f"max={max(len(s['grid']) for s in R.REG)}")
    cov = set()
    for s in R.REG:
        cov |= set(s["rw"])
    check("every old top-100 rank (1..100) is rewritten somewhere", cov >= set(range(1, 101)), f"missing={sorted(set(range(1, 101)) - cov)}")
    fam = {}
    for s in R.REG:
        fam[s["fam"]] = fam.get(s["fam"], 0) + 1
    check("family sizes", fam == dict(A=18, B=11, C=14, D=18, E=7, F=15, G=12, H=5), str(fam))
    check("no stopless event strategies (cost gate + stop declared)", all(("max_cost_R" in s["x"]) for s in R.REG if s["mode"] == "event"))
    check("grid base values equal declared params", all(s["p"].get(k) in v for s in R.REG for k, v in s["grid"].items()))


# ------------------------------------------------------------------------------------------------ 2. truncation invariance
def t_truncation(quick):
    print("[2] truncation invariance (no look-ahead) for every strategy")
    P1 = synth.make_panel(seed=11, n_bars=24 * 365)
    P15 = synth.make_panel(seed=12, n_bars=4 * 24 * 90, tf="15m")
    prov = run.Provider({"1h": P1, "15m": P15})
    bad = []
    for S_ in R.REG:
        if quick and int(S_["id"][1:]) % 4:
            continue
        panel = prov.get(S_["tf"])
        cut = panel.cut(int(panel.n * 0.7))
        T_ = cut.n
        syms = [x for x in R.UNIVERSE[S_["uni"]] if x in panel.assets]
        ok = True
        if S_["mode"] == "event":
            a, b = sigs_for(S_, panel), sigs_for(S_, cut)
            for s in syms:
                for f in ("long", "short"):
                    ok &= bool((getattr(a[s], f)[:T_] == getattr(b[s], f)).all())
                for f in ("sl_long", "sl_short", "tp_long", "tp_short", "exit_long", "exit_short"):
                    x, y = getattr(a[s], f), getattr(b[s], f)
                    if x is not None:
                        ok &= eq_nan(np.asarray(x, float)[:T_], np.asarray(y, float))
        else:
            Wa = T.WEIGHTS[S_["tpl"]](panel, syms, S_["p"])
            Wb = T.WEIGHTS[S_["tpl"]](cut, syms, S_["p"])
            ok = eq_nan(Wa[:T_], Wb)
        if not ok:
            bad.append(S_["id"])
    check("signals/weights at t depend only on bars <= t", not bad, f"violations={bad}")


# ------------------------------------------------------------------------------------------------ 3-5. engine
def mk_asset(o, h, l, c, fund=None, tfm=60):
    n = len(c)
    ts = (np.arange(n) * tfm * 60_000 + 1_700_000_000_000).astype(np.int64)
    f = np.zeros(n) if fund is None else np.asarray(fund, float)
    return Asset("TESTUSDT", ts, np.array(o, float), np.array(h, float), np.array(l, float), np.array(c, float), np.ones(n) * 100, None,
                 f, np.full(n, np.nan), np.full(n, np.nan), fund is not None, tfm)


def one(a, side, stop, tp=None, t=1, ex=None):
    n = len(a.c)
    L = np.zeros(n, bool); S_ = np.zeros(n, bool)
    (L if side == 1 else S_)[t] = True
    slL = np.full(n, np.nan); slS = np.full(n, np.nan)
    (slL if side == 1 else slS)[t] = stop
    sg = T.Sig(L, S_, slL, slS)
    if tp is not None:
        arr = np.full(n, np.nan); arr[t] = tp
        sg.tp_long, sg.tp_short = arr, arr
    ex = ex or {}
    base = dict(max_cost_R=None, min_risk_bps=1)
    base.update(ex)
    return E.simulate_symbol(a, sg, base, E.Costs())


def t_known_answers():
    print("[3] known answers (hand-computed), long and short")
    C = E.Costs()
    fee, slip, ss = C.fee_bps / 1e4, C.slip_bps / 1e4, C.stop_slip_bps / 1e4
    D = lambda *cols: [[x[0]] + list(x) for x in cols]          # prepend a dummy bar 0 (the engine never trades a bar-0 signal)
    # bar1 = signal bar (close 100), bar2 = entry open 100, stop 98 is hit in bar 4 (low 97.5)
    o, h, l, c = D([100, 100, 100.5, 100.2, 99, 99, 99], [101, 101, 101, 100.9, 99.5, 99.5, 99.5],
                   [99, 99.5, 99.8, 97.5, 98.5, 98.5, 98.5], [100, 100.6, 100.4, 98.2, 99, 99, 99])
    tr = one(mk_asset(o, h, l, c), 1, 98.0)
    ep = 100 * (1 + slip)
    exp = (98.0 * (1 - slip - ss)) / ep - 1 - 2 * fee
    check("long stop: fill at stop less stop+side slippage, ret formula", len(tr) == 1 and abs(tr[0]["ret"] - exp) < 1e-12 and tr[0]["reason"] == "stop" and tr[0]["exit_bar"] == 4,
          f"ret={tr[0]['ret']:.6f} exp={exp:.6f}" if tr else "no trade")
    o2, h2, l2, c2 = D([100, 100, 99.5, 99.8, 101, 101, 101], [101, 100.5, 100.2, 102.5, 101.5, 101.5, 101.5],
                       [99, 99, 99, 99.1, 100.5, 100.5, 100.5], [100, 99.4, 99.6, 101.8, 101, 101, 101])
    tr2 = one(mk_asset(o2, h2, l2, c2), -1, 102.0)
    ep2 = 100 * (1 - slip)
    exp2 = -((102.0 * (1 + slip + ss)) / ep2 - 1) - 2 * fee
    check("short stop: ret formula (mirror)", len(tr2) == 1 and abs(tr2[0]["ret"] - exp2) < 1e-12 and tr2[0]["reason"] == "stop", f"ret={tr2[0]['ret']:.6f} exp={exp2:.6f}" if tr2 else "no trade")
    o3, h3, l3, c3 = D([100, 100, 101, 103, 103], [100.5, 101, 102, 105, 104], [99.5, 99.5, 100.5, 102.5, 102], [100, 100.8, 101.8, 104, 103])
    tr3 = one(mk_asset(o3, h3, l3, c3), 1, 98.0, tp=104.0)
    exp3 = 104.0 * (1 - slip) / (100 * (1 + slip)) - 1 - 2 * fee
    check("long TP: fills at the limit less side slippage (conservative), no stop slippage", len(tr3) == 1 and tr3[0]["reason"] == "tp" and abs(tr3[0]["ret"] - exp3) < 1e-12,
          f"ret={tr3[0]['ret']:.6f} exp={exp3:.6f}" if tr3 else "no trade")
    o4, h4, l4, c4 = D([100, 100, 100], [100.5, 106, 100], [99.5, 97, 100], [100, 101, 100])
    tr4 = one(mk_asset(o4, h4, l4, c4), 1, 98.0, tp=105.0)
    check("stop and target inside the same bar: stop first", len(tr4) == 1 and tr4[0]["reason"] == "stop")
    o5, h5, l5, c5 = D([100, 100, 100.2, 95], [100.5, 100.5, 100.4, 96], [99.5, 99.7, 99.9, 94], [100, 100.2, 100.1, 95.5])
    tr5 = one(mk_asset(o5, h5, l5, c5), 1, 98.0)
    check("gap-through: fills at the open (not at the stop)", len(tr5) == 1 and tr5[0]["reason"] == "stop_gap" and abs(tr5[0]["exit_px"] - 95 * (1 - slip - ss)) < 1e-9)
    flat = D([100] * 8, [100.1] * 8, [99.9] * 8, [100] * 8)
    fnd = [0, 0, 0, 0, 0.001, 0, 0, 0, 0]
    trl = one(mk_asset(*flat, fund=fnd), 1, 95.0, ex=dict(max_hold=5))
    trs = one(mk_asset(*flat, fund=fnd), -1, 105.0, ex=dict(max_hold=5))
    check("funding: long pays +10 bps, short receives (settlement inside the hold)", len(trl) == 1 and len(trs) == 1 and abs(trl[0]["fund"] - 0.001) < 1e-12 and abs(trs[0]["fund"] + 0.001) < 1e-12,
          f"long={trl[0]['fund']:.4f} short={trs[0]['fund']:.4f}" if trl and trs else "no trade")
    fnd2 = [0, 0, 0, 0, 0, 0, 0, 0.5, 0]
    trx = one(mk_asset(*flat, fund=fnd2), 1, 95.0, ex=dict(max_hold=3))
    check("funding after the exit is not charged", len(trx) == 1 and abs(trx[0]["fund"]) < 1e-12)
    trt = one(mk_asset(*flat), 1, 95.0, ex=dict(max_hold=3))
    check("time exit fills at the NEXT open after max_hold bars", len(trt) == 1 and trt[0]["reason"] == "time" and trt[0]["exit_bar"] == 5 and trt[0]["hold"] == 4)
    check("wrong-side stop is refused", len(one(mk_asset(*flat), 1, 101.0)) == 0)
    check("NaN stop is refused (no stopless entries)", len(one(mk_asset(*flat), 1, np.nan)) == 0)
    check("cost gate refuses cost_R > cap (11 bps vs 20 bps risk = 0.55R)", len(one(mk_asset(*flat), 1, 99.8, ex=dict(max_cost_R=0.25, min_risk_bps=1))) == 0)
    allt = tr + tr2 + tr3 + tr5 + trl + trs + trt
    ok = bool(allt) and all(len(t["cum"]) == t["hold"] and abs(t["cum"][-1] - t["ret"]) < 1e-12 for t in allt)
    check("MTM path ends at the net return and has one entry per held bar", ok)


def t_identity():
    print("[4] accounting identity on pooled books")
    P = synth.make_panel(seed=21, n_bars=24 * 365)
    prov = run.Provider({"1h": P})
    ok, worst = True, 0.0
    for sid in ["A02", "A09", "D01", "C02", "E02", "F07", "G03", "H03"]:
        sim = run.simulate(R.by_id(sid), prov)
        df, eq = sim["df"], sim["eq"]
        if len(df) == 0:
            continue
        diff = abs((eq[-1] - 1.0) - df["pnl_abs"].sum())
        worst = max(worst, diff)
        ok &= diff < 1e-9
    check("eq[-1] - INIT == sum(pnl) for event books", ok, f"worst={worst:.2e}")
    # cost-stress algebra reproduces the engine's own net return to second order
    sim = run.simulate(R.by_id("A02"), prov)
    df = sim["df"]
    cs = S.cost_stress(df, 11.0)
    net_engine = df["ret"].mean() * 1e4
    check("cost_stress(rt=11) == engine net expectancy (<=2 bps)", abs(cs["rt11"]["exp_bps"] - net_engine) <= 2.0, f"stress={cs['rt11']['exp_bps']:.2f} engine={net_engine:.2f}")


def t_weights():
    print("[5] weights engine known answer")
    n = 10
    ts = (np.arange(n) * 3_600_000 + 1_700_000_000_000).astype(np.int64)
    o1 = 100 * np.cumprod(np.r_[1, np.full(n - 1, 1.01)]); o2 = 100 * np.cumprod(np.r_[1, np.full(n - 1, 0.99)])
    mk = lambda o: Asset("X", ts, o, o, o, o, np.ones(n), None, np.zeros(n), np.full(n, np.nan), np.full(n, np.nan), False, 60)
    P = Panel(ts, "1h", {"AUSDT": mk(o1), "BUSDT": mk(o2)}, ["AUSDT", "BUSDT"])
    W = np.full((n, 2), np.nan); W[0] = [0.5, -0.5]
    res = E.run_weights(P, ["AUSDT", "BUSDT"], W, E.Costs(fee_bps=0, slip_bps=0))
    # bar 1 holds 0.5 A / -0.5 B: pnl = 0.5*0.01 + 0.5*0.01 = 1%
    check("zero-cost L/S one-bar P&L = +1.00%", abs(res["r"][1] - 0.01) < 1e-12, f"{res['r'][1]:.6f}")
    res2 = E.run_weights(P, ["AUSDT", "BUSDT"], W, E.Costs(fee_bps=5, slip_bps=0.5))
    check("turnover cost = gross traded x side cost", abs(res2["cost"][1] - 1.0 * 5.5e-4) < 1e-12, f"{res2['cost'][1]:.6e}")
    W2 = W.copy(); W2[1] = [0.5, -0.5]
    res3 = E.run_weights(P, ["AUSDT", "BUSDT"], W2, E.Costs(fee_bps=5, slip_bps=0.5), band=0.2)
    check("band suppresses a re-trade of drifted weights", res3["turn"][2] == 0.0)


# ------------------------------------------------------------------------------------------------ 6. stats
def t_stats():
    print("[6] statistics battery behaviour")
    rng = np.random.default_rng(0)
    noise = rng.normal(0, 0.01, (1500, 30))
    pb = S.cscv_pbo(noise)
    check("CSCV-PBO on pure noise is near 0.5", 0.3 <= pb["pbo"] <= 0.7, f"pbo={pb['pbo']:.2f}")
    rc0 = S.reality_check(noise[:, :20])
    check("White RC / SPA on noise do not reject", rc0["rc_p"] > 0.05 and rc0["spa_p"] > 0.05, f"rc={rc0['rc_p']:.2f} spa={rc0['spa_p']:.2f}")
    sig = noise[:, :20].copy(); sig[:, 3] += 0.0012
    rc1 = S.reality_check(sig)
    check("White RC rejects a planted drift (~0.12 sigma/day)", rc1["rc_p"] < 0.1, f"rc={rc1['rc_p']:.3f}")
    check("PSR(0)=0.5", abs(S.psr(0.0, 500) - 0.5) < 1e-9)
    check("DSR falls as trials rise", S.dsr(0.08, 500, 0, 3, 1000) < S.dsr(0.08, 500, 0, 3, 5))
    check("Ljung-Box flags AR(1)", S.ljung_box(np.convolve(rng.normal(size=800), [1, 0.8], "same"))["p"] < 0.01)
    x = rng.normal(0, 0.01, 2000); y = 0.5 * x + rng.normal(0, 0.005, 2000)
    hb = S.hac_alpha_beta(y, x)
    check("HAC beta recovers 0.5", abs(hb["beta"] - 0.5) < 0.05, f"beta={hb['beta']:.3f}")
    d = rng.normal(0.0005, 0.02, 800)
    m = S.equity_metrics(d)
    check("equity metrics keys", all(k in m for k in ("sharpe", "sortino", "calmar", "ulcer", "cvar95", "max_dd")))
    pos = np.zeros((3000, 1)); ret = rng.normal(0, 0.01, (3000, 1)); pos[::2] = 1
    tn = S.timing_null(pos, ret)
    check("timing null does not flag random timing", tn["p"] > 0.05, f"p={tn['p']:.2f}")
    pos2 = np.sign(ret)                                                       # perfect-foresight placebo => must be flagged
    check("timing null flags perfect foresight", S.timing_null(pos2, ret)["p"] < 0.05)


# ------------------------------------------------------------------------------------------------ 7. null calibration
def t_null(n_seeds):
    print(f"[7] strategy null calibration ({n_seeds} seeds, arithmetic-martingale synthetic, no edge by construction)")
    ids = ["A01", "A02", "A10", "C02", "D01", "D08", "E02", "F01", "G01", "G03", "B01", "B03", "B10"]
    ex = {i: [] for i in ids}; g1 = {i: 0 for i in ids}; joint = 0; tot = 0
    for sd in range(n_seeds):
        prov = run.Provider({"1h": synth.make_panel(seed=31000 + sd, n_bars=24 * 365 * 2)})
        for i in ids:
            r = run.run_strategy(i, prov, synthetic=True)
            t = r["metrics"].get("trade", {})
            if t.get("n", 0) >= 10:
                ex[i].append(t["expectancy_bps"])
            g1[i] += bool(r["gates"]["G1"]["ok"])
            fails = [k for k in r["metrics"]["verdict"]["failed"] if k != "G10"]
            joint += (not fails) and t.get("n", 0) >= 10
            tot += 1
    means = {i: float(np.mean(v)) if v else np.nan for i, v in ex.items()}
    allm = np.nanmean(list(means.values()))
    check("mean net expectancy over null seeds is <= +15 bps for every sampled strategy (expect ~ -cost)", all((m <= 15 or np.isnan(m)) for m in means.values()), "means(bps)=" + ", ".join(f"{k}:{v:.0f}" for k, v in means.items()))
    rate = sum(g1.values()) / (len(ids) * n_seeds)
    check("G1 false-pass rate on null <= 15%", rate <= 0.15, f"G1 false-pass={rate:.1%} (nominal one-sided 5%)")
    check("joint gate set (G1-G9, G11) false-pass on null == 0", joint == 0, f"joint false-pass={joint}/{tot}")


# ------------------------------------------------------------------------------------------------ 8. planted edges
def t_planted(n_seeds):
    print("[8] planted-edge power check (does the pipeline see an edge that is really there?)")
    def avg(sid, **kw):
        vals = []
        for sd in range(n_seeds):
            prov = run.Provider({"1h": synth.make_panel(seed=41000 + sd, n_bars=24 * 365 * 2, **kw)})
            r = run.run_strategy(sid, prov, synthetic=True)
            t = r["metrics"].get("trade", {})
            if t.get("n", 0) >= 10:
                vals.append(t["expectancy_bps"])
        return float(np.mean(vals)) if vals else np.nan
    for sid, kw, lab in [("A10", dict(trend=0.03), "planted trend regimes"), ("A02", dict(trend=0.03), "planted trend regimes"),
                         ("F11", dict(ou=0.03), "planted mean reversion"), ("B03", dict(xs_mom=0.05), "planted cross-sectional drift (daily, 30d lookback)"),
                         ("B02", dict(xs_mom=0.05), "planted cross-sectional drift (risk-adj, 180h lookback)")]:
        null_m, pl = avg(sid), avg(sid, **kw)
        check(f"{sid} sees {lab}", (pl == pl) and (pl > null_m + 5), f"null={null_m:.1f} bps, planted={pl:.1f} bps")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--quick", action="store_true")
    ap.add_argument("--null-seeds", type=int, default=8)
    a = ap.parse_args()
    t0 = time.time()
    t_registry(); t_truncation(a.quick); t_known_answers(); t_identity(); t_weights(); t_stats()
    t_null(3 if a.quick else a.null_seeds)
    t_planted(2 if a.quick else 4)
    print(f"\n{PASSES} passed, {len(FAILS)} failed in {time.time() - t0:.0f}s (SYNTHETIC data only; no performance claim)")
    if FAILS:
        print("FAILED:", FAILS)
        sys.exit(1)
