# Pre-registro — piloto v3 de extremo a extremo (`cien` #46, SUIUSDT 1h)

Date: 2026-12-01. Escrito ANTES de correr la celda.

## Propósito

Probar que la batería v3 se ejecuta de extremo a extremo sobre un artefacto
real: `trades_v2` emitido por el adapter, dispatch desde `core.policy_version`,
parámetros por familia y G11 como diagnóstico. **No es una campaña de
promoción**: no se reclama edge ni validación bajo v3 hasta la recalibración
de nulos/potencia.

## Celda fijada

`python code/bt.py one --strategy cien --tf 1h --symbol SUIUSDT --set id=46
--policy-version 3 --edge-family A`

Familia A (momentum/trend) por ser `funding_z` un filtro de sesgo sobre un
book direccional; se declara antes de ver el resultado. Sin grid, sin tuning
y sin cambio de familia después de leer la cifra (REGLA 1 y G10).

## Criterio de éxito del piloto (técnico, no de strategy)

* El artefacto lleva `policy_version=3`, `edge_family=A` y `policy_hash` en
  `core`, y `verify` devuelve 0.
* `compute_gates_v2` devuelve `policy_version="3.0"`, `recomputed=True` y un
  bloque G1–G11 con `G11.veto == False`.
* El informe de `bt one` pasa `guard --strict`; el veredicto de la estrategia
  puede ser FAIL y eso no invalida el piloto.
