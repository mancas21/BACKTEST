# Pre-registro — QCS-CI1: arbitraje por cointegración con ADF rodante

Date: 2026-12-03. Escrito ANTES de la primera corrida.

## Arquetipo e hipótesis

**A2 — Statistical arbitrage / cointegración.** Hipótesis: entre perps con
exposición macro común existe una relación de largo plazo estable; cuando el
spread se desvía temporalmente, vuelve a su media con un half-life medible.
La contraparte son flujos que rompen temporalmente la relación (rebalanceos,
liquidaciones), no un indicador direccional.

## Universo y pares

BTC, ETH, SOL, AVAX, LINK, SUI en 1h nativo con funding real. Pares
pre-registrados por proximidad económica: BTC-ETH, ETH-SOL, ETH-AVAX,
ETH-LINK, SOL-AVAX, SOL-LINK, SOL-SUI. Sin OI/order book: no se usan.

## Ecuaciones (congeladas)

```
beta_t  = OLS(log(P_a) ~ log(P_b), ventana 720)     # rolling
spread_t= log(P_a) - beta_t*log(P_b) - intercepto
ADF_t   = statsmodels.adfuller(spread, maxlag=1) sobre la ventana 720
z_t     = (spread_t - mean_720) / std_720
half_life = -ln(2)/phi, phi = coeficiente AR(1) del spread
```
Entrada: `|z| > 2` con `p_ADF < 0.05` y half-life entre 4 y 96 barras;
largo del spread barato / corto del caro. Salida: `|z| < 0.5`, half-life
fuera de rango o p_ADF >= 0.10. Rebalance: diario (24 barras) con fills en
el open siguiente. Book dollar-neutral equal weight por pierna; coste repo
11 bps RT por pierna y funding real en cada liquidación.

## Grid y entregables

Celda base + cuatro vecinos: entrada z 2.0 → 1.8/2.2 y ventana 720 →
576/864. Sin búsqueda adicional; DSR con N = 100. Por artefacto: IS/OOS
70/30 con benchmark equal-weight, Sharpe, Sortino, max DD y duración, win
rate, PF, Calmar, expectancy R y p05 de DD con mil permutaciones. Un
veredicto por celda (REGLA 1) y sin promoción sin batería v3.

## Riesgo y honestidad

Sizing dollar-neutral 0.5/0.5 por pierna, sin apalancamiento extra; una
posición por par; stops no artificiales (la salida z es la regla). Se
reporta el número de pares con ADF significativo por barra para que el
lector vea si el edge es estructural o artefacto de pocos pares. El test ADF
rodante sobre 720 barras es costoso: se cachea por par y ventana dentro del
artefacto, sin reutilizar código de marketing.

## Verificación

Known answers de OLS/half-life sobre datos sintéticos cointegrados, signo
del spread, neutralidad, causalidad, funding e identidad contable antes de
mercado; `pverify`, `guard --strict`, `doc_lint`.
