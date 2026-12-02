# Pre-registro — migración de adapters a `trades_v2` (batería v3)

Date: 2026-12-01. Escrito ANTES de tocar adapters.

## Objetivo

Que todo adapter que ya emite un ledger por trade pueda alimentar la
batería v3 con el esquema fijo `trades_v2`, y que los que no lo emiten
queden declarados como **no promocionables bajo v3**, sin inventar datos.

## Esquema fijo (una fila por trade)

`entry_time`, `exit_time`, `symbol`, `gross_ret`, `cost_ret`,
`funding_ret`, `mae`, `side` (+1/-1), `exit_reason`. Identidad por fila:
`net_ret = gross_ret - cost_ret - funding_ret`. Coste y funding son
fracciones del nocional, medidos por el engine, no reconstruidos por el
lector. `mae` es la excursión adversa mark-to-market dentro del trade.

## Reglas de migración

1. Solo se migra un adapter si su engine **ya mide** o puede medir dentro del
   artefacto los nueve campos. Si solo tiene PnL neto agregado, se declara
   `trades_v2` ausente y la batería v3 devuelve `available=False` (fail
   closed). Nunca se rellena `gross_ret` copiando `net_ret`.
2. Los artefactos antiguos no se tocan; la migración cambia los run_ids de
   los artefactos nuevos porque las tablas forman parte del artefacto.
3. Cada adapter migrado pasa una comprobación de identidad:
   `eq[-1] - INIT == sum(net_ret * notional)` (o la identidad que el engine
   ya usaba), y `net = gross - cost - funding` fila por fila.
4. Se reutiliza el helper de `vrun.compute_gates_v2` que ya acepta
   `trades_v2` en la raíz, en `metrics` o en `tables[kind=trades_v2]`; no se
   crea una cuarta ubicación.
5. `side` se emite numérico (+1/-1) porque `_enrich_mark_mae` lo convierte a
   float para G9.
6. Ninguna migración reclama edge ni promoción: es infraestructura.

## Verificación

* Selftest por adapter migrado con datos reales de una celda pequeña.
* `vrun verify` en un artefacto nuevo y en uno legacy representativo.
* `guard --strict` en cualquier informe de la migración y `doc_lint`.
* Resultado publicado como inventario: migrados / no migrables y razón,
  con recuentos en palabras y sin cifras de rendimiento.
