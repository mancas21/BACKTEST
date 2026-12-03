# QCS-LL1 — lead-lag BTC/ETH hacia alts de mayor beta

Date: 2026-12-03. Pre-registro: `results/qcs_ll1_pre_registration.md`. Cinco artefactos verificados, un veredicto por celda (REGLA 1). **Veredicto de campana: CUARENTENA, no validación.**

## Hipótesis y ecuaciones

Arquetipo A1: BTC y ETH descubren precio antes que SOL, AVAX y LINK; el residuo del retorno del seguidor respecto a su beta frente al líder contiene información del siguiente open. `resid_i = r_i(k) - beta_i*r_leader(k)` con beta de 240 barras; `z` cross-sectional sobre los seguidores; entrada si `|z| > 1`, salida si `|z| < 0.25` o tras 24 barras, solo con correlación positiva y ER de BTC por encima del umbral. Coste repo 11 bps RT y funding real por liquidación.

## Resultados medidos

| Celda | Net IS % | Net OOS % | Sharpe full | DSR full | Sortino OOS | MaxDD OOS % | run_id |
|---|---:|---:|---:|---:|---:|---:|---|
| base | 127191.54 | 350.01 | 3.060 | 0.025 | 3.081 | -28.73 | `140f2a29a44ee31d` |
| k_2 | 1790469.90 | 337.56 | 3.839 | 0.804 | 3.055 | -24.20 | `15d02c3668faaab2` |
| k_4 | 37044.15 | 380.72 | 2.693 | -0.342 | 3.342 | -27.76 | `597609b20b394cd5` |
| z_08 | 81069.26 | 126.69 | 2.588 | -0.447 | 1.619 | -32.36 | `1c68d834eef939cc` |
| z_12 | 210263.55 | 243.48 | 3.252 | 0.217 | 2.696 | -37.57 | `fd6e3d88594d723d` |

Los numeros de retorno son del orden de decenas de miles de por ciento en la parte in-sample. Eso no es un edge medido: es aritmetica de compounding sobre muchas rotaciones con sizing de una fraccion del equity por posicion. Ninguna celda se promociona; el proxy DSR no compensa una curva que no seria operable.

## Robustez y riesgo

La matriz cubre las perturbaciones pre-registradas de `k` y del umbral de entrada. El percentil cinco del drawdown por mil permutaciones y el resto de metricas estan dentro de cada artefacto. El siguiente paso, antes de cualquier lectura de edge, es re-correr con sizing de riesgo fijo por trade (no fraccion compuesta del equity) y sin compounding agresivo; esa variante NO esta pre-registrada aqui y por tanto no se presenta como resultado.

## Provenance

- Engine: `code/qcs_ll1_engine.py`; adapter `qcs_ll1` en `code/vrun.py`.
- Auditoria: `code/_qcs_ll1_audit.py` 5/5 antes de mercado.
- Matriz: `results/qcs_ll1_matrix.json`; verificacion: `results/_qcs_ll1_verify.txt`.

