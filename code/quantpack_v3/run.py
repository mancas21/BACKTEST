"""run.py - orchestration: build signals -> engine -> portfolio -> statistics battery -> JSON artifact.

    python run.py list
    python run.py run A02 --data-dir /path/to/backtest/data [--until 2025-10-01] [--rt 11] [--grid] [--out results_v3]
    python run.py run A02 --synthetic            # self-test data; artifacts carry synthetic=true and NEVER a performance claim
    python run.py all  --data-dir ... --grid     # all 100, writes one JSON per strategy + summary.csv
    python run.py prereg                         # writes PREREG.json (hashes of pack + gates + dates) to commit BEFORE running

Numbers are read from the artifact only (REGLA 0 of the repo): every result file carries run_id = sha256(pack bytes + spec + costs + data fingerprint)[:16].
"""
from __future__ import annotations
import argparse, glob, hashlib, json, os, sys, time
import numpy as np
import pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import registry as R
import templates as T
import engine as E
import stats as S
from core import load_panel, Panel, logret

DAY = 86_400_000
LEDGER_TRIALS_DEFAULT = 200      # lower bound from STRATEGY_GENERATION_PROMPT.md ("200+ strategies"); override with --ledger-trials
FREEZE_DATE = "2026-11-29"
PHASES = dict(dev_end="2025-10-01", val_start="2025-11-01", holdout="forward data only (> pack freeze date)")


class Provider:
    """Hands out panels per timeframe; coarser timeframes are resampled from the finest base available."""
    def __init__(self, bases, fp="synthetic"):
        self.bases, self.cache, self.fp = bases, {}, fp

    def get(self, tf, until_ts=None):
        key = (tf, until_ts)
        if key in self.cache:
            return self.cache[key]
        if tf in self.bases:
            P = self.bases[tf]
        else:
            tfm = R.TF_MIN[tf]
            cands = [b for b in self.bases.values() if tfm % b.tf_min == 0]
            if not cands:
                raise KeyError(f"no base panel can produce {tf}")
            base = max(cands, key=lambda b: b.tf_min)
            P = base.resample(tf)
        if until_ts is not None:
            T_ = int(np.searchsorted(P.ts, until_ts))
            P = P.cut(T_)
        self.cache[key] = P
        return P


def data_provider(data_dir, tfs=("15m", "1h")):
    syms = sorted(set(R.LIQ12) | set(R.FLOW7))
    bases, h = {}, hashlib.sha256()
    for tf in tfs:
        d = os.path.join(data_dir, f"binance_klines_{tf}")
        if not os.path.isdir(d):
            continue
        try:
            bases[tf] = load_panel(data_dir, tf, syms, need_taker=True)
        except FileNotFoundError:
            continue
        for p in sorted(glob.glob(os.path.join(d, "*.csv"))):
            with open(p, "rb") as f:
                h.update(hashlib.sha256(f.read()).digest())
    if not bases:
        raise FileNotFoundError(f"no klines under {data_dir}")
    return Provider(bases, fp=h.hexdigest()[:16])


def pack_hash():
    h = hashlib.sha256()
    for f in ["core.py", "templates.py", "engine.py", "stats.py", "registry.py"]:
        with open(os.path.join(HERE, f), "rb") as fh:
            h.update(fh.read())
    return h.hexdigest()


def jsonable(o):
    if isinstance(o, dict):
        return {str(k): jsonable(v) for k, v in o.items()}
    if isinstance(o, (list, tuple)):
        return [jsonable(v) for v in o]
    if isinstance(o, (np.floating, float)):
        return None if (o != o or o in (np.inf, -np.inf)) else float(o)
    if isinstance(o, (np.integer,)):
        return int(o)
    if isinstance(o, (np.bool_,)):
        return bool(o)
    if isinstance(o, np.ndarray):
        return jsonable(o.tolist())
    return o


# ------------------------------------------------------------------------------------------------ single run
def _daily_from_eq(eq, ts):
    ret, days = E.to_daily(eq, ts)
    return ret, days


def _bench(panel, days):
    btc = panel.assets.get("BTCUSDT")
    if btc is None:
        return None
    s = pd.Series(btc.c).groupby((panel.ts // DAY).astype(np.int64)).last().pct_change()
    return s.reindex(days).to_numpy()


def _weights_df(res, ts):
    """Observation unit for weights-mode books = one invested UTC week (calendar blocks, independent of rebalance triggers)."""
    wk = (np.asarray(ts) // (7 * DAY)).astype(np.int64)
    rows = []
    for k in np.unique(wk):
        m = np.flatnonzero(wk == k)
        a, b = m[0], m[-1]
        gw = np.abs(res["w"][m]).sum(axis=1)
        if gw.mean() < 1e-6:
            continue
        r = res["r"][m]
        cum = np.cumprod(1 + r) - 1
        rows.append(dict(sym="PORT", entry_ts=int(ts[a]), exit_ts=int(ts[b]), ret=float(cum[-1]), mid_ret=float(res["gross"][m].sum()),
                         fund=float(-res["fund"][m].sum()), cost=float(res["cost"][m].sum()), pnl_eq=float(cum[-1]),
                         w=float(gw.mean()), mae=float(max(0.0, -cum.min()))))
    if not rows:
        return pd.DataFrame(columns=["sym", "entry_ts", "exit_ts", "ret", "mid_ret", "fund", "cost", "pnl_eq", "w", "mae"])
    return pd.DataFrame(rows)


def simulate(S_, prov, rt_bps=11.0, overrides=None, until_ts=None):
    """Returns dict(kind, panel, syms, eq|r, df, pos, ret_cc, daily, days)."""
    panel = prov.get(S_["tf"], until_ts)
    p = dict(S_["p"])
    p.update(overrides or {})
    syms = [s for s in R.UNIVERSE[S_["uni"]] if s in panel.assets]
    costs = E.Costs.for_rt(rt_bps)
    if S_["mode"] == "event":
        X = T.Ctx(panel)
        fn = T.EVENT[S_["tpl"]]
        def sigfn(a):
            return T.apply_filters(fn(a, X, p), a, X, S_["f"], S_["side"])
        ex = dict(S_["x"])
        ex["stop_atr_hint"] = p.get("stop_atr", 2.0)
        trades = E.run_event_symbols(panel, syms, sigfn, ex, costs)
        pf = E.portfolio(trades, panel.n, panel.ts, S_["sz"], syms)
        C = np.column_stack([panel[s].c for s in syms])
        ret_cc = np.vstack([np.full((1, len(syms)), np.nan), C[1:] / C[:-1] - 1])
        daily, days = E.to_daily(pf["eq"], panel.ts)
        return dict(kind="event", panel=panel, syms=syms, df=pf["df"], pos=pf["pos"], ret_cc=ret_cc, daily=daily, days=days, eq=pf["eq"])
    W = T.WEIGHTS[S_["tpl"]](panel, syms, p)
    res = E.run_weights(panel, syms, W, costs, band=S_["sz"].get("band", 0.0), gross_cap=S_["sz"].get("gross_cap"))
    df = _weights_df(res, panel.ts)
    daily, days = E.to_daily_returns_from_r(res["r"], panel.ts)
    return dict(kind="weights", panel=panel, syms=syms, df=df, pos=res["w"], ret_cc=res["ret_oo"], daily=daily, days=days, eq=res["eq"])


def total_configs():
    return sum(len(R.star_grid(s)) for s in R.REG)


def run_strategy(sid, prov, rt_bps=11.0, grid=False, until=None, ledger_trials=LEDGER_TRIALS_DEFAULT, synthetic=False, verbose=False):
    S_ = R.by_id(sid)
    until_ts = int(pd.Timestamp(until, tz="UTC").timestamp() * 1000) if until else None
    t0 = time.time()
    sim = simulate(S_, prov, rt_bps, until_ts=until_ts)
    panel, df = sim["panel"], sim["df"]
    bench = _bench(panel, sim["days"])
    gridM = None
    if grid:
        cols = []
        for label, ov in R.star_grid(S_):
            s2 = sim if not ov else simulate(S_, prov, rt_bps, overrides=ov, until_ts=until_ts)
            cols.append(s2["daily"][-len(sim["daily"]):])
        L = min(len(c) for c in cols)
        gridM = np.column_stack([c[-L:] for c in cols])
    n_trials = ledger_trials + total_configs()
    gs = S.gate_sheet(df, sim["daily"], bench, pos=sim["pos"], ret_cc=sim["ret_cc"], rt_base=rt_bps, sizing=S_["sz"], n_trials=n_trials,
                      grid_M=gridM, grid_D=gridM, pre_registered=False, holdout_locked=False,
                      syms=(["PORT"] if sim["kind"] == "weights" else sim["syms"]),
                      min_per_symbol=(0 if sim["kind"] == "weights" else 30))
    # cost scenarios at the declared levels
    spec = {k: S_[k] for k in ("id", "tpl", "tf", "uni", "side", "p", "f", "x", "sz", "mode")}
    rid = hashlib.sha256((pack_hash() + json.dumps(jsonable(spec), sort_keys=True) + f"rt={rt_bps}|until={until}|fp={prov.fp}|syn={synthetic}").encode()).hexdigest()[:16]
    out = dict(id=sid, run_id=("SYN-" if synthetic else "") + rid, synthetic=synthetic, rt_bps=rt_bps, until=until, symbols=sim["syms"],
               n_bars=int(panel.n), elapsed_s=round(time.time() - t0, 2), design=R.design_arith(S_, rt_bps), phases=PHASES,
               gates=gs["gates"], metrics=gs["metrics"], grid_configs=(len(R.star_grid(S_)) if grid else 0),
               caveats=["pre_registered/holdout flags are False until PREREG.json is committed before the run",
                        "n_trials = ledger_trials + registry star-grid configs; set --ledger-trials from results/_trial_ledger.json"])
    return jsonable(out)


def fmt(r):
    g, m = r["gates"], r["metrics"]
    t = m.get("trade", {})
    return (f"{r['id']} run_id={r['run_id']} n={t.get('n')} exp={t.get('expectancy_bps')} bps pf={t.get('pf')} "
            f"G1={g['G1']['ok']} G2={g['G2']['ok']} G3={g['G3']['ok']} G4={g['G4'].get('ok')} G5={g['G5']['ok']} G6={g['G6'].get('ok')} "
            f"G7={g['G7']['ok']} G8={g['G8'].get('ok')} G9={g['G9']['ok']} G10={g['G10']['ok']} G11={g['G11'].get('ok')}")


def prereg(out="PREREG.json"):
    spec = jsonable(R.REG)
    gates = dict(G1="boot lb95 expectancy>0 bps & PF>1.2", G2="n>=100, >=30/symbol", G3="purged 70/30 + 5 folds >=70% PF>1", G4="exit-month buckets",
                 G5="alpha t>2 (directional: beat vol-matched B&H)", G6="top5%/best month/best week removal >0", G7="DSR>0.95 with n_trials (gating); PBO/RC/SPA reported, alt_route_ok = PBO<0.5 and SPA p<0.05",
                 G8="PF>1 at 2x cost; breakeven >= 2x cost", G9="P95 MTM maxDD<=35%, leverage declared, no liquidation touch", G10="this file committed before run",
                 G11="win rate>=75% needs >=5pp over breakeven")
    doc = dict(freeze_date=FREEZE_DATE, pack_sha256=pack_hash(), registry_sha256=hashlib.sha256(json.dumps(spec, sort_keys=True).encode()).hexdigest(),
               n_strategies=len(R.REG), n_configs=total_configs(), gates=gates, phases=PHASES, costs=dict(rt_bps=[11, 14, 22], funding="own settlement instants"),
               rule="Commit this file BEFORE any real-data run. DEV < 2025-10-01 is for tuning; every neighbour must pass; the forward holdout is queried once per strategy and counted.")
    with open(out, "w") as f:
        json.dump(doc, f, indent=1)
    return doc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["list", "run", "all", "prereg"])
    ap.add_argument("id", nargs="?")
    ap.add_argument("--data-dir")
    ap.add_argument("--synthetic", action="store_true")
    ap.add_argument("--until")
    ap.add_argument("--rt", type=float, default=11.0)
    ap.add_argument("--grid", action="store_true")
    ap.add_argument("--out", default="results_v3")
    ap.add_argument("--ledger-trials", type=int, default=LEDGER_TRIALS_DEFAULT)
    a = ap.parse_args()
    if a.cmd == "list":
        for s in R.REG:
            print(f"{s['id']}  {s['mode']:7s} {s['tpl']:22s} {s['tf']:3s} {s['uni']:6s} {s['name']}")
        return
    if a.cmd == "prereg":
        print(json.dumps(prereg(), indent=1)[:600])
        return
    if a.synthetic:
        import synth
        bases = {"1h": synth.make_panel(seed=1, n_bars=24 * 365 * 2), "15m": synth.make_panel(seed=2, n_bars=4 * 24 * 200, tf="15m")}
        prov = Provider(bases, fp="synthetic")
    else:
        prov = data_provider(a.data_dir)
    os.makedirs(a.out, exist_ok=True)
    ids = [a.id] if a.cmd == "run" else [s["id"] for s in R.REG]
    rows = []
    for sid in ids:
        r = run_strategy(sid, prov, a.rt, a.grid, a.until, a.ledger_trials, a.synthetic)
        with open(os.path.join(a.out, f"{r['run_id']}_{sid}.json"), "w") as f:
            json.dump(r, f, indent=1)
        print(fmt(r), flush=True)
        t = r["metrics"].get("trade", {})
        rows.append(dict(id=sid, run_id=r["run_id"], n=t.get("n"), exp_bps=t.get("expectancy_bps"), pf=t.get("pf"),
                         passed=",".join(r["metrics"]["verdict"]["passed"]), failed=",".join(r["metrics"]["verdict"]["failed"])))
    pd.DataFrame(rows).to_csv(os.path.join(a.out, "summary.csv"), index=False)


if __name__ == "__main__":
    main()
