# Análisis de Rallies y Caídas — ETHUSDT

**Fuente de datos:** `data/binance_klines_1h/ETHUSDT_1h.csv` + `data/binance_funding/ETHUSDT_funding.json`  
**Periodo cubierto:** 27 noviembre 2019 → 2 noviembre 2026  
**Total de barras (1h):** 60.777  
**Precio de la última barra:** ~2,800 USD (2 noviembre 2026, 15:00 UTC)

---

## 1. RALLIES (valle → pico)

### Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de rallies detectados | 839 |
| Rallies con ganancia ≥ 5 % | 462 |
| Rallies con ganancia ≥ 25 % | 90 |
| Rallies con ganancia ≥ 50 % | 15 |
| Rallies con ganancia ≥ 100 % | 2 |

### Top 10 rallyes

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Ganancia | RSI ini | RSI fin | ADX ini | ADX fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2021-04-23 07:00 | 2021-05-12 03:00 | 2,135.44 | 4,338.41 | +103.16% | 25.2 | 74.3 | 39.8 | 25.9 | 0.000390 | 0.000100 |
| 2 | 2021-04-20 06:00 | 2021-05-10 08:00 | 2,078.49 | 4,172.66 | +100.75% | 36.7 | 74.2 | 36.0 | 31.4 | 0.000100 | 0.000664 |
| 3 | 2021-04-24 11:00 | 2021-05-14 15:00 | 2,179.70 | 4,132.09 | +89.57% | 35.3 | 67.8 | 31.2 | 27.1 | 0.000301 | 0.000100 |
| 4 | 2021-01-02 00:00 | 2021-01-07 17:00 | 720.80 | 1,275.48 | +76.95% | 36.4 | 69.3 | 27.6 | 19.0 | 0.000256 | 0.001766 |
| 5 | 2021-04-18 11:00 | 2021-05-04 12:00 | 2,055.23 | 3,486.70 | +69.65% | 20.5 | 68.4 | 61.4 | 31.5 | 0.000222 | 0.000707 |
| 6 | 2022-07-13 12:00 | 2022-07-31 20:00 | 1,028.44 | 1,719.71 | +67.22% | 34.4 | 56.7 | 31.6 | 16.0 | -0.000197 | 0.000055 |
| 7 | 2022-07-05 15:00 | 2022-07-28 20:00 | 1,092.40 | 1,756.42 | +60.79% | 37.5 | 73.0 | 32.9 | 46.2 | 0.000018 | 0.000100 |
| 8 | 2022-06-30 13:00 | 2022-07-20 14:00 | 1,007.08 | 1,604.81 | +59.35% | 21.8 | 63.0 | 53.4 | 29.3 | -0.000068 | -0.000042 |
| 9 | 2022-07-02 03:00 | 2022-07-22 11:00 | 1,037.28 | 1,638.18 | +57.93% | 39.4 | 69.9 | 16.9 | 30.5 | -0.000004 | 0.000100 |
| 10 | 2022-07-03 13:00 | 2022-07-24 21:00 | 1,041.75 | 1,622.00 | +55.70% | 38.1 | 60.9 | 12.5 | 24.7 | 0.000023 | 0.000100 |

---

## 2. CAÍDAS (pico → valle)

### Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de caídas detectadas | 842 |
| Caídas con pérdida ≤ -5 % | 368 |
| Caídas con pérdida ≤ -25 % | 162 |
| Caídas con pérdida ≤ -50 % | 12 |

### Top 10 caídas

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Caída | RSI ini | RSI fin | ADX ini | ADX fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2020-02-29 05:00 | 2020-03-13 01:00 | 232.28 | 95.73 | -58.79% | 59.2 | 14.3 | 16.9 | 73.9 | 0.000410 | 0.000100 |
| 2 | 2025-01-31 15:00 | 2025-04-07 06:00 | 3,426.21 | 1,430.48 | -58.25% | 77.6 | 14.6 | 36.6 | 61.9 | 0.000080 | -0.000038 |
| 3 | 2022-05-17 13:00 | 2022-06-18 20:00 | 2,099.02 | 903.26 | -56.97% | 60.6 | 14.8 | 21.5 | 38.8 | -0.000103 | -0.000076 |
| 4 | 2020-03-02 21:00 | 2020-03-16 10:00 | 233.00 | 101.00 | -56.65% | 72.9 | 27.1 | 35.2 | 29.1 | 0.000100 | 0.000100 |
| 5 | 2022-05-10 12:00 | 2022-06-14 01:00 | 2,443.15 | 1,101.62 | -54.91% | 60.2 | 24.2 | 33.5 | 45.9 | 0.000061 | -0.000041 |
| 6 | 2020-03-07 15:00 | 2020-03-18 10:00 | 246.90 | 111.59 | -54.80% | 68.6 | 37.2 | 39.2 | 17.7 | 0.000100 | 0.000100 |
| 7 | 2025-11-02 04:00 | 2026-02-05 23:00 | 3,907.21 | 1,824.95 | -53.29% | 63.8 | 21.8 | 10.7 | 52.9 | 0.000067 | -0.000078 |
| 8 | 2022-05-13 14:00 | 2022-06-15 08:00 | 2,126.06 | 1,028.95 | -51.60% | 60.1 | 27.3 | 20.2 | 20.1 | -0.000160 | -0.000164 |
| 9 | 2021-05-18 11:00 | 2021-06-22 13:00 | 3,538.74 | 1,726.49 | -51.21% | 56.9 | 24.4 | 17.7 | 33.9 | 0.000100 | 0.000044 |
| 10 | 2025-02-03 23:00 | 2025-04-09 03:00 | 2,878.69 | 1,417.96 | -50.74% | 62.2 | 25.4 | 43.7 | 30.9 | -0.000251 | -0.000048 |

---

## 3. Lectura en lenguaje sencillo

### Rallies de ETHUSDT

| Indicador | Al INICIO (valle) | Al FIN (pico) |
|---|---|---|
| **RSI** | Casi siempre bajo (zona de sobreventa, menor a 45 en la gran mayoría). | Sube a zona de sobrecompra (60-85). |
| **MACD histograma** | Empieza negativo o cercano a cero (impulso bajista agotándose). | Termina positivo (impulso alcista confirmado). |
| **Precio vs EMA200/SMA200** | Empieza por debajo de las medias móviles largas. | Termina por encima de las medias móviles. |
| **Funding** | Mixto, generalmente cercano a cero o ligeramente positivo. | Suele subir o mantenerse cerca de cero/positivo. |

**Patrón típico de rally:** RSI bajo al inicio (sobreventa), MACD negativo que se vuelve positivo, precio que cruza al alza por encima de sus medias móviles.

El rally más grande fue **+103.16%** (abril-mayo 2021), pasando de 2,135.44 a 4,338.41 en 19 días.

### Caídas de ETHUSDT

| Indicador | Al INICIO (pico) | Al FIN (valle) |
|---|---|---|
| **RSI** | Casi siempre alto (zona de sobrecompra, mayor a 60 en la gran mayoría). | Baja a zona de sobreventa (menor a 40 en casi todas). |
| **MACD histograma** | Empieza positivo (impulso alcista agotándose). | Termina negativo (impulso bajista confirmado). |
| **Precio vs EMA200/SMA200** | Empieza por encima de las medias móviles largas. | Termina por debajo de las medias móviles. |
| **Funding** | Mixto, algunos positivos pequeños, algunos negativos. | Tendencia a bajar o volverse negativo. |

**Patrón típico de caída:** RSI alto al inicio (sobrecompra), MACD positivo que se vuelve negativo, precio que cruza a la baja por debajo de sus medias móviles.

La caída más grande fue **-58.79%** (febrero-marzo 2020), pasando de 232.28 a 95.73 en 12 días. Esta fue la caída del "Black Thursday" de marzo 2020.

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

*\*JUP: rally máximo +259% (mismo movimiento de 2023-2024)*

ETHUSDT tiene menos rallies extremos (≥50%) que SOL, XRP o PEPE, pero más que SUI y JUP. Sus caídas ≥-50% son 12, similar a XRP y más que SOL/JUP/SUI.

---

## Archivos CSV detallados

- `results/eth_rallies_indicadores.csv` — top 20 rallyes con todos los indicadores
- `results/eth_caidas_indicadores.csv` — top 20 caídas con todos los indicadores

---

**Nota:** Los precios se muestran en USD con 4 decimales. Los valores de funding están en tasa por 8h. Los precios son de cierre de vela 1h. Datos locales del repositorio, sin mercado en tiempo real posterior al 2 de noviembre de 2026.
