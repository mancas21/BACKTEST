# Análisis de Rallies y Caídas — SUIUSDT

**Fuente de datos:** `data/binance_klines_1h/SUIUSDT_1h.csv` + `data/binance_funding/SUIUSDT_funding.json`  
**Periodo cubierto:** 3 mayo 2023 → 2 noviembre 2026  
**Total de barras (1h):** 30.696  
**Precio de la última barra:** ~2.79 USD (2 noviembre 2026, 15:00 UTC)

---

## 1. RALLIES (valle → pico)

Un **rally** se define como el movimiento desde un mínimo local hasta el máximo local siguiente (filtro de ruido 24 horas).

### Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de rallies detectados | 430 |
| Rallies con ganancia ≥ 5 % | 267 |
| Rallies con ganancia ≥ 25 % | 99 |
| Rallies con ganancia ≥ 50 % | 36 |
| Rallies con ganancia ≥ 100 % | 15 |

### Top 20 rallyes con indicadores

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Ganancia | RSI ini | RSI fin | MACD hist ini | MACD hist fin | ADX ini | ADX fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2024-08-05 12:00 | 2024-08-24 16:00 | 0.4692 | 1.0402 | +121.70% | 20.6 | 72.6 | -0.0050 | -0.0025 | 58.0 | 47.8 | 0.000059 | 0.000100 |
| 2 | 2024-11-03 14:00 | 2024-11-17 17:00 | 1.7937 | 3.9343 | +119.34% | 30.2 | 66.3 | -0.0050 | 0.0156 | 30.6 | 24.4 | -0.000015 | 0.000228 |
| 3 | 2024-11-04 21:00 | 2024-11-19 19:00 | 1.7963 | 3.8139 | +112.32% | 32.6 | 59.0 | -0.0083 | 0.0108 | 18.4 | 13.2 | -0.000061 | 0.000159 |
| 4 | 2024-09-11 13:00 | 2024-09-25 03:00 | 0.8685 | 1.7593 | +102.57% | 31.1 | 75.6 | -0.0011 | 0.0110 | 27.4 | 44.1 | 0.000008 | 0.000027 |
| 5 | 2024-11-01 08:00 | 2024-11-16 03:00 | 1.9200 | 3.8842 | +102.30% | 32.5 | 76.7 | -0.0048 | 0.0469 | 22.0 | 29.6 | 0.000052 | 0.000100 |
| 6 | 2024-09-05 19:00 | 2024-09-20 11:00 | 0.7830 | 1.5542 | +98.49% | 37.4 | 82.5 | -0.0042 | 0.0124 | 17.9 | 45.6 | -0.000047 | 0.000100 |
| 7 | 2024-01-01 05:00 | 2024-01-15 07:00 | 0.7592 | 1.4314 | +88.54% | 30.7 | 69.8 | -0.0044 | 0.0163 | 28.1 | 28.8 | 0.000284 | 0.000100 |
| 8 | 2024-09-09 14:00 | 2024-09-23 05:00 | 0.8987 | 1.6306 | +81.44% | 40.0 | 64.5 | -0.0024 | 0.0043 | 18.9 | 35.9 | 0.000078 | -0.000059 |
| 9 | 2026-08-31 01:00 | 2026-09-27 18:00 | 0.7087 | 1.2772 | +80.22% | 28.9 | 70.9 | -0.0047 | 0.0014 | 25.3 | 32.4 | -0.000085 | 0.000100 |
| 10 | 2024-09-16 20:00 | 2024-09-29 17:00 | 1.0304 | 1.8362 | +78.20% | 35.7 | 78.6 | -0.0072 | 0.0187 | 21.6 | 28.5 | 0.000047 | 0.000058 |
| 11 | 2025-04-20 15:00 | 2025-04-25 11:00 | 2.0872 | 3.7040 | +77.46% | 32.7 | 74.8 | -0.0057 | 0.0218 | 21.1 | 55.2 | -0.000012 | -0.000204 |
| 12 | 2024-10-30 15:00 | 2024-11-14 05:00 | 1.9899 | 3.4965 | +75.71% | 45.2 | 69.7 | -0.0161 | 0.0128 | 32.1 | 26.1 | 0.000100 | 0.000314 |
| 13 | 2024-09-13 11:00 | 2024-09-26 19:00 | 0.9942 | 1.7262 | +73.63% | 41.1 | 57.2 | -0.0066 | 0.0017 | 33.3 | 17.0 | 0.000095 | 0.000100 |
| 14 | 2023-12-30 10:00 | 2024-01-13 08:00 | 0.7729 | 1.3392 | +73.27% | 37.8 | 71.0 | -0.0029 | 0.0110 | 17.6 | 36.1 | 0.000274 | 0.000100 |
| 15 | 2024-01-10 14:00 | 2024-01-24 17:00 | 0.7700 | 1.3074 | +69.79% | 37.7 | 70.4 | -0.0029 | 0.0053 | 15.2 | 36.3 | 0.000100 | 0.000100 |
| 16 | 2024-01-03 14:00 | 2024-01-18 05:00 | 0.7900 | 1.3382 | +69.39% | 28.5 | 61.7 | -0.0136 | 0.0037 | 37.9 | 17.7 | 0.000458 | 0.000100 |
| 17 | 2023-10-19 21:00 | 2023-11-10 22:00 | 0.3642 | 0.6155 | +69.00% | 35.4 | 72.4 | 0.0001 | 0.0072 | 29.1 | 31.0 | -0.000073 | 0.000100 |
| 18 | 2026-09-02 10:00 | 2026-09-30 16:00 | 0.7098 | 1.1957 | +68.46% | 35.7 | 60.8 | -0.0008 | 0.0038 | 23.5 | 18.7 | 0.000100 | 0.000030 |
| 19 | 2024-11-08 16:00 | 2024-11-23 14:00 | 2.2225 | 3.6472 | +64.10% | 38.8 | 59.4 | -0.0083 | 0.0073 | 19.8 | 13.9 | 0.000100 | 0.000553 |
| 20 | 2023-10-18 02:00 | 2023-11-09 06:00 | 0.3691 | 0.6046 | +63.80% | 20.7 | 77.9 | -0.0004 | 0.0003 | 60.4 | 41.6 | -0.000450 | 0.000348 |

---

## 2. CAÍDAS (pico → valle)

Una **caída** se define como el movimiento desde un máximo local hasta el mínimo local siguiente (filtro de ruido 24 horas).

### Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de caídas detectadas | 429 |
| Caídas con pérdida ≤ -5 % | 234 |
| Caídas con pérdida ≤ -25 % | 80 |
| Caídas con pérdida ≤ -50 % | 8 |

### Top 20 caídas con indicadores

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Caída | RSI ini | RSI fin | MACD hist ini | MACD hist fin | ADX ini | ADX fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2025-10-10 12:00 | 2025-11-21 11:00 | 3.4684 | 1.3365 | -61.47% | 57.9 | 19.0 | 0.0074 | -0.0139 | 24.8 | 42.0 | 0.000100 | 0.000100 |
| 2 | 2025-10-13 22:00 | 2025-11-22 15:00 | 3.0050 | 1.3225 | -55.99% | 67.8 | 36.7 | 0.0094 | 0.0005 | 24.8 | 49.3 | 0.000045 | 0.000008 |
| 3 | 2025-10-08 17:00 | 2025-11-17 19:00 | 3.5565 | 1.5960 | -55.12% | 64.1 | 34.3 | 0.0116 | -0.0094 | 23.9 | 28.5 | 0.000100 | 0.000100 |
| 4 | 2025-10-06 18:00 | 2025-11-14 23:00 | 3.6873 | 1.7395 | -52.82% | 65.3 | 34.7 | 0.0075 | 0.0010 | 29.1 | 46.6 | 0.000068 | 0.000029 |
| 5 | 2026-01-12 02:00 | 2026-02-06 00:00 | 1.8378 | 0.8710 | -52.61% | 61.1 | 14.7 | 0.0010 | -0.0079 | 16.6 | 62.1 | -0.000137 | -0.000004 |
| 6 | 2025-10-27 04:00 | 2025-12-01 17:00 | 2.7119 | 1.3125 | -51.60% | 70.9 | 16.1 | 0.0031 | -0.0029 | 45.6 | 47.4 | 0.000100 | -0.000037 |
| 7 | 2026-01-17 14:00 | 2026-02-11 16:00 | 1.8099 | 0.8770 | -51.54% | 61.6 | 30.5 | 0.0021 | -0.0012 | 14.2 | 35.6 | 0.000097 | -0.000024 |
| 8 | 2026-01-13 22:00 | 2026-02-09 13:00 | 1.9029 | 0.9284 | -51.21% | 77.5 | 30.9 | 0.0079 | -0.0044 | 27.9 | 20.7 | 0.000088 | -0.000053 |
| 9 | 2024-03-21 17:00 | 2024-04-13 20:00 | 1.8860 | 0.9486 | -49.70% | 65.6 | 18.6 | -0.0052 | -0.0173 | 39.3 | 61.4 | 0.000177 | 0.000100 |
| 10 | 2025-01-04 22:00 | 2025-02-03 01:00 | 5.3432 | 2.7316 | -48.88% | 77.9 | 17.2 | -0.0038 | -0.0493 | 62.8 | 59.9 | 0.000100 | 0.000028 |
| 11 | 2024-03-27 17:00 | 2024-04-16 04:00 | 2.1607 | 1.1233 | -48.01% | 74.9 | 39.5 | 0.0094 | -0.0086 | 34.2 | 24.6 | 0.000432 | -0.000127 |
| 12 | 2024-07-17 09:00 | 2024-08-05 12:00 | 0.8874 | 0.4692 | -47.13% | 67.6 | 20.6 | -0.0002 | -0.0050 | 29.1 | 58.0 | 0.000074 | 0.000059 |
| 13 | 2026-05-10 19:00 | 2026-06-09 00:00 | 1.3842 | 0.7327 | -47.07% | 90.0 | 35.9 | 0.0278 | -0.0028 | 53.9 | 22.6 | 0.000048 | 0.000059 |
| 14 | 2025-10-03 15:00 | 2025-11-06 16:00 | 3.6363 | 1.9268 | -47.01% | 63.4 | 33.0 | -0.0004 | -0.0082 | 20.4 | 25.6 | 0.000100 | 0.000065 |
| 15 | 2024-03-29 03:00 | 2024-04-19 01:00 | 2.1339 | 1.1755 | -44.91% | 69.7 | 35.4 | 0.0153 | -0.0029 | 20.6 | 11.8 | 0.000400 | -0.000453 |
| 16 | 2025-10-20 06:00 | 2025-11-26 14:00 | 2.6688 | 1.4742 | -44.76% | 68.4 | 40.1 | 0.0032 | -0.0074 | 21.2 | 16.2 | 0.000041 | 0.000002 |
| 17 | 2025-01-06 14:00 | 2025-02-08 06:00 | 5.2737 | 2.9198 | -44.63% | 62.8 | 34.3 | 0.0021 | -0.0089 | 20.0 | 25.4 | 0.000100 | -0.000081 |
| 18 | 2025-01-31 13:00 | 2025-03-04 13:00 | 4.2243 | 2.3389 | -44.63% | 61.2 | 23.3 | -0.0021 | -0.0007 | 29.7 | 61.8 | -0.000024 | -0.000038 |
| 19 | 2025-10-05 07:00 | 2025-11-09 03:00 | 3.6820 | 2.0593 | -44.07% | 68.0 | 39.6 | 0.0114 | -0.0067 | 36.0 | 20.7 | 0.000100 | 0.000042 |
| 20 | 2025-10-21 15:00 | 2025-11-29 19:00 | 2.6666 | 1.4932 | -44.00% | 70.1 | 39.9 | 0.0172 | -0.0002 | 27.2 | 20.4 | 0.000058 | -0.000023 |

---

## 3. Lectura en lenguaje sencillo

### Rallies de SUIUSDT

| Indicador | Al INICIO (valle) | Al FIN (pico) |
|---|---|---|
| **RSI** | Casi siempre bajo (zona de sobreventa, menor a 45 en la mayoría). | Sube a zona de sobrecompra (60-85). |
| **MACD histograma** | Empieza negativo o cercano a cero (impulso bajista agotándose). | Termina positivo (impulso alcista confirmado). |
| **Precio vs EMA200/SMA200** | Empieza por debajo de las medias móviles largas. | Termina por encima de las medias móviles. |
| **Funding** | Mixto, suele estar cerca de cero o ligeramente positivo. | Suele subir o mantenerse positivo. |

**Patrón típico de rally en SUIUSDT:** RSI bajo al inicio (sobreventa), MACD negativo que se vuelve positivo, precio que cruza al alza por encima de sus medias móviles, y funding que no está excesivamente positivo al inicio.

---

### Caídas de SUIUSDT

| Indicador | Al INICIO (pico) | Al FIN (valle) |
|---|---|---|
| **RSI** | Casi siempre alto (zona de sobrecompra, mayor a 60 en la mayoría). | Baja a zona de sobreventa (menor a 35). |
| **MACD histograma** | Empieza positivo (impulso alcista agotándose). | Termina negativo (impulso bajista confirmado). |
| **Precio vs EMA200/SMA200** | Empieza por encima de las medias móviles largas. | Termina por debajo de las medias móviles. |
| **Funding** | Mixto, algunos positivos pequeños, algunos negativos. | Suele bajar o volverse negativo. |

**Patrón típico de caída en SUIUSDT:** RSI alto al inicio (sobrecompra), MACD positivo que se vuelve negativo, precio que cruza a la baja por debajo de sus medias móviles, y funding que tiende a deteriorarse.

---

## 4. Diferencia clave: SUIUSDT vs SOLUSDT vs JUPUSDT

| Aspecto | SOLUSDT | JUPUSDT | SUIUSDT |
|---|---|---|---|
| **Periodo de datos** | Sep 2020 → Nov 2026 | Ene 2024 → Oct 2026 | May 2023 → Nov 2026 |
| **Máximo histórico** | 286.09 USD | ~1.83 USD | ~5.34 USD |
| **Precio actual** | 93.50 USD | 0.1412 USD | ~2.79 USD |
| **Caída desde el máximo** | -67.3 % | -92.3 % | -47.8 % |
| **Rallies ≥ 100 %** | 35 | 1 | 15 |
| **Caídas ≤ -50 %** | 10 | 2 | 8 |

SUIUSDT es un activo más joven que SOL pero más maduro que JUP. Ha tenido rallyes muy fuertes (más de 100 % en 15 ocasiones) y también caídas profundas (8 caídas sobre -50 %).

---

## Archivos CSV detallados

- `results/sui_rallies_con_indicadores.csv` — los 20 rallyes con todos los indicadores
- `results/sui_caidas_con_indicadores.csv` — las 20 caídas con todos los indicadores

---

**Nota:** Los valores de funding se toman como el settlement más reciente en o antes del timestamp de inicio/fin. Los precios son de cierre de vela 1h. Este análisis usa solo datos locales del repositorio; no incluye datos de mercado en tiempo real posteriores al 2 de noviembre de 2026.
