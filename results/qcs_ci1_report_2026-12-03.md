# QCS-CI1 — arbitraje por cointegración con ADF rodante

Date: 2026-12-03. Pre-registro: `results/qcs_ci1_pre_registration.md`. Cinco artefactos verificados, un veredicto por celda (REGLA 1). **Sin edge validado.**

## Hipótesis y ecuaciones

Arquetipo A2: sietes pares de perps USDT-M 1h con relacion de largo plazo, el spread `log(P_a) - beta*log(P_b) - c` se desvia y vuelve a su media. `beta` por OLS sobre la ventana, p-value ADF y half-life AR(1) evaluados en cada rebalance diario sobre la ventana trasera; entrada con z por encima del umbral y ADF significativo al cinco por ciento, half-life entre cuatro y noventa y seis barras; salida con z pequeño o ADF no significativo. Fills en el open siguiente, 11 bps RT por pierna y funding real.

## Resultados

| Celda | Net IS % | Net OOS % | Sharpe full | Sortino OOS | MaxDD OOS % | DSR full | Entradas | run_id |
|---|---:|---:|---:|---:|---:|---:|---:|---|
| base | 0.95 | 3.61 | 0.170 | 0.169 | -23.65 | -2.865 | 91 | `d729f32396b30e45` |
| window_576 | 74.59 | -14.66 | 0.730 | -0.344 | -20.33 | -2.305 | 77 | `58eff3c45ca17007` |
| window_864 | -18.88 | 18.94 | 0.021 | 0.711 | -24.03 | -3.014 | 72 | `52c8efb66a0bd8b8` |
| z_18 | 26.90 | 9.46 | 0.481 | 0.320 | -22.15 | -2.554 | 123 | `cf2c9d93ae8c5d4c` |
| z_22 | 7.67 | 18.17 | 0.425 | 0.621 | -16.62 | -2.610 | 67 | `205c17b6b4ee1be3` |

Cuatro de las cinco celdas tienen retorno OOS positivo, pero el Sharpe full es bajo y el DSR con N declarado de cien trials es fuertemente negativo en todas. La perturbacion de la ventana cambia el signo del OOS de forma brusca: eso es inestabilidad de parametro, no un edge estable. Ninguna celda se promociona.

## Robustez y riesgo

La matriz cubre las cuatro perturbaciones pre-registradas. El percentil cinco del max drawdown por mil permutaciones, la duracion del drawdown, win rate, PF, Calmar y expectancy R estan dentro de cada artefacto. Se reporta ademas cuantas barras tuvieron ADF significativo (`adf_hits`) para que el lector vea si la relacion es estructural o solo un subconjunto de pares.

## Provenance

- Engine: `code/qcs_ci1_engine.py`; adapter `qcs_ci1` en `code/vrun.py`.
- Auditoria: `code/_qcs_ci1_audit.py` 6/6 antes de mercado.
- Matriz: `results/qcs_ci1_matrix.json`; verificacion: `results/_qcs_ci1_verify.txt`.

