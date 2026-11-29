# Gate calibration v2.2 — pre-registration (null + power)

- **Fecha / registered_at:** 2026-11-29T15:20:00Z
- **Estado:** PRE-REGISTRADO. **Ningún resultado de esta calibración se ha mirado
  todavía.** No se eligió celda, semilla ni umbral después de ver una corrida.
- **Commit de los sources congelados:** `c10a6cb5ff9e53f36329f65d8711ec5407009071`
- **Engine sha256 esperado (concat `gatecal_engine.py` + `gate2.py` +
  `pack50_core.py` + `_gates_v2.py`):**
  `a454592f73772f195e8ff400b860ac47baaf54acedb919ce0af5102b281ac29f`
- **Adapter:** `gatecal`. **Datos:** `binance_klines_1h_taker/BTCUSDT_1h.csv`
  + `binance_funding/BTCUSDT_funding.json`.
- **Corte congelado:** `--cut-ts 2026-11-29T00:00:00+00:00`.
- **Política:** canónica `_gates_v2` (un solo `policy_hash`), `boot_reps=6000`,
  `boot_reps_floor=5000`, G5 vol-matched, DSR fail-closed,
  `slip_stop_mult=3.09`, mmr por tier. `gate2` NO promociona.

## 1. Especificación

Medir, sobre la batería v2.2 y con el mismo motor de ejecución auditado:
(a) tasa de falsos positivos con entradas aleatorias;
(b) curva de potencia en unidades t (`power_by_t`) para `t ∈ {1,2,3,5}` y
`n ∈ {100,300}`;
(c) cross-check de la capa de referencia en bps (`d0/d20`).
La celda primaria es **`n=300, t=3` (variante deflated)**. Las demás son
secundarias y no pueden rescatar a la primaria.

## 2. Grid congelado

| Bloque | Celdas | Parámetros |
|---|---|---|
| v1/v2 en bps | `n ∈ {30,100,300}` × `delta ∈ {0,5,10,20}` = 12 | `n_trials=400`, seed `20261027` |
| cross-check | `n ∈ {30,100,300}` × `{0,20}` = 6 | `n_sims=400`, `reps=6000` |
| `power_by_t` | `t ∈ {1,2,3,5}` × `n ∈ {100,300}` = 8 | piloto `n_sims=60` seeds `+1/+3`; celdas `n_sims=400` seeds `+2/+4`, `reps=6000` |
| ledger | `TrialLedger.total_trials()` al momento del run | se registra en el artefacto |

## 3. Gates e invariantes (congelados)

- Invariantes existentes en `gatecal_engine.py`: 12 / 6 / 8 celdas,
  `joint <= min_gate`, `g8_min_gross_drift_bps >= 22`, `d20 - d0 ≈ 20 bps`.
- `policy_hash` del artefacto debe ser el canónico de `_gates_v2`, nunca el de
  `gate2`.
- `verify` debe dar **0 OK** bit a bit; cualquier 2/3/4 invalida la publicación.
- No se re-escribe ningún artefacto antiguo; la generación anterior queda
  ORPHANED y sus cifras son históricas.

## 4. Holdout bloqueado

- Holdout: celda `n=300, t=5` (la cola de la curva). **No se usa para elegir**
  nada; solo se consulta una vez al final del informe.
- Recuento de consultas al holdout antes del run: **0**. Después del run: 1.

## 5. Riesgos registrados

- El ledger `_trial_ledger.jsonl` no es input hasheado: no se apienda nada
  durante el run ni la verificación.
- Editar cualquiera de los 4 sources del concat cambia `engine_sha256` y
  orfana la nueva calibración: **sources congelados en el commit de arriba**.
- La resolución del nulo es 1h; no se reclama validez para 1m/5m.
- `pre_registered` en el artefacto seguirá `false` (el engine no tiene
  mecanismo para ponerlo a true); el pre-registro es este documento, no un flag.

## 6. Trazabilidad

Tras la corrida: `results/gate_calibration_report.md`, `results/REPORTS.md`,
`code/_engine_lock.json`, `BACKTEST_ROADMAP.md` §8.5 y Apéndice D.
