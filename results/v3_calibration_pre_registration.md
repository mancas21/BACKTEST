# Pre-registro — recalibración de la batería v3 (nulos y potencia)

Date: 2026-12-01. Escrito ANTES de la primera corrida de calibración.

## Pregunta

¿Cuál es la tasa de falsos positivos (P0) y la potencia de la política v3
bajo los mismos nulos de entrada aleatoria sobre precio real, y cómo se
compara con la política v2.2 canónica?

## Diseño fijado

* Fuente: `data/binance_klines_1h_taker/BTCUSDT_1h.csv` (hash-bound como
  input del artefacto), con `random_entry_trades` de `_gates_v2`: entradas
  aleatorias no solapantes, fill en open siguiente, coste 11 bps RT, MAE
  intrabar. Un nulo no tiene edge por construcción.
* Celdas: familias **A, B, C** (las que cambian umbrales G2/G4/G9),
  `n_trades` en {100, 300}, y filo plantado en **t-unidades** {0, 3, 5}.
  `edge_bps = t * sigma_net / sqrt(n) * 1e4 + 11 bps RT`, con `sigma_net`
  medida en los nulos de esa celda; se reporta junto al filo.
* `n_sims = 40` por celda (3 x 2 x 3 = dieciocho celdas), `reps = 5000`
  (piso canónico; nunca por debajo), seed fija por celda. Cada simulación se
  evalúa con la política v3 de su familia **y** con v2.2 sobre las mismas
  trades, para comparar sin ruido de muestreo distinto.
* Salida por artefacto: `pass_rate_joint_v3`, `pass_rate_joint_v2`,
  `upper95_joint_v3`, `pass_rate_by_gate_v3`, `expectancy_bps`,
  `net_std_bps`, `edge_bps_planted`, `implied_t`, `n_sims`, `reps` y
  `policy_hash_v3`. Conjunto = G1–G9; G11 se reporta como diagnóstico y
  **no entra en el conjunction**, según v3.

## Criterio de decisión (antes de ver los números)

* Si P0 v3 sube respecto a v2.2 más allá del ruido de 40 simulaciones, el
  cambio de umbrales no se adopta como política de promoción y se documenta.
* La potencia se lee en t-unidades, nunca en bps crudos (corrección auditfix6).
* Bajo el resultado de v2.2d, G7 con el ledger real puede vetoar todo; se
  reporta el conjunto **sin G7** (`ex_G7`) junto al completo para separar
  potencia del detector de potencia de deflación por trials.
* **Ningún book se promociona** con esta calibración: mide el gate set, no
  valida estrategias.

## Proceso

Nuevo adapter `gatecalv3` (engine en `code/`, auditado antes de la corrida),
matriz de dieciocho artefactos, `pverify`, informe con `guard --strict`,
`doc_lint`, y veredicto en `STATUS.md` / `GATES_AND_RULES.md`.
