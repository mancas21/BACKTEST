# Análisis de Rallies y Caídas — JUPUSDT

**Fuente de datos:** `data/binance_klines_1h/JUPUSDT_1h.csv` + `data/binance_funding/JUPUSDT_funding.json`  
**Periodo cubierto:** 31 enero 2024 → 29 octubre 2026  
**Total de barras (1h):** 24.053  
**Precio de la última barra:** 0.1412 USD (29 octubre 2026, 22:00 UTC)

---

## 1. RALLIES (valle → pico)

Un **rally** se define como el movimiento desde un mínimo local hasta el máximo local siguiente (filtro de ruido 24 horas).

### Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de rallies detectados | 315 |
| Rallies con ganancia ≥ 5 % | 199 |
| Rallies con ganancia ≥ 25 % | 63 |
| Rallies con ganancia ≥ 50 % | 17 |
| Rallies con ganancia ≥ 100 % | 1 |

### Top 20 rallyes con indicadores

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Ganancia | RSI ini | RSI fin | MACD hist ini | MACD hist fin | ADX ini | ADX fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2024-03-11 16:00 | 2024-03-16 06:00 | 0.7457 | 1.5023 | +101.46% | 41.3 | 84.4 | -0.0028 | 0.0313 | 19.2 | 42.5 | NaN | NaN |
| 2 | 2024-03-14 19:00 | 2024-03-18 12:00 | 0.8825 | 1.5607 | +76.85% | 41.0 | 69.0 | -0.0103 | 0.0148 | 29.5 | 26.6 | NaN | NaN |
| 3 | 2025-01-13 11:00 | 2025-01-28 04:00 | 0.7217 | 1.2346 | +71.07% | 18.6 | 75.8 | -0.0071 | 0.0185 | 25.3 | 33.3 | -0.000128 | -0.000117 |
| 4 | 2024-07-05 02:00 | 2024-07-21 23:00 | 0.6454 | 1.0867 | +68.38% | 20.7 | 68.4 | -0.0100 | 0.0065 | 29.2 | 21.3 | NaN | NaN |
| 5 | 2025-04-07 06:00 | 2025-04-26 03:00 | 0.3067 | 0.5093 | +66.06% | 22.1 | 68.7 | -0.0019 | 0.0007 | 56.4 | 42.5 | 0.000050 | 0.000050 |
| 6 | 2026-09-13 22:00 | 2026-09-27 23:00 | 0.2291 | 0.3719 | +62.33% | 33.1 | 73.3 | -0.0001 | 0.0034 | 34.8 | 23.2 | -0.000001 | 0.000050 |
| 7 | 2026-09-16 08:00 | 2026-09-30 12:00 | 0.2093 | 0.3383 | +61.63% | 24.1 | 60.4 | -0.0001 | 0.0010 | 47.3 | 10.2 | -0.000035 | 0.000050 |
| 8 | 2024-07-12 05:00 | 2024-07-27 09:00 | 0.7279 | 1.1722 | +61.04% | 30.9 | 81.6 | -0.0011 | 0.0078 | 26.2 | 45.1 | NaN | NaN |
| 9 | 2025-01-11 08:00 | 2025-01-26 15:00 | 0.7866 | 1.2545 | +59.48% | 39.1 | 79.0 | -0.0010 | 0.0330 | 24.2 | 36.9 | -0.000017 | 0.000050 |
| 10 | 2025-06-22 19:00 | 2025-07-14 04:00 | 0.3340 | 0.5291 | +58.41% | 30.8 | 71.0 | -0.0007 | 0.0018 | 52.5 | 33.2 | -0.000004 | 0.000050 |
| 11 | 2026-09-10 16:00 | 2026-09-26 12:00 | 0.2222 | 0.3509 | +57.92% | 31.8 | 69.2 | -0.0002 | -0.0003 | 44.9 | 41.4 | -0.000033 | 0.000050 |
| 12 | 2025-07-05 18:00 | 2025-07-22 06:00 | 0.4278 | 0.6583 | +53.88% | 36.1 | 67.4 | -0.0003 | 0.0025 | 16.7 | 42.0 | -0.000139 | 0.000050 |
| 13 | 2025-05-06 16:00 | 2025-05-23 10:00 | 0.4085 | 0.6253 | +53.07% | 35.0 | 71.7 | -0.0012 | 0.0004 | 30.3 | 49.9 | 0.000014 | 0.000005 |
| 14 | 2024-07-08 00:00 | 2024-07-24 17:00 | 0.6708 | 1.0224 | +52.42% | 19.8 | 64.2 | -0.0067 | 0.0052 | 37.8 | 27.0 | NaN | NaN |
| 15 | 2024-11-04 21:00 | 2024-11-12 08:00 | 0.8318 | 1.2670 | +52.32% | 29.5 | 61.3 | -0.0034 | 0.0030 | 27.0 | 20.5 | 0.000032 | 0.000050 |
| 16 | 2025-01-10 16:00 | 2025-01-19 04:00 | 0.7866 | 1.1839 | +50.51% | 36.4 | 67.3 | -0.0014 | 0.0029 | 26.4 | 67.9 | 0.000030 | -0.000287 |
| 17 | 2024-11-03 14:00 | 2024-11-10 18:00 | 0.8512 | 1.2770 | +50.02% | 20.5 | 65.4 | -0.0046 | -0.0002 | 42.7 | 44.6 | 0.000006 | 0.000050 |
| 18 | 2025-04-09 03:00 | 2025-04-28 10:00 | 0.3289 | 0.4829 | +46.82% | 40.6 | 60.9 | -0.0010 | 0.0026 | 14.6 | 19.9 | -0.000013 | 0.000050 |
| 19 | 2025-01-15 12:00 | 2025-01-30 03:00 | 0.7813 | 1.1448 | +46.53% | 42.4 | 59.2 | -0.0032 | 0.0066 | 24.9 | 12.3 | -0.000091 | -0.000040 |
| 20 | 2025-07-08 14:00 | 2025-07-28 03:00 | 0.4252 | 0.6208 | +46.00% | 37.3 | 73.2 | 0.0002 | 0.0026 | 18.6 | 48.1 | -0.000189 | 0.000050 |

---

## 2. CAÍDAS (pico → valle)

Una **caída** se define como el movimiento desde un máximo local hasta el mínimo local siguiente (filtro de ruido 24 horas).

### Estadísticas globales

| Métrica | Valor |
|---|---|
| Total de caídas detectadas | 322 |
| Caídas con pérdida ≤ -5 % | 152 |
| Caídas con pérdida ≤ -25 % | 76 |
| Caídas con pérdida ≤ -50 % | 2 |

### Top 20 caídas con indicadores

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Caída | RSI ini | RSI fin | MACD hist ini | MACD hist fin | ADX ini | ADX fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2024-04-01 07:00 | 2024-04-13 20:00 | 1.8269 | 0.8278 | -54.69% | 79.0 | 22.5 | 0.0111 | -0.0170 | 42.0 | 56.7 | NaN | NaN |
| 2 | 2025-11-11 03:00 | 2025-12-18 19:00 | 0.3715 | 0.1696 | -54.35% | 62.1 | 25.5 | 0.0009 | -0.0008 | 22.9 | 19.3 | -0.000119 | 0.000022 |
| 3 | 2025-11-07 22:00 | 2025-12-15 17:00 | 0.3642 | 0.1843 | -49.40% | 65.5 | 23.0 | 0.0027 | -0.0010 | 24.2 | 45.2 | 0.000002 | -0.000020 |
| 4 | 2025-11-02 04:00 | 2025-12-07 14:00 | 0.4165 | 0.2149 | -48.40% | 65.0 | 24.5 | 0.0009 | -0.0008 | 14.0 | 22.0 | -0.000130 | -0.000017 |
| 5 | 2025-10-30 07:00 | 2025-12-01 16:00 | 0.4278 | 0.2209 | -48.36% | 56.9 | 27.1 | 0.0007 | 0.0001 | 22.5 | 41.9 | -0.000331 | -0.000157 |
| 6 | 2025-03-24 13:00 | 2025-04-07 06:00 | 0.5803 | 0.3067 | -47.15% | 71.7 | 22.1 | 0.0026 | -0.0019 | 38.3 | 56.4 | -0.000103 | 0.000050 |
| 7 | 2024-04-03 15:00 | 2024-04-16 15:00 | 1.7221 | 0.9105 | -47.13% | 62.6 | 32.0 | 0.0078 | -0.0050 | 14.3 | 31.8 | NaN | NaN |
| 8 | 2025-10-27 17:00 | 2025-11-29 08:00 | 0.4504 | 0.2446 | -45.69% | 64.7 | 34.5 | 0.0005 | -0.0003 | 39.9 | 18.9 | -0.000503 | 0.000044 |
| 9 | 2025-11-07 18:00 | 2025-12-12 16:00 | 0.3642 | 0.1990 | -45.36% | 67.1 | 23.1 | 0.0029 | -0.0011 | 23.8 | 23.4 | -0.000192 | -0.000102 |
| 10 | 2025-03-26 10:00 | 2025-04-09 03:00 | 0.5751 | 0.3289 | -42.81% | 60.2 | 40.6 | 0.0014 | -0.0010 | 18.3 | 14.6 | 0.000050 | -0.000013 |
| 11 | 2024-12-05 12:00 | 2025-01-01 09:00 | 1.4118 | 0.8122 | -42.47% | 71.7 | 41.8 | 0.0091 | -0.0025 | 17.6 | 11.3 | 0.000361 | 0.000050 |
| 12 | 2025-03-02 20:00 | 2025-03-16 22:00 | 0.8373 | 0.4872 | -41.81% | 74.4 | 28.5 | 0.0082 | -0.0023 | 32.1 | 30.5 | -0.000001 | -0.000044 |
| 13 | 2026-01-14 15:00 | 2026-02-24 11:00 | 0.2405 | 0.1412 | -41.29% | 78.0 | 33.9 | 0.0006 | -0.0001 | 50.1 | 31.4 | 0.000048 | -0.000029 |
| 14 | 2025-09-16 15:00 | 2025-10-10 21:00 | 0.5214 | 0.3080 | -40.93% | 64.7 | 8.4 | 0.0020 | -0.0104 | 18.8 | 32.1 | -0.000008 | -0.000104 |
| 15 | 2025-09-21 05:00 | 2025-10-17 08:00 | 0.5356 | 0.3200 | -40.25% | 62.3 | 24.3 | 0.0014 | -0.0021 | 16.6 | 46.3 | 0.000023 | -0.000144 |
| 16 | 2025-10-10 13:00 | 2025-11-16 16:00 | 0.4385 | 0.2681 | -38.86% | 58.5 | 26.3 | 0.0012 | -0.0012 | 14.5 | 36.7 | 0.000050 | -0.000120 |
| 17 | 2025-02-27 10:00 | 2025-03-11 00:00 | 0.7514 | 0.4609 | -38.66% | 65.8 | 32.1 | 0.0023 | -0.0017 | 25.8 | 36.0 | 0.000031 | 0.000011 |
| 18 | 2025-11-05 19:00 | 2025-12-09 09:00 | 0.3573 | 0.2194 | -38.60% | 59.8 | 35.8 | 0.0018 | -0.0007 | 22.3 | 19.8 | -0.000171 | -0.000050 |
| 19 | 2025-10-15 08:00 | 2025-11-21 11:00 | 0.3780 | 0.2328 | -38.41% | 55.1 | 29.2 | 0.0006 | -0.0019 | 23.6 | 38.5 | -0.000253 | -0.000144 |
| 20 | 2025-10-08 17:00 | 2025-11-14 23:00 | 0.4527 | 0.2792 | -38.33% | 58.9 | 30.0 | 0.0019 | 0.0001 | 32.8 | 58.6 | -0.000005 | 0.000050 |

---

## 3. Lectura en lenguaje sencillo

### Rallies de JUPUSDT

| Indicador | Al INICIO (valle) | Al FIN (pico) |
|---|---|---|
| **RSI** | Casi siempre bajo (zona de sobreventa). La mayoría empieza por debajo de 45, y varios por debajo de 30. | Sube a zona de sobrecompra (60-85). |
| **MACD histograma** | Empieza negativo o cercano a cero (impulso bajista agotándose). | Termina positivo (impulso alcista confirmado). |
| **Precio vs EMA200/SMA200** | Empieza por debajo de las medias móviles largas. | Termina por encima de las medias móviles. |
| **Funding** | Datos disponibles solo desde octubre 2024; en los rallyes de 2024 aparece como NaN. | Mixto, suele subir o mantenerse cerca de cero. |

**Patrón típico de rally en JUPUSDT:** RSI bajo al inicio (sobreventa), MACD negativo que se vuelve positivo, precio que cruza al alza por encima de sus medias móviles, y funding que no está excesivamente positivo al inicio.

---

### Caídas de JUPUSDT

| Indicador | Al INICIO (pico) | Al FIN (valle) |
|---|---|---|
| **RSI** | Casi siempre alto (zona de sobrecompra, mayor a 60 en la mayoría). | Baja a zona de sobreventa (menor a 35). |
| **MACD histograma** | Empieza positivo (impulso alcista agotándose). | Termina negativo (impulso bajista confirmado). |
| **Precio vs EMA200/SMA200** | Empieza por encima de las medias móviles largas. | Termina por debajo de las medias móviles. |
| **Funding** | Mixto, algunos positivos pequeños, algunos negativos. | Suele bajar o volverse negativo. |

**Patrón típico de caída en JUPUSDT:** RSI alto al inicio (sobrecompra), MACD positivo que se vuelve negativo, precio que cruza a la baja por debajo de sus medias móviles, y funding que tiende a deteriorarse.

---

## 4. Diferencia clave: JUPUSDT vs SOLUSDT

| Aspecto | SOLUSDT | JUPUSDT |
|---|---|---|
| **Periodo de datos** | Sep 2020 → Nov 2026 | Ene 2024 → Oct 2026 |
| **Máximo histórico** | 286.09 USD | ~1.83 USD (abr 2024) |
| **Precio actual** | 93.50 USD | 0.1412 USD |
| **Caída desde el máximo** | -67.3 % | -92.3 % |
| **Rallies ≥ 100 %** | 35 | 1 |
| **Caídas ≤ -50 %** | 10 | 2 |

JUPUSDT es un activo mucho más nuevo (listado a principios de 2024) y ha sufrido una corrección mucho más profunda desde su máximo: cayó de ~1.83 USD a 0.1412 USD (-92.3 %).

---

## Archivos CSV detallados

- `results/jup_rallies_con_indicadores.csv` — los 20 rallyes con todos los indicadores
- `results/jup_caidas_con_indicadores.csv` — las 20 caídas con todos los indicadores

---

**Nota:** Los valores de funding se toman como el settlement más reciente en o antes del timestamp de inicio/fin. Para 2024, el archivo de funding de JUPUSDT no tiene datos (empieza en octubre 2024), por eso aparecen como NaN en las operaciones de ese año. Los precios son de cierre de vela 1h. Este análisis usa solo datos locales del repositorio; no incluye datos de mercado en tiempo real posteriores al 29 de octubre de 2026.
