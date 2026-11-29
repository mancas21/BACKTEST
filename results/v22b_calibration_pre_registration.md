# Gate calibration v2.2b — pre-registration (ledger repaired)

- **Fecha / registered_at:** 2026-11-29T16:30:00Z
- **Estado:** PRE-REGISTRADO antes de la corrida v2.2b.
- **Motivo de la revisión (desviación declarada del pre-registro v2.2):**
  la corrida `ee742a9876ee692d` mostró que el trial ledger tenía 1.486 filas y
  **0 valores de `sr_daily`**. Con DSR fail-closed (decisión del auditor), G7
  fallaba en todas las celdas: `deflated.joint = 0.0` incluso a t=5, mientras
  `undeflated.joint = 0.9675`. Eso no es potencia de la batería, es falta de
  insumo. Se reparó el insumo y se vuelve a correr; **no se eligió ninguna
  celda ni umbral a partir del resultado**.
- **Commit de sources congelados:** `58e6e9aee78a493806233fff9aeeb0a3592a1b8e`
- **Engine sha256:** `0597f4cd363f6647fba6cdc0585db10141618a655f8287022596902068d2ee1c`
- **Ledger:** `results/_trial_ledger_sr.jsonl` (nuevo, encadenado, 1.486 filas,
  450 con `sr_daily`; `sr_variance = 5.141627578`). Original intacto.
- **Conversión declarada:** annualised/√365; per-bar × √barras_por_día
  (1m 1440, 5m 288, 15m 96, 1h 24, 1d 1). Detalle en
  `results/_trial_ledger_sr_meta.json`.

## Especificación y grid (idénticos al pre-registro v2.2, salvo el ledger)

- 12 celdas v1/v2 en bps, 6 de cross-check, 8 de `power_by_t`
  (`t ∈ {1,2,3,5}`, `n ∈ {100,300}`).
- Seeds `20261027` (+1…+4), `n_sims` 60/400, `reps=6000`.
- `cut_ts = 2026-11-29T00:00:00+00:00`, adapter `gatecal`, BTCUSDT 1h taker.
- Celda primaria: **`n=300, t=3`, variante `deflated`**.
- Política canónica `_gates_v2` (un solo `policy_hash`), `slip_stop_mult=3.09`,
  G5 vol-matched, DSR fail-closed con varianza del ledger, mark-MAE y mmr por tier.

## Gates e invariantes

- 12/6/8 celdas, `joint <= min_gate`, `g8_min_gross_drift_bps >= 22`,
  `d20 - d0 ≈ 20 bps`, `policy_hash` canónico, `verify` = 0.
- No se re-escriben artefactos anteriores: `ee742a9876ee692d` queda como la
  medición v2.2 con ledger sin varianza (histórica, no cite su potencia deflada).

## Holdout y consultas

- Holdout: celda `n=300, t=5` (`deflated`), solo se mira al final del informe.
- Recuento acumulado de consultas al holdout: **2** (la calibración v2.2 y esta).
- Ninguna consulta se usó para elegir parámetros.

## Riesgos

- La varianza del ledger se **reconstruye** de métricas dispares; es la mejor
  aproximación declarada, no una medición de la distribución de Sharpe de todos
  los trials. 1.036 filas siguen sin `sr_daily` y se excluyen.
- El ledger no es input hasheado por el adapter: no se apienda nada durante el
  run ni la verificación.
- Editar los sources del concat orfana la nueva calibración: congelados arriba.

## Publicación

Nuevo `run_id` → `verify` → informe `results/gate_calibration_report.md` →
`guard --strict` → `_CHAIN.jsonl` + `ARTIFACT_SHA256_MANIFEST.json` →
`results/REPORTS.md` → `BACKTEST_ROADMAP.md` §8.5.
