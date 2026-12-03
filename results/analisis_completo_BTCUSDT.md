# Análisis de Rallies y Caídas — BTCUSDT

**Fuente de datos:** `data/binance_klines_1h/BTCUSDT_1h.csv` + `data/binance_funding/BTCUSDT_funding.json`  
**Periodo cubierto:** 8 septiembre 2019 → 2 noviembre 2026  
**Total de barras (1h):** 62.687  
**Precio de la última barra:** ~97,000 USD (2 noviembre 2026, 15:00 UTC)

---

## 1. RALLIES (valle → pico)

### Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de rallies detectados | 873 |
| Rallies con ganancia ≥ 5 % | 487 |
| Rallies con ganancia ≥ 25 % | 108 |
| Rallies con ganancia ≥ 50 % | 17 |
| Rallies con ganancia ≥ 100 % | 2 |

### Top 10 rallyes

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Ganancia | RSI ini | RSI fin | ADX ini | ADX fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2020-12-11 11:00 | 2021-01-03 07:00 | 17,646.40 | 34,472.24 | +95.35% | 31.4 | 75.0 | 40.1 | 31.5 | 0.000100 | 0.001241 |
| 2 | 2020-12-21 12:00 | 2021-01-10 01:00 | 22,326.36 | 41,251.21 | +84.76% | 29.4 | 58.9 | 20.4 | 14.4 | 0.000302 | 0.001456 |
| 3 | 2020-12-18 15:00 | 2021-01-08 14:00 | 22,563.79 | 41,560.00 | +84.19% | 45.4 | 69.4 | 35.4 | 24.7 | 0.000535 | 0.000920 |
| 4 | 2020-03-13 01:00 | 2020-03-20 10:00 | 4,062.89 | 6,817.03 | +67.79% | 9.0 | 83.3 | 71.1 | 48.0 | -0.000161 | -0.000012 |
| 5 | 2021-01-27 14:00 | 2021-02-09 06:00 | 29,585.22 | 48,209.97 | +62.95% | 26.4 | 79.7 | 32.8 | 54.5 | 0.000100 | 0.001311 |
| 6 | 2021-07-20 09:00 | 2021-08-13 23:00 | 29,404.76 | 47,792.52 | +62.53% | 22.5 | 79.4 | 40.7 | 30.9 | -0.000126 | 0.000100 |
| 7 | 2021-09-26 07:00 | 2021-10-20 15:00 | 41,214.97 | 66,914.74 | +62.36% | 25.8 | 83.7 | 32.8 | 34.9 | 0.000025 | 0.000100 |
| 8 | 2020-12-24 02:00 | 2021-01-12 07:00 | 22,806.35 | 36,452.84 | +59.84% | 36.7 | 59.2 | 21.2 | 30.2 | 0.000100 | 0.000335 |
| 9 | 2020-12-09 07:00 | 2020-12-27 10:00 | 17,923.95 | 27,839.18 | +55.32% | 23.9 | 79.3 | 56.2 | 53.8 | 0.000100 | 0.000255 |
| 10 | 2021-09-28 23:00 | 2021-10-25 16:00 | 41,006.32 | 63,686.23 | +55.31% | 32.6 | 77.4 | 20.4 | 37.5 | 0.000098 | 0.000179 |

---

## 2. CAÍDAS (pico → valle)

### Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de caídas detectadas | 867 |
| Caídas con pérdida ≤ -5 % | 370 |
| Caídas con pérdida ≤ -25 % | 35 |
| Caídas con pérdida ≤ -50 % | 2 |

### Top 10 caídas

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Caída | RSI ini | RSI fin | ADX ini | ADX fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2020-02-27 16:00 | 2020-03-13 01:00 | 8,934.89 | 4,062.89 | -54.53% | 55.2 | 9.0 | 44.9 | 71.1 | 0.000100 | -0.000161 |
| 2 | 2020-03-05 19:00 | 2020-03-16 10:00 | 9,161.33 | 4,432.09 | -51.62% | 72.7 | 28.8 | 41.2 | 25.8 | 0.000195 | -0.000369 |
| 3 | 2020-03-02 21:00 | 2020-03-15 01:00 | 8,938.66 | 5,145.85 | -42.43% | 76.6 | 39.5 | 37.8 | 19.5 | 0.000100 | -0.000479 |
| 4 | 2020-03-10 12:00 | 2020-03-18 10:00 | 8,139.14 | 5,076.55 | -37.63% | 64.8 | 37.1 | 33.2 | 19.1 | 0.000100 | -0.000355 |
| 5 | 2025-11-16 09:00 | 2026-02-05 23:00 | 96,597.40 | 62,868.10 | -34.92% | 59.8 | 20.4 | 20.5 | 61.3 | 0.000100 | -0.000050 |
| 6 | 2025-12-04 02:00 | 2026-02-28 06:00 | 93,896.10 | 63,173.80 | -32.72% | 64.1 | 21.0 | 27.8 | 30.8 | -0.000004 | 0.000040 |
| 7 | 2025-11-30 16:00 | 2026-02-24 13:00 | 91,789.40 | 62,877.00 | -31.50% | 63.4 | 26.8 | 18.9 | 52.6 | 0.000039 | -0.000012 |
| 8 | 2025-10-06 18:00 | 2025-12-26 16:00 | 125,986.00 | 86,821.70 | -31.09% | 70.2 | 35.7 | 29.3 | 20.0 | 0.000058 | 0.000100 |
| 9 | 2025-10-05 04:00 | 2025-12-24 08:00 | 125,167.50 | 86,751.50 | -30.69% | 78.2 | 37.9 | 30.9 | 26.1 | 0.000086 | 0.000085 |
| 10 | 2026-01-14 20:00 | 2026-04-07 14:00 | 97,606.00 | 67,831.00 | -30.51% | 74.3 | 36.1 | 58.7 | 20.8 | 0.000041 | 0.000037 |

---

## 3. Lectura en lenguaje sencillo

### Rallies de BTCUSDT

| Indicador | Al INICIO (valle) | Al FIN (pico) |
|---|---|---|
| **RSI** | Casi siempre bajo (zona de sobreventa, menor a 45 en la gran mayoría). | Sube a zona de sobrecompra (60-85). |
| **MACD histograma** | Empieza negativo o cercano a cero (impulso bajista agotándose). | Termina positivo (impulso alcista confirmado). |
| **Precio vs EMA200/SMA200** | Empieza por debajo de las medias móviles largas. | Termina por encima de las medias móviles. |
| **Funding** | Mixto, generalmente cercano a cero. | Suele subir o mantenerse cerca de cero/positivo. |

**Patrón típico de rally:** RSI bajo al inicio (sobreventa), MACD negativo que se vuelve positivo, precio que cruza al alza por encima de sus medias móviles.

El rally más grande fue **+95.35%** (diciembre 2020 – enero 2021), pasando de 17,646.40 a 34,472.24 en 23 días.

### Caídas de BTCUSDT

| Indicador | Al INICIO (pico) | Al FIN (valle) |
|---|---|---|
| **RSI** | Casi siempre alto (zona de sobrecompra, mayor a 60 en la gran mayoría). | Baja a zona de sobreventa (menor a 40 en casi todas). |
| **MACD histograma** | Empieza positivo (impulso alcista agotándose). | Termina negativo (impulso bajista confirmado). |
| **Precio vs EMA200/SMA200** | Empieza por encima de las medias móviles largas. | Termina por debajo de las medias móviles. |
| **Funding** | Mixto, algunos positivos pequeños, algunos negativos. | Tendencia a bajar o volverse negativo. |

**Patrón típico de caída:** RSI alto al inicio (sobrecompra), MACD positivo que se vuelve negativo, precio que cruza a la baja por debajo de sus medias móviles.

La caída más grande fue **-54.53%** (febrero-marzo 2020), pasando de 8,934.89 a 4,062.89 en 14 días. Esta fue la caída del "Black Thursday" de marzo 2020.

---

## 4. Comparativa con otros pares

| Par | Periodo | Barras | Rallies ≥50% | Caídas ≤-50% | Max rally | Max caída |
|---|---|---|---|---|---|---|
| SOLUSDT | Sep 2020 → Nov 2026 | 53.769 | 36 | 10 | +259.9% | -70.9% |
| JUPUSDT | Ene 2024 → Oct 2026 | 24.053 | 17 | 2 | +259.9%* | -54.69% |
| SUIUSDT | May 2023 → Nov 2026 | 30.696 | 36 | 8 | +121.70% | -61.47% |
| XRPUSDT | Ene 2020 → Nov 2026 | 59.816 | 66 | 10 | +554.09% | -71.42% |
| 1000PEPEUSDT | May 2023 → Nov 2026 | 31.326 | 28 | 31 | +213.00% | -64.39% |
| ETHUSDT | Nov 2019 → Nov 2026 | 60.777 | 15 | 12 | +103.16% | -58.79% |
| BTCUSDT | Sep 2019 → Nov 2026 | 62.687 | 17 | 2 | +95.35% | -54.53% |

*\*JUP: rally máximo +259% (mismo movimiento de 2023-2024)*

BTCUSDT tiene menos rallies extremos (≥50%) que la mayoría de los altcoins, y muy pocas caídas ≥-50% (solo 2, ambas en marzo 2020). Es el activo más estable en términos de caídas profundas.

---

## Archivos CSV detallados

- `results/btc_rallies_indicadores.csv` — top 20 rallyes con todos los indicadores
- `results/btc_caidas_indicadores.csv` — top 20 caídas con todos los indicadores

---

**Nota:** Los precios se muestran en USD con 4 decimales. Los valores de funding están en tasa por 8h. Los precios son de cierre de vela 1h. Datos locales del repositorio, sin mercado en tiempo real posterior al 2 de noviembre de 2026.
