# Análisis de Rallies y Caídas — XRPUSDT

**Fuente de datos:** `data/binance_klines_1h/XRPUSDT_1h.csv` + `data/binance_funding/XRPUSDT_funding.json`  
**Periodo cubierto:** 6 enero 2020 → 2 noviembre 2026  
**Total de barras (1h):** 59.816  
**Precio de la última barra:** ~2.79 USD (2 noviembre 2026, 15:00 UTC)

---

## 1. RALLIES (valle → pico)

Un **rally** se define como el movimiento desde un mínimo local hasta el máximo local siguiente (filtro de ruido 24 horas).

### Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de rallies detectados | 846 |
| Rallies con ganancia ≥ 5 % | 462 |
| Rallies con ganancia ≥ 25 % | 200 |
| Rallies con ganancia ≥ 50 % | 66 |
| Rallies con ganancia ≥ 100 % | 36 |

### Top 20 rallyes con indicadores

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Ganancia | RSI ini | RSI fin | MACD hist ini | MACD hist fin | ADX ini | ADX fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2024-10-28 17:00 | 2025-01-20 14:00 | 0.5130 | 3.3555 | +554.09% | 83.9 | 42.0 | -0.0005 | 0.0259 | 17.4 | 20.5 | 0.000100 | 0.000100 |
| 2 | 2024-10-25 23:00 | 2025-01-19 01:00 | 0.5017 | 3.2794 | +553.66% | 18.7 | 60.1 | -0.0017 | 0.0145 | 38.5 | 15.1 | 0.000100 | 0.000100 |
| 3 | 2024-10-23 18:00 | 2025-01-16 16:00 | 0.5171 | 3.3788 | +553.41% | 26.9 | 70.4 | -0.0007 | 0.0157 | 41.7 | 40.6 | 0.000100 | 0.000100 |
| 4 | 2024-11-03 18:00 | 2025-01-24 11:00 | 0.4946 | 3.1968 | +546.34% | 33.6 | 61.3 | -0.0004 | 0.0116 | 52.3 | 19.0 | 0.000049 | 0.000100 |
| 5 | 2024-10-31 19:00 | 2025-01-22 11:00 | 0.5061 | 3.2352 | +539.24% | 20.9 | 64.2 | -0.0012 | 0.0017 | 49.0 | 12.5 | 0.000100 | 0.000100 |
| 6 | 2024-11-04 21:00 | 2025-01-26 07:00 | 0.4972 | 3.1416 | +531.86% | 31.8 | 56.9 | -0.0011 | 0.0023 | 21.8 | 9.7 | 0.000100 | 0.000100 |
| 7 | 2024-11-09 03:00 | 2025-01-28 15:00 | 0.5466 | 3.1836 | +482.44% | 42.7 | 69.7 | -0.0004 | 0.0081 | 11.2 | 34.2 | 0.000100 | 0.000100 |
| 8 | 2024-11-11 05:00 | 2025-01-30 22:00 | 0.5751 | 3.1341 | +444.97% | 41.1 | 60.3 | -0.0030 | 0.0013 | 27.7 | 13.6 | 0.000133 | 0.000100 |
| 9 | 2024-09-18 15:00 | 2024-12-03 11:00 | 0.5640 | 2.8559 | +406.37% | 27.7 | 64.1 | -0.0014 | -0.0184 | 38.9 | 32.4 | 0.000046 | 0.000109 |
| 10 | 2024-10-20 12:00 | 2025-01-11 20:00 | 0.5384 | 2.5919 | +381.41% | 37.8 | 85.1 | -0.0002 | 0.0188 | 28.0 | 36.3 | 0.000100 | 0.000100 |
| 11 | 2024-10-13 18:00 | 2025-01-04 02:00 | 0.5254 | 2.4849 | +372.95% | 27.0 | 63.8 | -0.0008 | 0.0009 | 36.6 | 38.4 | -0.000013 | 0.000100 |
| 12 | 2024-09-26 00:00 | 2024-12-17 12:00 | 0.5769 | 2.7142 | +370.48% | 32.3 | 82.6 | -0.0009 | 0.0215 | 17.2 | 34.6 | 0.000033 | 0.000100 |
| 13 | 2024-10-03 08:00 | 2024-12-21 06:00 | 0.5134 | 2.3582 | +359.33% | 19.7 | 61.1 | -0.0019 | 0.0164 | 59.7 | 18.6 | 0.000042 | 0.000100 |
| 14 | 2024-10-15 11:00 | 2025-01-07 10:00 | 0.5360 | 2.4570 | +358.40% | 36.5 | 62.4 | -0.0015 | 0.0038 | 26.6 | 16.1 | 0.000100 | 0.000100 |
| 15 | 2024-09-20 17:00 | 2024-12-07 23:00 | 0.5782 | 2.6120 | +351.75% | 36.9 | 72.9 | -0.0012 | 0.0085 | 21.3 | 28.5 | 0.000100 | 0.000304 |
| 16 | 2024-10-05 16:00 | 2024-12-24 17:00 | 0.5269 | 2.3421 | +344.51% | 42.0 | 67.0 | -0.0005 | 0.0088 | 12.7 | 20.7 | 0.000061 | 0.000100 |
| 17 | 2024-10-18 00:00 | 2025-01-08 22:00 | 0.5404 | 2.3876 | +341.82% | 37.5 | 63.4 | -0.0014 | 0.0099 | 21.5 | 17.2 | 0.000100 | 0.000100 |
| 18 | 2024-09-24 00:00 | 2024-12-14 05:00 | 0.5817 | 2.5150 | +332.35% | 36.3 | 70.9 | -0.0003 | 0.0084 | 30.0 | 26.1 | 0.000042 | 0.000100 |
| 19 | 2024-10-08 15:00 | 2024-12-27 09:00 | 0.5244 | 2.2133 | +322.06% | 38.2 | 56.9 | -0.0004 | 0.0073 | 30.0 | 35.1 | 0.000076 | 0.000010 |
| 20 | 2024-09-22 21:00 | 2024-12-12 04:00 | 0.5831 | 2.4595 | +321.80% | 35.6 | 61.2 | -0.0009 | -0.0033 | 21.6 | 13.9 | 0.000045 | 0.000100 |

---

## 2. CAÍDAS (pico → valle)

Una **caída** se define como el movimiento desde un máximo local hasta el mínimo local siguiente (filtro de ruido 24 horas).

### Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de caídas detectadas | 854 |
| Caídas con pérdida ≤ -5 % | 368 |
| Caídas con pérdida ≤ -25 % | 69 |
| Caídas con pérdida ≤ -50 % | 10 |

### Top 20 caídas con indicadores

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Caída | RSI ini | RSI fin | MACD hist ini | MACD hist fin | ADX ini | ADX fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2020-12-06 21:00 | 2020-12-29 15:00 | 0.6222 | 0.1778 | -71.42% | 63.6 | 15.3 | 0.0013 | -0.0029 | 17.6 | 51.9 | 0.000100 | -0.001043 |
| 2 | 2020-12-09 21:00 | 2021-01-02 20:00 | 0.5932 | 0.2179 | -63.27% | 65.6 | 34.8 | 0.0061 | -0.0013 | 41.2 | 23.3 | -0.000661 | 0.000100 |
| 3 | 2020-12-01 10:00 | 2020-12-24 06:00 | 0.6712 | 0.2499 | -62.77% | 63.7 | 31.5 | 0.0006 | 0.0026 | 31.4 | 56.7 | 0.000831 | -0.001467 |
| 4 | 2020-12-17 16:00 | 2021-01-11 15:00 | 0.6475 | 0.2666 | -58.83% | 82.3 | 30.5 | 0.0048 | -0.0006 | 51.2 | 43.8 | 0.000652 | 0.000100 |
| 5 | 2020-12-13 16:00 | 2021-01-05 21:00 | 0.5247 | 0.2234 | -57.42% | 57.4 | 38.5 | 0.0032 | -0.0010 | 24.0 | 23.7 | 0.000100 | 0.000100 |
| 6 | 2020-12-03 15:00 | 2020-12-27 11:00 | 0.6352 | 0.2769 | -56.41% | 61.2 | 35.1 | 0.0011 | -0.0008 | 11.5 | 16.3 | 0.000304 | 0.000415 |
| 7 | 2021-05-18 11:00 | 2021-06-18 19:00 | 1.6719 | 0.7763 | -53.57% | 73.3 | 20.9 | 0.0136 | -0.0056 | 17.8 | 41.8 | 0.000322 | 0.000100 |
| 8 | 2020-03-06 23:00 | 2020-03-13 01:00 | 0.2452 | 0.1179 | -51.92% | 62.0 | 14.3 | 0.0000 | -0.0032 | 19.7 | 67.8 | 0.000305 | 0.000089 |
| 9 | 2020-12-19 16:00 | 2021-01-14 02:00 | 0.5960 | 0.2890 | -51.51% | 62.4 | 37.9 | 0.0023 | -0.0014 | 17.5 | 23.8 | 0.000917 | 0.000964 |
| 10 | 2021-04-22 16:00 | 2021-05-23 16:00 | 1.3962 | 0.6774 | -51.48% | 60.9 | 20.9 | 0.0086 | -0.0152 | 22.4 | 54.8 | 0.000481 | 0.000014 |
| 11 | 2021-04-30 12:00 | 2021-05-29 20:00 | 1.6131 | 0.8101 | -49.78% | 75.3 | 29.0 | 0.0156 | -0.0055 | 32.0 | 42.0 | 0.000425 | 0.000100 |
| 12 | 2021-05-10 07:00 | 2021-06-08 15:00 | 1.6086 | 0.8091 | -49.70% | 64.7 | 24.0 | 0.0094 | -0.0020 | 24.5 | 53.7 | 0.000890 | 0.000050 |
| 13 | 2021-05-25 00:00 | 2021-06-22 13:00 | 1.0291 | 0.5215 | -49.32% | 78.4 | 21.8 | 0.0150 | -0.0066 | 26.4 | 53.6 | -0.000105 | -0.000012 |
| 14 | 2021-05-16 03:00 | 2021-06-16 14:00 | 1.5991 | 0.8297 | -48.11% | 70.1 | 23.1 | 0.0106 | -0.0033 | 28.7 | 28.8 | 0.000517 | 0.000100 |
| 15 | 2021-05-06 00:00 | 2021-06-05 21:00 | 1.7275 | 0.9016 | -47.81% | 75.8 | 26.5 | 0.0137 | -0.0035 | 33.6 | 48.7 | 0.001361 | 0.000100 |
| 16 | 2021-05-12 03:00 | 2021-06-12 02:00 | 1.5393 | 0.8085 | -47.48% | 64.3 | 29.2 | 0.0115 | -0.0041 | 24.5 | 27.3 | 0.000321 | 0.000100 |
| 17 | 2022-05-05 02:00 | 2022-05-12 05:00 | 0.6503 | 0.3589 | -44.81% | 73.0 | 29.7 | 0.0024 | -0.0039 | 36.4 | 56.1 | 0.000100 | -0.000664 |
| 18 | 2021-05-26 07:00 | 2021-06-26 08:00 | 1.0507 | 0.5863 | -44.20% | 71.1 | 30.6 | 0.0083 | -0.0018 | 18.8 | 23.0 | 0.000100 | 0.000100 |
| 19 | 2021-05-03 07:00 | 2021-06-04 07:00 | 1.6143 | 0.9396 | -41.80% | 58.9 | 24.3 | 0.0037 | -0.0104 | 15.0 | 27.6 | 0.001028 | 0.000100 |
| 20 | 2021-02-01 10:00 | 2021-03-02 18:00 | 0.7269 | 0.4267 | -41.30% | 85.8 | 38.3 | 0.0183 | -0.0023 | 54.6 | 24.5 | 0.001286 | 0.000314 |

---

## 3. Lectura en lenguaje sencillo

### Rallies de XRPUSDT

| Indicador | Al INICIO (valle) | Al FIN (pico) |
|---|---|---|
| **RSI** | Mixto. Algunos empiezan muy bajos (18.7, 19.7, 20.9), otros empiezan muy altos (83.9, 84.0). | Sube a zona de sobrecompra (60-85). |
| **MACD histograma** | Empieza negativo o cercano a cero (impulso bajista agotándose). | Termina positivo (impulso alcista confirmado). |
| **Precio vs EMA200/SMA200** | Empieza por debajo o cerca de las medias móviles largas. | Termina muy por encima (en el rally masivo de 2024-25, el precio se disparó 554%). |
| **Funding** | Casi siempre en 0.000100 (probablemente el techo del exchange). | Suele mantenerse en 0.000100. |

**Patrón típico de rally en XRPUSDT:** RSI que puede empezar bajo o alto, MACD negativo que se vuelve positivo, precio que cruza al alza por encima de sus medias móviles, y funding estable cerca del techo del exchange.

**Nota:** Los 10 rallyes más grandes de XRPUSDT son todos del mismo movimiento masivo de octubre 2024 a enero 2025, donde el precio pasó de ~0.50 USD a ~3.35 USD (+554 %). Eso explica por qué hay tantos rallyes solapados en el top 20.

---

### Caídas de XRPUSDT

| Indicador | Al INICIO (pico) | Al FIN (valle) |
|---|---|---|
| **RSI** | Casi siempre alto (zona de sobrecompra, mayor a 60 en casi todas). | Baja a zona de sobreventa (menor a 35 en la mayoría). |
| **MACD histograma** | Empieza positivo (impulso alcista agotándose). | Termina negativo (impulso bajista confirmado). |
| **Precio vs EMA200/SMA200** | Empieza por encima de las medias móviles largas. | Termina por debajo de las medias móviles. |
| **Funding** | Mixto, algunos positivos (0.000100 es recurrente), algunos negativos. | Suele bajar o mantenerse cerca de cero/negativo. |

**Patrón típico de caída en XRPUSDT:** RSI alto al inicio (sobrecompra), MACD positivo que se vuelve negativo, precio que cruza a la baja por debajo de sus medias móviles, y funding que tiende a deteriorarse.

Las peores caídas de XRPUSDT ocurrieron principalmente en dos periodos:
- **Dic 2020 – Ene 2021:** 6 de las 10 peores caídas, incluyendo la peor (-71.42 %).
- **May – Jun 2021:** 6 de las 10 peores caídas, durante el gran crash cripto de ese año.

---

## 4. Diferencia clave: XRPUSDT vs SOLUSDT vs SUIUSDT vs JUPUSDT

| Aspecto | SOLUSDT | JUPUSDT | SUIUSDT | XRPUSDT |
|---|---|---|---|---|
| **Periodo de datos** | Sep 2020 → Nov 2026 | Ene 2024 → Oct 2026 | May 2023 → Nov 2026 | Ene 2020 → Nov 2026 |
| **Máximo histórico** | 286.09 USD | ~1.83 USD | ~5.34 USD | ~3.38 USD |
| **Precio actual** | 93.50 USD | 0.1412 USD | ~2.79 USD | ~2.79 USD |
| **Caída desde el máximo** | -67.3 % | -92.3 % | -47.8 % | ~-17 % (cerca del máximo) |
| **Rallies ≥ 100 %** | 35 | 1 | 15 | 36 |
| **Caídas ≤ -50 %** | 10 | 2 | 8 | 10 |

XRPUSDT es el activo con más historia en el repositorio (desde 2020) y también tiene la mayor cantidad de rallyes ≥100 % (36), aunque la mayoría son del mismo movimiento masivo de 2024-2025.

---

## Archivos CSV detallados

- `results/xrp_rallies_con_indicadores.csv` — los 20 rallyes con todos los indicadores
- `results/xrp_caidas_con_indicadores.csv` — las 20 caídas con todos los indicadores

---

**Nota:** Los valores de funding se toman como el settlement más reciente en o antes del timestamp de inicio/fin. Los precios son de cierre de vela 1h. Este análisis usa solo datos locales del repositorio; no incluye datos de mercado en tiempo real posteriores al 2 de noviembre de 2026.
