# Gate calibration v2.2c — pre-registration (computational budget)

- **Fecha / registered_at:** 2026-11-29T17:00:00Z
- **Estado:** PRE-REGISTRADO antes de la corrida v2.2c.
- **Motivo (desviación declarada):** dos intentos de v2.2b fueron terminados por
  el límite de 30 min de la herramienta; la rejilla de 400 sims/celda tarda
  ~50 min. Se reduce a **120 sims por celda de potencia** y cross-check.
  **No se eligió celda, semilla ni umbral a partir de ningún resultado.**
- **Commit de sources congelados:** `9d99f496744b3cbe5bb75c8e24f86ed1f01bf1f4`
- **Engine sha256:** `7f7d3f252e2b56f0b995dcfc7e5a45ac6bffac49875cc0587a3ecde66a4e978a`
- **Ledger:** `results/_trial_ledger_sr.jsonl` (450/1486 `sr_daily`, varianza
  5,141627578). Original intacto.
- **Adapter / datos / corte:** `gatecal`, BTCUSDT 1h taker + funding,
  `--cut-ts 2026-11-29T00:00:00+00:00`.

## Grid congelado

| Bloque | Antes | Ahora |
|---|---|---|
| celdas v1/v2 en bps | 12 × `n_trials=400` | igual (inalterado) |
| cross-check | 6 × `n_sims=400` | 6 × `n_sims=120` |
| `power_by_t` | 8 × 2 variantes × `n_sims=400` | 8 × 2 variantes × `n_sims=120` |
| pilotos | `n_sims=60` | igual |
| bootstrap | `reps=6000` | igual (≥ floor 5000) |

- Seeds `20261027` (+1…+4), sin cambios.
- Resolución declarada: a p=0,735, SE ≈ 0,04; tasa nula 0/120 → límite
  superior 95 % ≈ 2,5 %. No se reclama precisión mayor.

## Gates e invariantes

- Idénticos a v2.2b: 12/6/8 celdas, `joint <= min_gate`, G8 ≥ 22 bps,
  `d20 - d0 ≈ 20 bps`, `policy_hash` canónico, `verify` = 0.
- Celda primaria: `n=300, t=3`, variante **`deflated`** (DSR con varianza real
  del ledger). Holdout: `n=300, t=5`, una sola consulta al final.
- Consultas acumuladas al holdout: **3** (ninguna usada para elegir parámetros).

## Riesgos

- Menor resolución estadística que v2.2b, declarada arriba.
- Los intentos v2.2b murieron por timeout; no produjeron artefactos ni sesgaron
  esta corrida.
- El ledger no es input hasheado: no se apienda nada durante el run/verify.
- Editar los sources del concat orfana el artefacto: congelados en el commit.

## Publicación

Nuevo `run_id` → `verify` → `gate_calibration_report.md` → `guard --strict` →
cadena + manifest → `REPORTS.md` → `BACKTEST_ROADMAP.md` §8.5.
