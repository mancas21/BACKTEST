# Migración a `trades_v2` — inventario de adapters

Date: 2026-12-02. Pre-registro: `results/trades_v2_migration_pre_registration.md`. Infraestructura: ningún edge se reclama y ninguna estrategia se promociona.

El registro tiene sesenta y nueve adapters. Ocho pueden alimentar hoy la batería v3 con el esquema fijo; los sesenta y uno restantes no pueden hacerlo sin inventar la descomposición de costes/funding o el MAE, así que quedan declarados **no promocionables bajo v3** y `compute_gates_v2` devuelve fail-closed para ellos.

## Ya emitían `trades_v2` (siete)

`cien`, `fvgup`, `p100screen`, `qwen50`, `s101`, `scalpma20`, `tspider`. El ledger aparece en la raíz del artefacto, en `metrics` o en `tables[kind=trades_v2]`; las tres ubicaciones son aceptadas por el dispatch. `cien` quedó verificado de extremo a extremo en el piloto v3 (artefacto `7f4070dbad93b490`).

## Migrado en esta sesión (uno)

`pack50`: el ledger de `pack50_core` ya traía `pnl`, `fees` y `funding` por trade. `code/tv2_bridge.py` los convierte a `gross_ret`, `cost_ret` y `funding_ret` con la identidad por fila `net = gross - cost - funding`, dejando `mae` como **no medido** cuando el engine no lo emite (G9 falla cerrado en lugar de recibir un cero inventado). Auditoría `code/_tv2_bridge_audit.py` 8/8.

Nuevo artefacto de migración: `815a32fa4a737378` (`pack50` S46, BTC 1h), `verify` 0. Con `policy_version=3` y familia A, el dispatch devuelve `policy_version=3.0`, `policy_hash cb3c7ce7e02a8f5c` y G9 `FAIL` por faltar apalancamiento declarado y MAE: comportamiento fail-closed esperado, no un pase.

Los artefactos `pack50` anteriores a esta migración fallan `verify` por deriva del hash del engine (comprobado en `1b13cbd18f8b00eb`). Es la misma regla aplicada en refactors anteriores: el museo conserva sus veredictos, pero sus bytes ya no se regeneran con el engine actual.

## No migrados (sesenta y uno)

Dos grupos: adapters sin ledger por trade en el artefacto (solo curva de equity o métricas agregadas) y adapters con filas por trade pero sin `fees`/`funding` medidos por fila. En ambos casos fabricar la descomposición convertiría G8/G9 en una farsa. La migración futura requiere editar cada engine y re-auditarlo, no rellenar campos a ciegas.

## Provenance

- Helper: `code/tv2_bridge.py`; integrado en `code/pack50_engine.py` y en las fuentes hashadas del adapter `pack50` en `code/vrun.py`.
- Pre-registro: `results/trades_v2_migration_pre_registration.md`.
- Verificación: `_tv2_bridge_audit.py` 8/8, dos artefactos verificados bit a bit, `guard --strict` en este informe y `doc_lint`.

