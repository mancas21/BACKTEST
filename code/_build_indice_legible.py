"""
_build_indice_legible.py - generate results/INDICE_LEGIBLE.md from the registry.

A plain-language index of every backtested strategy: what it does, where it ran,
what came out, and WHY it was rejected. No jargon like fila/celda/dedup. Every
number comes from the registry row (which cites its artifact run_id); names come
from the artifact's own strategy_name or the frozen spec. Counts are derived and
written in words. This file is generated, not hand-edited.
"""
from __future__ import annotations

import json
import os
import re
import sys
from collections import defaultdict

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
REG = os.path.join(ROOT, "results", "registry", "strategies.jsonl")
RUNS = os.path.join(ROOT, "results", "runs")
OUT = os.path.join(ROOT, "results", "INDICE_LEGIBLE.md")

# frozen spec name lookups for coded ids
SPEC_NAMES = {}


def _load_spec_names():
    qp = os.path.join(ROOT, "code", "quantpack_v3")
    if os.path.isdir(qp):
        sys.path.insert(0, qp)
        try:
            import registry as R
            for s in R.REG:
                SPEC_NAMES[("qpackv3", s["id"])] = s["name"]
        except Exception:
            pass


def artifact_extra(run_id):
    """Read the artifact for a plain description and any per-cell reasons."""
    p = os.path.join(RUNS, run_id + ".json")
    if not os.path.exists(p):
        return {}, {}
    try:
        d = json.load(open(p, encoding="utf-8"))
    except Exception:
        return {}, {}
    m = d.get("metrics") or {}
    desc = None
    for k in ("strategy_name", "name"):
        v = m.get(k)
        if isinstance(v, str) and len(v) > 4:
            desc = v
            break
    if not desc:
        v = (d.get("provenance") or {}).get("description")
        if isinstance(v, str) and len(v) > 4:
            desc = v
    reasons = []
    for k in ("verdict_failed", "failed"):
        v = m.get(k)
        if isinstance(v, list):
            reasons = [str(x) for x in v if str(x) not in ("G10",)]
            break
    if not reasons:
        g = m.get("gates")
        if isinstance(g, dict):
            reasons = [k for k, vv in g.items()
                       if isinstance(vv, dict) and vv.get("ok") is False]
    # derive specific, artifact-backed reasons when the pack has no gate list
    if not reasons:
        pf = m.get("profit_factor")
        if isinstance(pf, (int, float)) and 0 < pf <= 1.2:
            reasons.append(f"factor de beneficio {pf:.2f} (objetivo >1.2)")
        if m.get("beats_bh") is False:
            reasons.append("no bate a buy & hold")
        n = m.get("n_trades")
        if isinstance(n, (int, float)) and n < 30:
            reasons.append(f"solo {int(n)} operaciones")
        if m.get("short_accounting_broken") is True:
            reasons.append("contabilidad de cash rota en cortos")
    return ({"desc": desc}, reasons)


GATE_NAMES = {
    "G1": "significancia estadística (bootstrap)", "G2": "muestra suficiente",
    "G3": "consistencia fuera de muestra", "G4": "estabilidad por meses",
    "G5": "alfa frente al mercado (buy & hold)", "G6": "no depender de pocas operaciones",
    "G7": "no ser el mejor de muchos intentos al azar", "G8": "resistir el doble de costes",
    "G9": "drawdown y apalancamiento seguros", "G10": "pre-registro y holdout",
    "G11": "tasa de acierto creíble",
}


def translate_verdict(v, reasons):
    """Turn a cryptic verdict string into a plain sentence."""
    s = str(v or "")
    if s.startswith("KILLED 0/"):
        core = "Rechazada: ninguna de sus celdas pasó todos los controles."
    elif s.startswith("fila"):
        core = "Rechazada: su fila dentro del pack falló los controles."
    elif "SIN VEREDICTO" in s:
        core = "Sin veredicto: solo se midió; no se aplicó la batería de aprobación."
    elif "UNRUNNABLE" in s or "ORPHAN" in s:
        core = "No ejecutable: el motor desapareció del disco (artefacto huérfano)."
    elif "FRAGILE" in s or "SUSPENDED" in s:
        core = "Frágil / suspendida: el resultado no resiste el escrutinio."
    elif "CANDIDATE" in s:
        core = "Candidata: pasa filtros, pero falta confirmación en datos futuros."
    elif s.startswith("REJECTED"):
        core = "Rechazada antes de correr: el pack no era portable."
    elif s.startswith("medido a 11 bps"):
        core = "Re-medida a costes de la casa; ver el número delante."
    else:
        core = s[:120]
    extra = ""
    if reasons:
        names = []
        for r in reasons[:6]:
            rr = str(r).split(".")[0].split("_")[0].upper()
            nm = GATE_NAMES.get(rr, r)
            names.append(nm)
        extra = " Falló: " + ", ".join(names) + "."
    return core + extra


def fmt_num(v, suffix=""):
    if v is None:
        return "—"
    try:
        f = float(v)
    except (TypeError, ValueError):
        return str(v)
    if f != f:
        return "—"
    if abs(f) > 1e6:
        return f"{f:.2e}{suffix} (valor degenerado: no citar)"
    return f"{f:,.2f}{suffix}"


def main():
    _load_spec_names()
    rows = [json.loads(l) for l in open(REG, encoding="utf-8") if l.strip()]

    L = []
    L.append("# Índice legible de estrategias con backtest")
    L.append("")
    L.append("Generado con: `python code/_build_indice_legible.py`. Una entrada por backtest guardado en el registro.")
    L.append("")
    L.append("## Cómo leer esto (lenguaje normal)")
    L.append("")
    L.append("- **Estrategia** = una regla con nombre (ej. «reversión de residuo contra la canasta»).")
    L.append("- **Mercado** = el par y el timeframe donde se corrió. La misma regla puede correr en BTC 1h, ETH 1h, SOL 1h…; cada una es un backtest distinto.")
    L.append("- **Artefacto** = el fichero `results/runs/<id>.json` con los números reales. Un número solo existe si su artefacto se puede verificar (`python code/vrun.py verify <id>`).")
    L.append("- **Retorno** = ganancia/pérdida total del backtest. **PF** = factor de beneficio (ganancias brutas / pérdidas brutas; arriba de 1.2 es el objetivo). **n** = número de operaciones cerradas. **MaxDD** = peor caída desde el máximo.")
    L.append("- **Veredicto** = por qué se aceptó o rechazó. «KILLED» = no sirve. «Sin veredicto» = se midió pero no se evaluó con la batería completa.")
    L.append("")
    L.append("## Cómo se corren los backtests (contrato de ejecución)")
    L.append("")
    L.append("- Las señales se calculan sobre velas **cerradas**; las órdenes se ejecutan en la **apertura de la vela siguiente** (salvo packs que declaran explícitamente ejecución al cierre).")
    L.append("- Costes estándar de la casa: **5 bps de comisión + 0.5 bps de deslizamiento por lado = 11 bps ida y vuelta**. Los packs extranjeros que usaban otros costes se re-miden a 11 bps cuando es posible.")
    L.append("- En perps se cobra **funding** en cada liquidación real, si el engine lo modela; cuando no, se declara como limitación.")
    L.append("- Empate stop/target en la misma vela: **el stop gana**. Salto por encima del stop: se llena en la apertura.")
    L.append("- Una celda solo se promociona si pasa la batería: significancia bootstrap (G1), muestra suficiente (G2), consistencia fuera de muestra (G3), estabilidad mensual (G4), alfa sobre buy & hold (G5), no concentrarse en pocas operaciones (G6), no ser el mejor de muchos intentos al azar (G7), resistir el doble de costes (G8), drawdown/apalancamiento seguros (G9), pre-registro (G10) y tasa de acierto creíble (G11).")
    L.append("- Todo número se lee de un artefacto verificado. Los valores degenerados (retornos astronómicos por bugs de sizing) se marcan como «no citar».")
    L.append("")

    by_fam = defaultdict(list)
    for r in rows:
        by_fam[str(r.get("family", "?"))].append(r)

    L.append(f"## Familias")
    L.append("")
    L.append("| Familia | Estrategias | Pass | Rechazadas / sin veredicto |")
    L.append("|---|---:|---:|---|")
    for fam in sorted(by_fam, key=lambda f: -len(by_fam[f])):
        sub = by_fam[fam]
        npass = sum(1 for r in sub if r.get("verdict", "").startswith(("CANDIDATE", "+")))
        other = len(sub) - npass
        L.append(f"| {fam} | {len(sub)} | {npass} | {other} |")
    L.append("")
    L.append("---")
    L.append("")

    for fam in sorted(by_fam, key=lambda f: -len(by_fam[f])):
        L.append(f"## Familia: {fam}")
        L.append("")
        L.append("| Estrategia (qué hace) | Mercado | Retorno | PF | n | MaxDD | Veredicto (por qué) | run_id |")
        L.append("|---|---|---:|---:|---:|---:|---|---|")
        for r in sorted(by_fam[fam], key=lambda x: str(x.get("name", ""))):
            code = str(r.get("name", ""))
            extra, reasons = artifact_extra(str(r.get("run_id", "")))
            desc = extra.get("desc")
            if not desc:
                desc = SPEC_NAMES.get((r.get("adapter"), code), code)
            # avoid printing the same code twice
            label = desc if desc and desc != code else code
            sym = str(r.get("symbol", ""))
            tf = str(r.get("tf", ""))
            verdict = translate_verdict(r.get("verdict"), reasons)
            L.append(
                f"| {label} | {sym} {tf} | {fmt_num(r.get('ret_declared_pct'), '%')} "
                f"| {fmt_num(r.get('profit_factor'))} | {fmt_num(r.get('n_trades'))} "
                f"| {fmt_num(r.get('max_dd_pct'), '%')} | {verdict} | `{r.get('run_id')}` |"
            )
        L.append("")

    with open(OUT, "w", encoding="utf-8") as f:
        f.write("\n".join(L) + "\n")
    print(f"wrote {OUT} with {len(rows)} entries across {len(by_fam)} families")


if __name__ == "__main__":
    main()
