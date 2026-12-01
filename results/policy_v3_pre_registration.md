# Pre-registro — Protocolo de Validación v3.0 (refactor de política)

Date: 2026-12-01. Written BEFORE any code change of the policy layer.

## Qué se implementa

El documento del usuario define la política v3.0: costes maker/taker
explícitos, `policy_hash` ligado al `run_id`, umbrales G2/G4/G9 paramétricos
por familia de edge, G11 degradado a diagnóstico, purga+embargo en G3 y
bootstrap de bloques. Se implementa como **una capa de política nueva**, no
como una reescritura del corpus.

## Compatibilidad del museo (decisión declarada)

* Los artefactos existentes conservan sus bytes y sus veredictos; no se
  migran ni se recalculan. REGLA 0 y la regla de versiones de
  `GATES_AND_RULES.md` lo exigen.
* El `policy_hash` entra en el `run_id` **solo de artefactos nuevos que
  declaren `policy_version=3`**. Los artefactos legacy, cuyo `core` no
  contiene ese campo, siguen verificando con la fórmula anterior. Así el
  hash liga el veredicto a la política exacta sin orphanar el museo.
* Toda campaña nueva debe declarar `edge_family` (A–E). Sin familia
  declarada, el veredicto v3 es `NO DATA` (fail-closed, P2), nunca un
  default cómodo.

## Familias y umbrales

La tabla del usuario se codifica como `POLICY_V3["families"]` y entra en el
hash: `min_trades`, `min_buckets`, `worst_bucket`, `max_dd_p95` y
`cost_gate` por familia. `F` (cross-asset/estacionalidad) sigue siendo
feature, no familia promocionable; `E` usa buckets por régimen.

## Enforcement y calificación

* `G11` pasa a `diagnostic=True`: se reporta pero no veta.
* `G1` mantiene el bootstrap de bloques con `boot_reps=6000`, piso 5000;
  `G3` añade embargo; `G9` usa el `max_dd_p95` de la familia.
* `bt one` podrá pedir la batería v3 cuando el artefacto traiga
  `policy_version=3`; la v2.2 sigue vigente para los artefactos antiguos.
* **Ninguna promoción** se reclama con la política v3 hasta recalibrar
  nulos y potencia bajo la nueva política. Se publican veredictos
  computados, no claim de validación.

## Addendum (después de la implementación, antes de publicar)

Política v3 canónica: `policy_hash = cb3c7ce7e02a8f5c`. Implementada en
`code/gates_v3.py` sobre la capa de medición `_gates_v2` (que no se editó).
`code/_gates_v3_selftest.py`: todas las pruebas sintéticas PASS; incluye hash
estable, tabla por familia, embargo, G11 sin veto y fail-closed sin familia.
`code/_gates_v2_selftest.py` sigue en PASS (museo intacto). Un artefacto v3 de
infraestructura (`eeb33783978753bc`, klinger BTC 1h, `policy_version=3`,
familia A) y un artefacto legacy (`6ec100d3c7aa9ed7`) verifican ambos
bit-for-bit. Sin `trades_v2`, el dispatch v3 devuelve fail-closed, como exige
P2. `doc_lint` PASS.

## Pruebas antes de cerrar

* Selftest de `POLICY_V3`: hash estable, tabla por familia, G11 diagnóstico,
  fail-closed sin familia y datos insuficientes.
* Verificar un artefacto legacy representativo (debe seguir dando 0 OK).
* Verificar un artefacto nuevo con `policy_version=3`.
* `python code\doc_lint.py` y `python code\_gates_v2_selftest.py`.
