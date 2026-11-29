# Gate calibration v2.2d — pre-registration (ledger variance corrected)

- **Fecha / registered_at:** 2026-11-29T17:30:00Z
- **Estado:** PRE-REGISTRADO antes de la corrida v2.2d.
- **Motivo (desviación declarada):** la corrida `4dc1c78cfb732fac` (v2.2c)
  recibió `sr_variance = 5,1416` porque un artefacto aportó `sr_daily = -26,48`.
  Con esa varianza, DSR es imposible y `deflated.joint = 0` otra vez. Se aplicó
  un filtro **declarado** `|sr_daily| ≤ 1,0` (no clip): 415 observaciones,
  varianza **0,027360451**, head del ledger `26dd0bb00f61dd1c`.
  **No se eligió celda, semilla ni umbral a partir de resultados.**
- **Sources del engine:** sin cambios desde v2.2c; sha
  `7f7d3f252e2b56f0b995dcfc7e5a45ac6bffac49875cc0587a3ecde66a4e978a`,
  congelados en el commit `9d99f496744b3cbe5bb75c8e24f86ed1f01bf1f4`.
- **Ledger:** `results/_trial_ledger_sr.jsonl` (1.486 filas, 415 con
  `sr_daily`; original `_trial_ledger.jsonl` intacto).
- **Adapter / datos / corte / grid / seeds / reps / presupuesto:** idénticos a
  v2.2c (`gatecal`, BTCUSDT 1h, cut `2026-11-29T00:00:00+00:00`, 120 sims por
  celda de potencia, `reps=6000`).
- **Celda primaria:** `n=300, t=3`, variante `deflated` con la varianza corregida.
  Holdout `n=300, t=5`, una consulta al final.
- **Consultas acumuladas al holdout:** 4 (ninguna usada para elegir parámetros).
- **Invariantes:** 12/6/8 celdas, `joint <= min_gate`, G8 ≥ 22 bps, policy hash
  canónico, `verify = 0`.
- **Riesgo declarado:** la reconstrucción de `sr_daily` sigue siendo una
  aproximación de métricas dispares; el cap evita outliers sin inventar valores.
- **Publicación:** nuevo `run_id` → verify → informe → guard → cadena/manifest →
  `REPORTS.md` → roadmap §8.5. Artefactos anteriores quedan históricos.
