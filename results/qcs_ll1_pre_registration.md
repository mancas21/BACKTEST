# Pre-registro — QCS-LL1: lead-lag cross-asset (BTC/ETH → alts)

Date: 2026-12-03. Escrito ANTES de la primera corrida.

## Arquetipo e hipótesis

**A1 — Cross-asset lead-lag / information propagation.** Hipótesis: los
perps de mayor liquidez (BTC, ETH) descubren precio antes que los alts de
mayor beta (SOL, AVAX, LINK); el movimiento del líder en las últimas barras
contiene información sobre el retorno futuro del seguidor después de
controlar su beta. La contraparte es el flujo minorista que reacciona con
retraso al movimiento del líder. No es un cruce de medias.

## Universo y datos

* Líderes: BTCUSDT, ETHUSDT (1h nativo).
* Seguidores: SOLUSDT, AVAXUSDT, LINKUSDT (1h nativo), todos con funding
  real en `data/binance_funding`.
* Alineación por timestamp de cierre 1h; señal en barra cerrada, fill en el
  open siguiente; funding real en liquidaciones; coste repo 11 bps RT.
* Sin OI/liquidaciones/order book: no se usan como señal.

## Ecuaciones (congeladas)

```
r_L(t,k)   = close_L(t)/close_L(t-k) - 1        k = 3 (pre-registrado)
r_i(t,k)   = close_i(t)/close_i(t-k) - 1
beta_i(t)  = rolling_cov(r_i, r_L, 240) / rolling_var(r_L, 240)
resid_i(t) = r_i(t,k) - beta_i(t)*r_L(t,k)
z_i(t)     = cross-sectional z(resid_i) sobre los seguidores
```
Entrada: `z_i > +1` (largo) o `z_i < -1` (corto) en el open siguiente, solo
si la correlación líder-seguidor de las últimas 240 barras es positiva y el
régimen ER de BTC >= 0.25. Salida: `|z| < 0.25` o max_hold 24 barras.
Un libro por seguidor, dollar-neutral cuando hay señales largas y cortas;
si falta un lado se reporta el lado disponible con su exposición neta.

## Grid y entregables

* Celda base más cuatro vecinos: `k` 3 → 2/4 (±~20% redondeado) y
  `entry_z` 1.0 → 0.8/1.2. Sin búsqueda adicional.
* por artefacto: IS/OOS 70/30, retorno vs equal-weight benchmark, Sharpe,
  Sortino, max DD y duración, win rate, PF, Calmar, expectancy R, DSR con
  N = 100, matriz de sensibilidad y p05 de DD con mil permutaciones.
* Un veredicto por celda (REGLA 1). Sin promoción sin batería v3.

## Riesgo

Sizing vol-target normalizado a gross 1.0 por libro, cap de apalancamiento
1.5x declarado, sin stops artificiales: max_hold es la única salida
temporal. Cada fill paga fee+slip en ambos lados.

## Verificación

Known answers de signo de beta, causalidad por truncamiento, neutralidad,
funding e identidad contable antes de mercado; `pverify`; `guard --strict`;
`doc_lint`. Sin OI/CVD se declara NO DATA cualquier extensión del arquetipo
que lo requiera.
