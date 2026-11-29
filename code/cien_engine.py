#!/usr/bin/env python
"""cien_engine.py -- port of the 100-strategy pack in code/cien_source.md
(sha256 70048b302cbe52311a6902176407a6b13b7b982f1076c485ce2f92bd6b5f6c79).

VALIDATION-FIRST: `python code/cien_engine.py` must print ALL PASS before any
real-data run. Corrections vs the attached reference (all audit-visible):
  * accounting invariant ASSERTED from independent USD cash flows per fill
    (the reference had `or True` and a zero-returning `_sum_pnl_usd` placeholder)
  * taker column `taker_buy_base` (real Binance field) with declared fallbacks
  * sizing WITHOUT the extra `/entry_fill` (double-division bug)
  * funding rate/settle arrays loaded from data/binance_funding and ACCUMULATED
    per bar (F2), charged on both sides of the position
  * HOST_IDS fail loudly -- no fabricated routing to xs/pair/grid engines

Only CATALOG ids are runnable. N of 100 is reported honestly in the campaign.
"""
from __future__ import annotations
import json, os
import numpy as np, pandas as pd

ENGINE_VERSION = "cien-2"
SOURCE_SHA256 = "70048b302cbe52311a6902176407a6b13b7b982f1076c485ce2f92bd6b5f6c79"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
INIT = 10_000.0
FEE_BPS, SLIP_BPS = 5.0, 0.5
COSTS = {"repo": (FEE_BPS / 1e4, SLIP_BPS / 1e4), "zero": (0.0, 0.0)}

# ---------- indicadores (idénticos a la fuente, barra cerrada, sin lookahead) ----------
def sma(s, n): return s.rolling(n).mean()
def ema(s, n): return s.ewm(span=n, adjust=False).mean()
def atr(df, n=14):
    pc = df.close.shift(1)
    tr = pd.concat([df.high - df.low, (df.high - pc).abs(), (df.low - pc).abs()], axis=1).max(axis=1)
    return tr.ewm(alpha=1 / n, adjust=False).mean()
def ret(s, n): return s / s.shift(n) - 1
def zsc(s, n): return (s - s.rolling(n).mean()) / s.rolling(n).std()
def rmax(s, n): return s.rolling(n).max()
def pctile(s, n): return s.rolling(n).apply(lambda x: (x[-1] > x[:-1]).mean(), raw=True)
def lslope(s, n): return s.rolling(n).apply(lambda x: np.polyfit(np.arange(len(x)), x, 1)[0], raw=True)
def er(s, n): return (s - s.shift(n)).abs() / s.diff().abs().rolling(n).sum()
def rvwap(df, n):
    tp = (df.high + df.low + df.close) / 3
    return (tp * df.volume).rolling(n).sum() / df.volume.rolling(n).sum()

def _taker_base(df):
    for c in ("taker_buy_base", "taker_buy_base_volume", "taker_buy_quote"):
        if c in df.columns:
            return df[c].to_numpy(float)
    return df["volume"].to_numpy(float) * 0.5   # declared fallback

def imb(df):
    tb = _taker_base(df); v = df["volume"].to_numpy(float)
    return (2 * tb - v) / np.where(v == 0, np.nan, v)

def funding_arrays(symbol, bar_ms):
    """Real settlements -> (rate per bar accumulated, is_settle mask)."""
    p = os.path.join(ROOT, "data", "binance_funding", f"{symbol}_funding.json")
    if not os.path.exists(p):
        return None, None
    try:
        recs = json.load(open(p, encoding="utf-8"))
    except Exception:
        return None, None
    rate = np.zeros(len(bar_ms)); settle = np.zeros(len(bar_ms), bool)
    for x in recs:
        j = int(np.searchsorted(bar_ms, int(x["t"]), side="left"))
        if j < len(bar_ms):
            settle[j] = True; rate[j] += float(x["r"])   # F2: accumulate
    return rate, settle

def resample_ohlc(df, tf):
    """1h -> 4h/1d, deterministic OHLC aggregation (no lookahead)."""
    d = df.copy()
    d["dt"] = pd.to_datetime(d["open_ts"], unit="ms", utc=True)
    rule = {"4h": "4h", "1d": "1D"}[tf]
    d = d.set_index("dt")
    a = d.resample(rule).agg(open=("open", "first"), high=("high", "max"),
                             low=("low", "min"), close=("close", "last"),
                             volume=("volume", "sum")).dropna()
    # pandas 3.0 keeps variable-resolution DatetimeIndex; .map() can yield int
    # (t.value not callable). Force ns before converting to epoch ms.
    a["open_ts"] = (a.index.astype("datetime64[ns, UTC]").astype("int64") // 10**6)
    return a.reset_index(drop=True)

# ---------- ejecutor auditado ----------
def execute(df, sig, fee, slip, fund=None, settle=None):
    o, h, l, c = (df[k].to_numpy(float) for k in ("open", "high", "low", "close"))
    n = len(df); risk = 0.01
    le = sig["enter_long"]; se = sig["enter_short"]
    lx = sig.get("exit_long", np.zeros(n, bool)); sx = sig.get("exit_short", np.zeros(n, bool))
    sd = sig["stop_dist"]; td = sig.get("target_dist", np.full(n, np.nan))
    mb = sig.get("max_bars", np.zeros(n))
    ts = df["open_ts"].to_numpy()
    cash = INIT; q = 0.0; side = 0; entry_raw = 0.0; entry_fill = 0.0
    stop = 0.0; tgt = np.nan; entry_i = -1; bars = 0
    fund_acc = 0.0; mae = 0.0; entry_cf = 0.0
    eq = np.full(n, INIT); trades = []

    def close(i, px, why):
        nonlocal cash, q, side, fund_acc, mae, entry_cf
        fill = px * (1 - slip) if side > 0 else px * (1 + slip)
        size = abs(q)
        exit_cf = size * fill * (1 - fee) if side > 0 else -size * fill * (1 + fee)
        cash += exit_cf
        notional = size * entry_raw
        net_usd = entry_cf + exit_cf - fund_acc
        gross = side * (px / entry_raw - 1)
        fr = fund_acc / notional if notional else 0.0
        nr = net_usd / notional if notional else 0.0
        trades.append(dict(entry_time=pd.to_datetime(int(ts[entry_i]), unit="ms", utc=True).isoformat(),
                           exit_time=pd.to_datetime(int(ts[i]), unit="ms", utc=True).isoformat(),
                           symbol=str(sig.get("symbol", "SYM")), side=int(side), exit_reason=str(why),
                           gross_ret=float(gross), cost_ret=float(gross - fr - nr),
                           funding_ret=float(fr), mae=float(mae), net_usd=float(net_usd)))
        q = 0.0; side = 0; fund_acc = 0.0; mae = 0.0; entry_cf = 0.0

    for i in range(1, n):
        px = o[i]
        if q != 0 and fund is not None and settle is not None and settle[i] and fund[i] != 0:
            pay = abs(q) * px * fund[i] * side
            cash -= pay; fund_acc += pay
        if q != 0:
            bars += 1
            mae = max(mae, (entry_raw - l[i]) / entry_raw if side > 0
                      else (h[i] - entry_raw) / entry_raw)
            ex = None; why = ""
            if side > 0:
                if lx[i-1]: ex, why = px, "signal"
                elif l[i] <= stop: ex, why = min(px, stop), "stop"
                elif np.isfinite(tgt) and h[i] >= tgt: ex, why = max(px, tgt), "target"
                elif mb[i-1] > 0 and bars >= mb[i-1]: ex, why = px, "time"
            else:
                if sx[i-1]: ex, why = px, "signal"
                elif h[i] >= stop: ex, why = max(px, stop), "stop"
                elif np.isfinite(tgt) and l[i] <= tgt: ex, why = min(px, tgt), "target"
                elif mb[i-1] > 0 and bars >= mb[i-1]: ex, why = px, "time"
            if ex is not None: close(i, ex, why)
        if q == 0:
            stop_d = sd[i-1]
            if le[i-1] and np.isfinite(stop_d) and stop_d > 0:
                side = 1; entry_raw = px; entry_fill = px * (1 + slip)
                size = min(cash * risk / stop_d, cash * (1 - fee) / entry_fill)
                q = size; entry_cf = -size * entry_fill * (1 + fee); cash += entry_cf
                stop = entry_raw - stop_d
                tgt = entry_raw + td[i-1] if np.isfinite(td[i-1]) else np.nan
                entry_i = i; bars = 0
            elif se[i-1] and np.isfinite(stop_d) and stop_d > 0:
                side = -1; entry_raw = px; entry_fill = px * (1 - slip)
                size = min(cash * risk / stop_d, cash * (1 - fee) / entry_fill)
                q = -size; entry_cf = size * entry_fill * (1 - fee); cash += entry_cf
                stop = entry_raw + stop_d
                tgt = entry_raw - td[i-1] if np.isfinite(td[i-1]) else np.nan
                entry_i = i; bars = 0
        eq[i] = cash + q * c[i]
    if q != 0:
        close(n - 1, c[-1], "end_of_data"); eq[-1] = cash

    resid = (eq[-1] - INIT) - sum(t["net_usd"] for t in trades)
    assert abs(resid) < max(1e-6, abs(eq[-1] - INIT) * 1e-9), \
        f"accounting invariant broken: {resid}"
    return dict(eq=eq, trades=trades)

# ---------- señales (fieles a la fuente) ----------
def build_signal(df, p):
    n = len(df); c = df.close
    L = np.zeros(n, bool); S = np.zeros(n, bool)
    XL = np.zeros(n, bool); XS = np.zeros(n, bool)
    stop = np.full(n, np.nan); tgt = np.full(n, np.nan); mb = np.zeros(n)
    a = atr(df).values; fam = p["fam"]
    def setstop(k): stop[:] = np.where(L | S, k * a, np.nan)
    if fam == "mom_skip":
        r = (c.shift(p.get("skip", 0)) / c.shift(p["L"]) - 1).values
        L = r > 0; S = r < 0; XL = S; XS = L; setstop(p.get("k", 3))
    elif fam == "ma_trend":
        m = sma(c, p["L"]); me = sma(c, p["exit"])
        L = (c > m) & (m.diff() > 0); XL = c < me; setstop(p.get("k", 2.5))
    elif fam == "double_mom":
        r1 = ret(c, p["L1"]).values; r2 = ret(c, p["L2"]).values
        L = (r1 > 0) & (r2 > 0); S = (r1 < 0) & (r2 < 0); XL = S; XS = L; setstop(p.get("k", 3))
    elif fam == "slope":
        sl = lslope(c, p["L"]).values; L = sl > 0; S = sl < 0; XL = S; XS = L; setstop(p.get("k", 2))
    elif fam == "er":
        e = er(c, p["L"]).values
        L = (e > p["thr"]) & (c.diff() > 0); XL = e < p["exit"]; setstop(p.get("k", 3))
    elif fam == "zscore_mr":
        z = zsc(c, p["L"]).values; L = z < p["entry"]; XL = z > p["exit"]
        stop[:] = np.where(L, p["stopk"] * a, np.nan)
    elif fam == "ratio_mr":
        r = (c / ema(c, p["L"])).values; L = r < p["entry"]; XL = r > p["exit"]
        stop[:] = np.where(L, (p["entry"] - p["stop"]) * c.values, np.nan)
    elif fam == "percentile_mr":
        pr = pctile(ret(c, 1), p["L"]).values; L = pr < p["thr"]; XL = pr > p["exit"]
        setstop(p.get("k", 2))
    elif fam == "drop_rebound":
        d = (c - c.shift(p["m"])).values; L = d < -p["k"] * a
        tgt[:] = np.where(L, p["tp"] * a, np.nan); stop[:] = np.where(L, p["sl"] * a, np.nan)
        mb[:] = p.get("max", 10)
    elif fam == "weekly_drop":
        r = ret(c, p["L"]).values; L = r < p["thr"]
        tgt[:] = np.where(L, p["tp"] * c.values, np.nan)
        stop[:] = np.where(L, -p["sl"] * c.values, np.nan); mb[:] = p["max"]
    elif fam == "taker_imb":
        im = np.asarray(imb(df), float)
        L = (im > p["thr"]) & (pd.Series(im).rolling(p["sustain"]).min().values > p["thr"])
        XL = im < 0; setstop(2)
    elif fam == "funding_pct":
        f = df["funding_rate"]; pr = pctile(f, p["L"]).values
        S = pr > p["hi"]; XS = pr < p["lo"]; setstop(2)
    elif fam == "funding_z":
        z = zsc(df["funding_rate"], p["L"]).values
        S = z > p["k"]; L = z < -p["k"]; XL = S; XS = L; setstop(3)
    elif fam == "hour_window":
        hr = pd.to_datetime(df["open_ts"], unit="ms", utc=True).dt.hour.values
        L = (hr >= p["start"]) & (hr < p["end"]); XL = hr >= p["end"]; setstop(2)
    elif fam == "inside_bar":
        ph = df.high.shift(1).values; pl = df.low.shift(1).values
        inside = (df.high.values <= ph) & (df.low.values >= pl)
        L = inside & (c.values > ph); S = inside & (c.values < pl)
        stop[:] = np.where(L, pl, np.where(S, ph, np.nan))
    elif fam == "near_high":
        d = (c / rmax(c, p["L"]) - 1).values; L = d > -p["pct"]; XL = d < -2 * p["pct"]
        setstop(3)
    elif fam == "ma_pullback":
        m = sma(c, p["L"]).values
        L = (pd.Series(m).diff().values > 0) & (df.low.values <= m) & (c.values > m)
        XL = c.values < m; setstop(2)
    else:
        raise NotImplementedError(f"familia '{fam}' -> motor host del repo (no implementado)")
    return dict(enter_long=L, enter_short=S, exit_long=XL, exit_short=XS,
                stop_dist=stop, target_dist=tgt, max_bars=mb, symbol=p.get("sym", "SYM"))

# ---------- catálogo: los 18 ids implementados en la fuente ----------
CATALOG = {
 1:dict(fam="mom_skip",sym="BTCUSDT",tf="1d",L=252,skip=21,k=3),
 2:dict(fam="ma_trend",sym="ETHUSDT",tf="4h",L=200,exit=50,k=2.5),
 3:dict(fam="double_mom",sym="SOLUSDT",tf="1d",L1=10,L2=30,k=3),
 4:dict(fam="slope",sym="XRPUSDT",tf="1h",L=50,k=2),
 5:dict(fam="er",sym="BNBUSDT",tf="1d",L=20,thr=0.6,exit=0.3,k=3),
 11:dict(fam="zscore_mr",sym="BTCUSDT",tf="1h",L=100,entry=-2,exit=0,stopk=3.5),
 12:dict(fam="zscore_mr",sym="ETHUSDT",tf="1h",L=50,entry=-2.5,exit=0,stopk=3),
 13:dict(fam="ratio_mr",sym="SOLUSDT",tf="1h",L=20,entry=0.97,exit=1.0,stop=0.94),
 15:dict(fam="drop_rebound",sym="SUIUSDT",tf="1h",k=3,m=3,tp=1.5,sl=2,max=10),
 17:dict(fam="percentile_mr",sym="ARBUSDT",tf="15m",L=100,thr=0.05,exit=0.5,k=2),
 19:dict(fam="weekly_drop",sym="ETHUSDT",tf="1d",L=5,thr=-0.10,tp=0.05,sl=0.08,max=5),
 31:dict(fam="taker_imb",sym="BTCUSDT",tf="1h",thr=0.3,sustain=3),
 41:dict(fam="funding_pct",sym="BTCUSDT",tf="1h",L=500,hi=0.95,lo=0.5),
 46:dict(fam="funding_z",sym="SUIUSDT",tf="1h",L=100,k=2),
 71:dict(fam="hour_window",sym="BTCUSDT",tf="1h",start=13,end=17),
 84:dict(fam="near_high",sym="XRPUSDT",tf="1h",L=90,pct=0.05),
 85:dict(fam="inside_bar",sym="HYPEUSDT",tf="15m"),
 89:dict(fam="ma_pullback",sym="BTCUSDT",tf="4h",L=100),
}
HOST_IDS = sorted(set(range(1, 101)) - set(CATALOG))

def _conc(r):
    if len(r) == 0 or r.sum() == 0: return 0.0
    k = max(5, int(np.ceil(0.05 * len(r))))
    return float(np.sort(r)[::-1][:k].sum() / r.sum() * 100)

# ---------- adapter entry point ----------
def run_symbol(paths, params):
    p = dict(params)
    sid = int(p.pop("id"))
    if sid not in CATALOG:
        raise NotImplementedError(
            f"id={sid} es familia [host ...] del pack; no hay enrutamiento implementado. "
            f"Implementadas: {sorted(CATALOG)}")
    spec = dict(CATALOG[sid]); spec.update(p)
    df = pd.concat([pd.read_csv(x) for x in paths], ignore_index=True)
    df.columns = [str(x).strip().lower() for x in df.columns]
    df["open_ts"] = pd.to_numeric(df["open_ts"]).astype("int64")
    df = df.drop_duplicates("open_ts").sort_values("open_ts").reset_index(drop=True)
    if p.get("resample_to"):
        df = resample_ohlc(df, p["resample_to"])
    for col in ("funding_rate", "settle"):
        if p.get(col) is not None:
            df[col] = p[col]
    # repo regime: real settlements on every perp book (and the funding-signal
    # ids need funding_rate in the frame). Loaded from the canonical JSON that
    # the adapter also hashes into the artifact's inputs (no provenance drift).
    fund, settle = funding_arrays(spec["sym"], df["open_ts"].to_numpy())
    if fund is not None:
        df["funding_rate"] = fund; df["settle"] = settle
    sig = build_signal(df, spec)
    rows = []; m = {}
    for name, (fee, slip) in COSTS.items():
        out = execute(df, sig, fee, slip, fund, settle)
        eq = out["eq"]; tr = out["trades"]
        r = np.array([t["gross_ret"] - t["cost_ret"] - t["funding_ret"] for t in tr])
        gp = r[r > 0].sum(); gl = -r[r < 0].sum()
        net = eq[-1] / INIT - 1
        peak = np.maximum.accumulate(eq); mdd = (eq / peak - 1).min()
        rows.append(dict(id=name, kind="cost", cost=name, net_pct=100 * net,
                         pf=(gp / gl if gl else np.inf), n=len(tr), maxDD_pct=100 * mdd))
        if name == "repo":
            m.update(return_pct=100 * net, profit_factor=(gp / gl if gl else np.inf),
                     n_trades=len(tr), max_dd_pct=100 * mdd,
                     conc_top5_share_pct=_conc(r), trades_v2=tr)
        if name == "zero":
            m["ret_zero_pct"] = 100 * net; m["drag_pp"] = m["ret_zero_pct"] - m["return_pct"]
    m["cost_bp_roundtrip"] = 11.0
    m["runnable_id"] = sid
    return m, {"adapter": "cien", "engine_version": ENGINE_VERSION,
               "source_sha256": SOURCE_SHA256}, rows

# ---------- known answers (reales: next-open, stop-first, gap, short, invariante, coste) ----------
def _bars(rows):
    return pd.DataFrame(rows, columns=["open_ts", "open", "high", "low", "close", "volume"])
def _sig(n, le=None, se=None, lx=None, sx=None, sd=None, td=None, mb=None):
    return dict(enter_long=le if le is not None else np.zeros(n, bool),
                enter_short=se if se is not None else np.zeros(n, bool),
                exit_long=lx if lx is not None else np.zeros(n, bool),
                exit_short=sx if sx is not None else np.zeros(n, bool),
                stop_dist=sd if sd is not None else np.full(n, np.nan),
                target_dist=td if td is not None else np.full(n, np.nan),
                max_bars=mb if mb is not None else np.zeros(n),
                symbol="TEST")
def _known_answers():
    t0 = 1_600_000_000_000; h = 3_600_000; cases = []
    flat = _bars([(t0 + i*h, 100., 101., 99., 100., 1.) for i in range(40)])
    o = execute(flat, _sig(40), *COSTS["repo"])
    cases.append(("flat -> 0 trades", len(o["trades"]) == 0 and abs(o["eq"][-1] - INIT) < 1e-9))
    # long: signal on bar0 -> fill at open of bar1
    d = _bars([(t0, 100., 101., 99., 100., 1.),
               (t0+h, 100., 102., 99., 101., 1.),
               (t0+2*h, 101., 103., 100., 102., 1.)])
    o = execute(d, _sig(3, le=np.array([True, False, False]),
                        lx=np.array([False, False, True]),
                        sd=np.array([2., np.nan, np.nan])), *COSTS["repo"])
    cases.append(("long next-open fill", len(o["trades"]) == 1 and o["trades"][0]["side"] == 1
                  and abs(o["trades"][0]["net_usd"] - (o["eq"][-1] - INIT)) < 1e-6))
    # stop-first tie: signal bar0 -> entry at open bar1 -> both hit at bar2
    d = _bars([(t0, 100., 101., 99., 100., 1.),
               (t0+h, 100., 102., 99., 101., 1.),
               (t0+2*h, 100., 105., 95., 100., 1.)])
    o = execute(d, _sig(3, le=np.array([True, False, False]),
                        sd=np.array([2., np.nan, np.nan]),
                        td=np.array([3., np.nan, np.nan])), *COSTS["repo"])
    cases.append(("stop-first tie", o["trades"][0]["exit_reason"] == "stop"))
    # gap through stop fills at the OPEN of bar2
    d = _bars([(t0, 100., 101., 99., 100., 1.),
               (t0+h, 100., 101., 99., 100., 1.),
               (t0+2*h, 90., 91., 89., 90., 1.)])
    o = execute(d, _sig(3, le=np.array([True, False, False]),
                        sd=np.array([2., np.nan, np.nan])), *COSTS["repo"])
    cases.append(("gap-through at open", o["trades"][0]["exit_reason"] == "stop"
                  and o["trades"][0]["exit_time"] == pd.to_datetime(t0 + 2*h, unit="ms", utc=True).isoformat()))
    # short mirror
    d = _bars([(t0, 100., 101., 99., 100., 1.),
               (t0+h, 100., 101., 95., 96., 1.),
               (t0+2*h, 96., 97., 94., 95., 1.)])
    o = execute(d, _sig(3, se=np.array([False, True, False]),
                        sx=np.array([False, False, True]),
                        sd=np.array([np.nan, 2., np.nan])), *COSTS["repo"])
    cases.append(("short 1 trade", len(o["trades"]) == 1 and o["trades"][0]["side"] == -1))
    # cost ladder: repo net <= zero net on the same signal
    d = _bars([(t0 + i*h, 100. + i, 102. + i, 99. + i, 101. + i, 1.) for i in range(30)])
    sg = _sig(30, le=np.array([i == 0 for i in range(30)]),
              lx=np.array([i == 20 for i in range(30)]),
              sd=np.array([2. if i == 0 else np.nan for i in range(30)]))
    a = execute(d, sg, *COSTS["repo"]); b = execute(d, sg, *COSTS["zero"])
    cases.append(("cost ladder repo <= zero", a["eq"][-1] <= b["eq"][-1] + 1e-9))
    # funding charged (settle at bar 5)
    fd = np.zeros(30); fd[5] = 0.001; st = np.zeros(30, bool); st[5] = True
    a = execute(d, sg, *COSTS["repo"], fund=fd, settle=st)
    b = execute(d, sg, *COSTS["repo"])
    cases.append(("funding reduces equity", a["eq"][-1] < b["eq"][-1]))
    # truncation: first 20 bars reproduce the same first trade
    a = execute(d.iloc[:20].reset_index(drop=True), sg, *COSTS["repo"])
    b = execute(d, sg, *COSTS["repo"])
    cases.append(("truncation causality", len(a["trades"]) == len(b["trades"]) == 1))
    return cases

def _selftest():
    fails = 0
    for name, ok in _known_answers():
        print(("PASS " if ok else "FAIL ") + name); fails += not ok
    print(f"\n{len(_known_answers())} known answers, {fails} FAIL")
    return 1 if fails else 0

if __name__ == "__main__":
    raise SystemExit(_selftest())
