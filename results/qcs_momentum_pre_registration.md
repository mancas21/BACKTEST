# Pre-registro — Momentum cross-sectional con régimen (framework institucional)

Date: 2026-12-03. Escrito ANTES de la primera corrida.

## Arquetipo e hipótesis

**A5 — Vol-adjusted cross-sectional momentum con filtro de régimen.**
Hipótesis: el momentum relativo persiste dentro de regímenes tendenciales;
la normalización por volatilidad evita que el ranking sea dominado por el
activo más ruidoso; el filtro de régimen evita operar el momentum en rangos,
donde el edge de esta familia se diluye. La contraparte son los participantes
que fuerzan el precio en la dirección del movimiento (flujo de liquidación y
rebalanceo), no un indicador rezagado.

## Universo y datos (declarado, no negociable)

* Perps USDT-M con CSV 1h nativo en `data/binance_klines_1h`, excluyendo
  NVDAUSDT, SOLUSDC, SPCXUSDT, SPXUSDT y ficheros `*_tail_*`. El framework
  pide pares USDC; el repo solo tiene SOLUSDC spot, así que se usan USDT-M y
  se declara la sustitución.
* Funding real por símbolo desde `data/binance_funding`, cobrado en cada
  liquidación (no promedio por hora: el archivo manda).
* Sin OI, liquidaciones, order book ni basis: el arquetipo A4 se declara
  **NO DATA**, no se aproxima.

## Ecuaciones (congeladas)

```
r_t            = close_t / close_{t-1} - 1
sigma_i(t,168) = std(r_i, 168) * sqrt(24*365)
R_vol_i(t)     = (close_t / close_{t-168} - 1) / sigma_i(t,168)
ER_i(t,20)     = |close_t - close_{t-20}| / sum(|r|, 20)
is_trend       = ER_BTC(t,20) >= 0.25
z_i            = cross_sectional_z(R_vol_i)
```
Señal: `z_i` sobre el universo; entradas solo si `is_trend`. Rank en cierre,
fill en el **open siguiente**, rebalance cada 168 barras, book dollar-neutral
long top-3 / short bottom-3, una posición por símbolo.

Sizing (vol-target, normalizado):
```
w_i = (sigma_target / sigma_i) / sum_j (sigma_target / sigma_j)
gross = 1.0, cap de apalancamiento 1.5x, riesgo por pierna <= 2% del equity
```
`sigma_target` = mediana de `sigma_i` del universo en la barra de rebalance.
El límite del 2% se aplica como tope de peso por pierna, no como stop
inventado: el libro no tiene stops por trade y eso se declara.

## Costes (regla del repo, con la sensibilidad del framework)

* Coste de admisión: **11 bps RT** (5 fee + 0.5 slip por lado) con funding
  real. En nombres delgados manda el coste medido del repo (`max(default,
  medido)`).
* El framework pide 0.05% taker / 0.02% maker y slippage
  `max(0.02%, 0.1*ATR14/close)`. El repo no modela maker en este libro (todo
  es taker); el slippage ATR se mide **dentro del artefacto** como sensibilidad
  declarada, sin sustituir el gate. Ninguna comisión negativa se inventa.

## Grid y entregables

* Celda base + cuatro vecinos ±20% en `lookback` (168 → 134/202) y `ER len`
  (20 → 16/24). Sin búsqueda más amplia; DSR con **N = 100** trials
  (cinco suites de 50 previas, declarado antes de correr).
* Cada artefacto reporta: IS/OOS (70/30) de retorno acumulado vs benchmark
  equal-weight, Sharpe y Sortino anualizados, max DD y duración en días,
  win rate, PF, Calmar, DSR, expectancy en R, y curvas de equity/under-water
  muestreadas para descripción en el informe.
* Robustez: matriz de los cinco cells y **1000 permutaciones** de la secuencia
  de trades para el percentil 95 del max drawdown.
* Verificación: known-answers de neutralidad, causality, funding, identidad
  contable; `pverify`; `guard --strict`; `doc_lint`.
* REGLA 1: un artefacto por celda, veredicto propio, sin comparar con
  hermanos muertos. Sin promoción sin pasar la batería v3 y su recalibración.
