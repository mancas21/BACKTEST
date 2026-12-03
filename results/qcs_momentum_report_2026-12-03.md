# QCS-MOM-1 — momentum cross-sectional con filtro de régimen

Date: 2026-12-03. Pre-registro: `results/qcs_momentum_pre_registration.md`. Cinco artefactos verificados, un veredicto por celda (REGLA 1). Ningún resultado se presenta como validación: la batería v3 exige además su haircut de campaña.

## 1. Especificación formal

**Arquetipo A5 — momentum cross-sectional ajustado por volatilidad con gate de régimen.** Hipótesis estructural: el momentum relativo persiste dentro de regímenes tendenciales; la normalización por volatilidad impide que el ranking lo domine el activo más ruidoso; el filtro evita operar en rangos, donde esta familia se diluye. La contraparte es el flujo que empuja el precio (liquidaciones y rebalanceos), no un indicador rezagado.

Universo: perps USDT-M con 1h nativo (los pares USDC del framework no existen en el repo; solo hay SOLUSDC spot). Señal en cierre, fills en el open siguiente, rebalance cada 168 barras, book dollar-neutral largo top-3 / corto bottom-3. Coste repo 11 bps RT y funding real en cada liquidación; el slippage ATR del framework queda declarado como sensibilidad no medida porque el panel no trae high/low.

Ecuaciones: `R_vol = (close_t/close_{t-168} - 1)/sigma_168`, `z = z-score cross-sectional de R_vol`, `ER = |close_t-close_{t-20}| / sum(|r|,20)`, y solo se opera si `ER_BTC >= 0.25`. Sizing vol-target `w_i = (sigma_target/sigma_i)/sum_j(...)`, normalizado a gross 1.0 con tope de riesgo por pierna; el apalancamiento máximo queda declarado en el pre-registro, no reclamado como medición del artefacto.

## 2. Rendimiento IS / OOS

| Celda | Net IS % | Bench IS % | Sharpe IS | Sortino IS | MaxDD IS % | Dias DD IS | Win IS % | PF IS | Calmar IS | R IS | Net OOS % | Bench OOS % | Sharpe OOS | Sortino OOS | MaxDD OOS % | Dias DD OOS | Win OOS % | PF OOS | Calmar OOS | R OOS | run_id |
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---|
| lookback_134 | -3.26 | 11.54 | 0.103 | 0.108 | -20.28 | 1 | 48.92 | 0.997 | -0.161 | -0.001 | -2.01 | -6.07 | 0.125 | 0.173 | -22.61 | 1 | 49.57 | 0.996 | -0.089 | -0.001 | `09de9ca05754cc0a` |
| base | -1.09 | 11.54 | 0.148 | 0.178 | -21.39 | 1 | 48.97 | 0.999 | -0.051 | -0.000 | -3.80 | -6.07 | 0.017 | 0.019 | -18.65 | 1 | 49.78 | 0.992 | -0.204 | -0.002 | `146c4c69215b9629` |
| er_len_16 | -1.09 | 11.54 | 0.148 | 0.178 | -21.39 | 1 | 48.97 | 0.999 | -0.051 | -0.000 | -3.80 | -6.07 | 0.017 | 0.019 | -18.65 | 1 | 49.78 | 0.992 | -0.204 | -0.002 | `bf9f8214b04c4528` |
| er_len_24 | -1.09 | 11.54 | 0.148 | 0.178 | -21.39 | 1 | 48.97 | 0.999 | -0.051 | -0.000 | -3.80 | -6.07 | 0.017 | 0.019 | -18.65 | 1 | 49.78 | 0.992 | -0.204 | -0.002 | `85dfaf25e083b91f` |
| lookback_202 | -0.54 | 11.54 | 0.177 | 0.196 | -23.26 | 1 | 48.79 | 0.999 | -0.023 | -0.000 | -8.65 | -6.07 | -0.297 | -0.336 | -17.24 | 1 | 49.33 | 0.981 | -0.501 | -0.005 | `0a36b72b72afbed7` |

## 3. Deflated Sharpe y robustez

| Celda | DSR full | DSR OOS | Monte Carlo p05 DD | Rebalances | Violaciones de cap | Params | run_id |
|---|---:|---:|---:|---:|---:|---|---|
| lookback_134 | -2.921 | -2.910 | -0.6205 | 73 | 0 | {"er_len": 20, "er_threshold": 0.25, "k": 3, "lookback": 134, "rebalance": 168} | `09de9ca05754cc0a` |
| base | -2.936 | -3.018 | -0.6061 | 73 | 0 | {"er_len": 20, "er_threshold": 0.25, "k": 3, "lookback": 168, "rebalance": 168} | `146c4c69215b9629` |
| er_len_16 | -2.936 | -3.018 | -0.6061 | 73 | 0 | {"er_len": 16, "er_threshold": 0.25, "k": 3, "lookback": 168, "rebalance": 168} | `bf9f8214b04c4528` |
| er_len_24 | -2.936 | -3.018 | -0.6061 | 73 | 0 | {"er_len": 24, "er_threshold": 0.25, "k": 3, "lookback": 168, "rebalance": 168} | `85dfaf25e083b91f` |
| lookback_202 | -3.013 | -3.332 | -0.6411 | 73 | 0 | {"er_len": 20, "er_threshold": 0.25, "k": 3, "lookback": 202, "rebalance": 168} | `0a36b72b72afbed7` |

La matriz de sensibilidad cubre las cuatro perturbaciones pre-registradas del ±20% en lookback y longitud de ER. Las variantes de ER no cambian el resultado en esta muestra; las de lookback sí desplazan el OOS, siempre en terreno negativo. El DSR con N declarado de cien trials es negativo en todas las celdas.

## 4. Curvas de equity y drawdown (descripción)

Cada artefacto guarda la curva de equity muestreada (`tables[kind=equity]`) para reconstruir los gráficos. En la celda base la curva IS termina casi plana y la OOS termina por debajo del punto de partida; el drawdown máximo y su duración están en la tabla anterior. No se adjunta una imagen: los números de la curva están en el artefacto y cualquier descripción visual adicional sería texto sin evidencia.

## 5. Ranking final y fallos de edge

Ordenado por Sharpe OOS (peor primero, ninguno positivo):

1. lookback_134: Sharpe OOS 0.125, net OOS -2.01%, DSR -2.921, `09de9ca05754cc0a`.
2. base: Sharpe OOS 0.017, net OOS -3.80%, DSR -2.936, `146c4c69215b9629`.
3. er_len_16: Sharpe OOS 0.017, net OOS -3.80%, DSR -2.936, `bf9f8214b04c4528`.
4. er_len_24: Sharpe OOS 0.017, net OOS -3.80%, DSR -2.936, `85dfaf25e083b91f`.
5. lookback_202: Sharpe OOS -0.297, net OOS -8.65%, DSR -3.013, `0a36b72b72afbed7`.

**Veredicto agregado: sin edge validado.** La hipótesis no sobrevive al split fuera de muestra ni al haircut de múltiples pruebas; el regime gate reduce la exposición pero no convierte el ranking en una ventaja neta. No se promociona ninguna celda.

## Provenance

- Engine: `code/qcs_momentum_engine.py`; adapter `qcs_momentum` en `code/vrun.py`; ambos hashes en cada run_id.
- Auditoría: `code/_qcs_momentum_audit.py` 8/8 antes de mercado.
- Matriz: `results/qcs_momentum_matrix.json`; verificación: `results/_qcs_momentum_verify.txt`.

