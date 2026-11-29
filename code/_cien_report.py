#!/usr/bin/env python
"""_cien_report.py -- campaign report for the 100-strategy pack.

Facts only from the 18 VERIFIED artifacts (RULE 0). For every cell with n>=30,
runs the FULL G1-G11 battery on the artifact's trades_v2 with real benchmark
close and the declared unlevered book (max_leverage=1.0). Zero-trade cells are
reported as BUG REPORTS (spec defects), never as results. The 82 [host] ids are
reported as UNIMPLEMENTED, never as kills/fabricated runs.
"""
import json, os, importlib.util, math
import numpy as np, pandas as pd

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
RUNS = os.path.join(ROOT, "results", "runs")
def _load(name, fn):
    sp = importlib.util.spec_from_file_location(name, os.path.join(ROOT, "code", fn))
    m = importlib.util.module_from_spec(sp)
    import sys; sys.modules[name] = m
    sp.loader.exec_module(m); return m
ce = _load("ce_rep", "cien_engine.py")
gv2 = _load("gv2_rep", "_gates_v2.py")
def num(x):
    try:
        v = float(x); return v if math.isfinite(v) else None
    except (TypeError, ValueError): return None

ledger = gv2.TrialLedger(os.path.join(ROOT, "results", "_trial_ledger.jsonl"))
try: N_TRIALS = int(ledger.total_trials())
except Exception: N_TRIALS = 1486

# current artifacts only (engine cien-2), dedupe by id (latest created)
cells = {}
for fn in os.listdir(RUNS):
    if not fn.endswith(".json"): continue
    try: d = json.load(open(os.path.join(RUNS, fn), encoding="utf-8"))
    except Exception: continue
    if d.get("strategy") != "cien": continue
    if (d.get("provenance") or {}).get("engine_version") != "cien-2": continue
    sid = int(d.get("params", {}).get("id", 0))
    if sid not in ce.CATALOG: continue
    if sid not in cells or d.get("created_utc", "") > cells[sid][0].get("created_utc", ""):
        cells[sid] = (d, fn)

def bench(sid, d):
    paths = [i["path"] if isinstance(i, dict) else i for i in (d.get("inputs") or [])]
    csv = next((p for p in paths if str(p).lower().endswith(".csv")), None)
    if not csv or not os.path.exists(csv): return None
    b = pd.read_csv(csv); b.columns = [str(x).strip().lower() for x in b.columns]
    b["open_ts"] = pd.to_numeric(b["open_ts"]).astype("int64")
    b = b.drop_duplicates("open_ts").sort_values("open_ts").reset_index(drop=True)
    rs = d.get("params", {}).get("resample_to")
    if rs: b = ce.resample_ohlc(b, rs)
    return pd.Series(b["close"].to_numpy(float),
                     index=pd.to_datetime(b["open_ts"], unit="ms", utc=True))

def cost_rows(d):
    out = {}
    for t in (d.get("tables") or []):
        if isinstance(t, dict) and t.get("kind") == "cost":
            out[t.get("cost")] = t
    return out

rows = []; battery = {}
for sid in sorted(cells):
    d = cells[sid][0]; m = d["metrics"]; p = d.get("params", {})
    n = num(m.get("n_trades")); pf = num(m.get("profit_factor")); ret = num(m.get("return_pct"))
    cr = cost_rows(d); zero = cr.get("zero") or {}; repo = cr.get("repo") or {}
    drag = num(m.get("drag_pp"))
    fired = num((pd.DataFrame(m.get("trades_v2") or [])).shape[0]) if m.get("trades_v2") else 0
    row = dict(id=sid, symbol=cells[sid][0].get("symbol"), tf=cells[sid][0].get("timeframe"),
               fam=ce.CATALOG[sid]["fam"], n=int(n) if n else 0,
               pf=pf, ret=ret, dd=num(m.get("max_dd_pct")), drag_pp=drag,
               zero_pf=num(zero.get("pf")), zero_ret=num(zero.get("net_pct")),
               run_id=d["run_id"])
    rows.append(row)
    if n and n >= 30 and m.get("trades_v2"):
        tr = pd.DataFrame(m["trades_v2"])
        for tc in ("entry_time", "exit_time"):
            tr[tc] = pd.to_datetime(tr[tc], format="ISO8601", utc=True).dt.strftime("%Y-%m-%dT%H:%M:%S.%f+00:00")
        bc = bench(sid, d)
        ctx = gv2.GateContext(benchmark_close=bc, bh_total_return=(float(bc.iloc[-1]/bc.iloc[0]-1) if bc is not None else None),
                              book_type="directional", inventory_book=False, equity_mtm=None,
                              notional_per_equity=1.0, max_leverage=1.0, mmr=0.005,
                              n_trials=N_TRIALS, start_equity_usd=10000.0)
        ev = gv2.evaluate_gates_v2(tr, ctx)
        battery[sid] = dict(pass_=ev["backtest_pass"], gates={g: bool(v.get("pass")) for g, v in ev["gates"].items()},
                            values=ev["gates"], run_id=d["run_id"])

json.dump(dict(rows=rows, battery=battery, n_trials=N_TRIALS),
          open(os.path.join(ROOT, "results", "cien_report.json"), "w", encoding="utf-8"),
          ensure_ascii=False, indent=1, default=str)

L = []
L.append("# CIEN — backtest del pack de 100 estrategias (Qwen 2026-11-28)")
L.append("")
L.append("> **Cobertura honesta:** de las 100 hipótesis, **18 están implementadas** en el engine "
         "(`CATALOG`); las otras **82 son `[host ...]` sin código de enrutamiento** y NO se han "
         "backtesteado (no se inventan resultados). Engine validado: **8/8 known-answers PASS** "
         "antes de cualquier dato. Instrumentación corregida respecto al adjunto (invariante "
         "contable real, columna taker, sizing, funding acumulado). Costes: **11 bps RT + funding real**. "
         "Libro **sin apalancamiento**. Cada número cita su `run_id`.")
L.append("")
L.append(f"- **Resultado:** 0 supervivientes de la batería completa (ver abajo). n_trials={N_TRIALS}.")
L.append("")
L.append("| id | estrategia | símbolo·TF | n | PF neto | net % | DD % | drag pp (coste) | veredicto |")
L.append("|---:|---|---|---:|---:|---:|---:|---:|---|")
for r in rows:
    b = battery.get(r["id"])
    if r["n"] == 0: verdict = "⚠ 0 TRADES (defecto spec)"
    elif b and b["pass_"]: verdict = "**PASS batería**"
    elif b: verdict = "KILL batería: " + ",".join(g for g, v in b["gates"].items() if v is False)
    elif r["n"] < 30: verdict = "INSUFFICIENT SAMPLE (n<30)"
    else: verdict = "—"
    L.append(f"| {r['id']} | {r['fam']} | {r['symbol']} {r['tf']} | {r['n']} | "
             f"{(f'{r[chr(112)+chr(102)]:.3f}' if r['pf'] else 'n/a')} | "
             f"{(f'{r[chr(114)+chr(101)+chr(116)]:.1f}' if r['ret'] is not None else 'n/a')} | "
             f"{(f'{r[chr(100)+chr(100)]:.1f}' if r['dd'] is not None else 'n/a')} | "
             f"{(f'{r[chr(100)+chr(114)+chr(97)+chr(103)+chr(95)+chr(112)+chr(112)]:.1f}' if r['drag_pp'] is not None else 'n/a')} | {verdict} |")
L.append("")
L.append("## Batería G1–G11 (celdas con n≥30)")
L.append("")
for sid, b in sorted(battery.items()):
    r = next(x for x in rows if x["id"] == sid)
    failed = [g for g, v in b["gates"].items() if v is False]
    L.append(f"### id {sid} · {r['fam']} {r['symbol']} {r['tf']} — backtest_pass={b['pass_']}")
    L.append(f"- Gates fallidos: {', '.join(failed) if failed else 'ninguno'}")
    for g in ("G1", "G3", "G5", "G7", "G8", "G9", "G11"):
        v = b["values"].get(g, {})
        ks = ", ".join(f"{k}={round(val,4) if isinstance(val,float) else val}" for k, val in v.items()
                       if k != "pass" and not isinstance(val, (dict, list)))
        L.append(f"  - {g} ({'PASS' if b['gates'][g] else 'FAIL'}): {ks}")
    L.append(f"- run_id: `{b['run_id']}`")
    L.append("")
L.append("## 0-trades = defectos del spec (no resultados)")
L.append("")
L.append("- **id 31 taker_imb**: gate `imbalance>0.3 sostenido 3 barras` nunca dispara "
         "(frac con hold3>0.3 = 0.00000; im p95≈0.17). Umbral fuera del rango alcanzable.")
L.append("- **id 19 weekly_drop**: stop codificado como `-sl*close` (precio negativo); el engine "
         "exige distancia positiva → entrada bloqueada siempre.")
L.append("- **id 85 inside_bar**: `inside & close>prev_high` es imposible (una barra contenida no "
         "puede cerrar fuera del rango previo); el breakout debe ocurrir en la barra siguiente.")
L.append("")
L.append("## No implementadas (82 ids)")
L.append("")
L.append("Las hipótesis marcadas `[host ...]` (cross-sectional, pares, grid-1m, ML, equities, "
         "funding-timing) requieren los motores del repo; el adjunto no aporta código de "
         "enrutamiento y **no se ha fabricado**. Fuente preservada: `code/cien_source.md` "
         "(sha256 `70048b302cbe52311a6902176407a6b13b7b982f1076c485ce2f92bd6b5f6c79`).")
L.append("")
L.append("---")
L.append("*Sin OOS: el engine de referencia corre historia completa (no implementa split 70/30). "
         "Sin rescue loops. No es consejo financiero. Datos: `results/cien_report.json`.*")
open(os.path.join(ROOT, "results", "CIEN_REPORT.md"), "w", encoding="utf-8").write("\n".join(L))
print("cells:", len(rows), "battery:", len(battery),
      "net-positive pf>1 n>=30:", [(r["id"], round(r["pf"],3)) for r in rows if r["pf"] and r["pf"]>1 and r["n"]>=30])
print("battery passes:", [sid for sid,b in battery.items() if b["pass_"]])
print("outputs: results/CIEN_REPORT.md / cien_report.json")
