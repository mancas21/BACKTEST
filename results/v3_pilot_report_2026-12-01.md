# Piloto v3 — `cien` #46, SUIUSDT 1h

Date: 2026-12-01. Pre-registro: `results/v3_pilot_pre_registration.md`. Este es un piloto técnico de la batería v3, **no una promoción**: ningún edge se reclama bajo v3 hasta recalibrar nulos y potencia.

Artefacto `7f4070dbad93b490`. `core.policy_version=3`, `edge_family=A`, `policy_hash=cb3c7ce7e02a8f5c`. `verify` devuelve 0 y `recomputed=True`. Los datos `trades_v2` se leen de `metrics` y el embargo descarta dos operaciones en la frontera del split.

| Gate | Resultado |
|---|---|
| G1 | FAIL |
| G2 | PASS |
| G3 | FAIL |
| G4 | FAIL |
| G5 | FAIL |
| G6 | FAIL |
| G7 | FAIL |
| G8 | PASS |
| G9 | FAIL |
| G10 | PENDING |
| G11 (diagnóstico) | reportado, `veto=False`, sin efecto en el veredicto |

Estrategia: **FAIL** (`net=39.38%`, `PF=1.1184`, `n=586`, `conc=411.26%`, `7f4070dbad93b490`). El piloto es exitoso aunque la estrategia falle: se demostró el dispatch, el hash de política, los umbrales por familia y que G11 no veta.

Proveniencia: `code/gates_v3.py`, `code/_gates_v3_selftest.py`, `code/vrun.py`, `code/bt.py`, `GATES_AND_RULES.md`.
