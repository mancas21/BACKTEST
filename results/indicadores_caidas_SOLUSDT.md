# Indicadores técnicos en las caídas (escenarios de short) de SOLUSDT

**Fuente:** `data/binance_klines_1h/SOLUSDT_1h.csv` + `data/binance_funding/SOLUSDT_funding.json`  
**Periodo cubierto:** 14 septiembre 2020 → 2 noviembre 2026  
**Método:** Caída = pico local → valle local siguiente (filtro de ruido 24h).  
Se muestran los **top 20 caídas más grandes**, con los valores de cada indicador en el momento de **inicio (pico)** y **fin (valle)**.

---

## Tabla: Top 20 caídas con indicadores

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Caída | RSI ini | RSI fin | MACD hist ini | MACD hist fin | EMA9 ini | EMA9 fin | EMA21 ini | EMA21 fin | EMA50 ini | EMA50 fin | EMA200 ini | EMA200 fin | ADX ini | ADX fin | +DI ini | +DI fin | -DI ini | -DI fin | VWAP ini | VWAP fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2022-10-31 10:00 | 2022-11-09 21:00 | 34.31 | 9.99 | -70.88% | 71.9 | 21.2 | 0.1585 | -0.2910 | 33.46 | 12.37 | 33.10 | 15.63 | 32.77 | 20.88 | 31.40 | 28.47 | 17.2 | 51.5 | 28.0 | 7.7 | 11.1 | 35.0 | 33.30 | 14.81 | 0.000100 | -0.020000 |
| 2 | 2022-11-05 16:00 | 2022-11-14 01:00 | 37.70 | 12.48 | -66.91% | 77.7 | 27.9 | 0.1529 | -0.0825 | 35.77 | 13.28 | 34.94 | 13.70 | 33.79 | 14.46 | 32.39 | 19.95 | 48.1 | 32.4 | 47.4 | 9.0 | 9.1 | 36.18 | 12.69 | 0.000100 | -0.001729 |
| 3 | 2025-01-28 05:00 | 2025-04-07 07:00 | 242.30 | 97.08 | -59.93% | 61.8 | 16.2 | 1.8644 | -0.8381 | 236.68 | 102.18 | 235.18 | 106.83 | 239.23 | 112.20 | 243.47 | 120.20 | 25.0 | 59.1 | 28.6 | 4.4 | 17.0 | 44.4 | 237.66 | 101.50 | 0.000079 | -0.000006 |
| 4 | 2025-01-30 16:00 | 2025-04-09 03:00 | 243.07 | 103.09 | -57.59% | 64.8 | 37.3 | 0.2212 | -0.3655 | 240.92 | 104.62 | 238.50 | 105.84 | 236.29 | 107.44 | 239.52 | 115.34 | 13.9 | 21.5 | 20.6 | 15.7 | 14.0 | 27.8 | 239.02 | 103.91 | 0.000027 | -0.000081 |
| 5 | 2025-01-25 22:00 | 2025-04-03 14:00 | 258.90 | 112.55 | -56.53% | 61.7 | 29.4 | 1.1343 | -0.5683 | 256.59 | 115.80 | 254.87 | 118.84 | 254.46 | 122.11 | 245.37 | 127.19 | 25.6 | 26.9 | 24.8 | 10.6 | 13.4 | 30.9 | 252.33 | 116.75 | -0.000120 | -0.000073 |
| 6 | 2025-01-19 11:00 | 2025-03-21 12:00 | 286.09 | 125.81 | -56.02% | 71.2 | 33.3 | 1.5074 | -0.1317 | 274.13 | 127.14 | 263.17 | 128.04 | 246.06 | 128.78 | 215.30 | 129.40 | 66.8 | 28.0 | 35.6 | 12.3 | 5.3 | 26.1 | 272.08 | 127.55 | 0.000093 | -0.000014 |
| 7 | 2025-11-11 02:00 | 2026-02-06 00:00 | 170.17 | 75.42 | -55.68% | 61.7 | 18.4 | -0.0244 | -0.8278 | 167.73 | 80.31 | 167.06 | 84.39 | 165.04 | 89.83 | 166.09 | 103.34 | 22.3 | 56.4 | 22.1 | 5.8 | 15.7 | 46.4 | 168.42 | 73.82 | -0.000045 | -0.000160 |
| 8 | 2025-01-24 14:00 | 2025-03-29 22:00 | 268.09 | 123.28 | -54.02% | 65.8 | 31.5 | 1.1634 | 0.0042 | 264.06 | 124.68 | 259.40 | 126.04 | 255.41 | 129.20 | 242.05 | 133.39 | 29.0 | 60.6 | 29.5 | 4.5 | 10.5 | 31.2 | 260.36 | 126.11 | 0.000091 | -0.000089 |
| 9 | 2021-05-07 16:00 | 2021-05-23 16:00 | 45.32 | 21.56 | -52.43% | 65.8 | 27.2 | 0.3166 | -0.2344 | 43.66 | 23.92 | 43.36 | 26.92 | 43.70 | 31.80 | 44.14 | 39.99 | 22.7 | 60.3 | 35.1 | 6.6 | 15.5 | 36.5 | 43.37 | 24.79 | 0.001191 | 0.000100 |
| 10 | 2025-10-05 07:00 | 2025-12-18 20:00 | 236.48 | 117.12 | -50.47% | 73.8 | 28.7 | 1.1211 | -0.6361 | 232.46 | 121.71 | 230.47 | 123.13 | 229.16 | 124.76 | 221.38 | 129.29 | 28.4 | 20.4 | 34.6 | 16.4 | 12.6 | 32.6 | 232.47 | 123.56 | 0.000010 | 0.000049 |
| 11 | 2025-09-18 17:00 | 2025-12-07 14:00 | 251.29 | 128.07 | -49.03% | 77.1 | 24.6 | 0.2119 | -0.2348 | 247.95 | 131.43 | 245.43 | 132.10 | 241.92 | 133.36 | 234.69 | 135.60 | 32.2 | 26.7 | 34.0 | 11.6 | 9.4 | 43.5 | 247.13 | 130.90 | 0.000015 | 0.000025 |
| 12 | 2025-01-22 20:00 | 2025-03-26 22:00 | 268.09 | 136.74 | -48.99% | 66.2 | 28.5 | 0.6072 | -0.6131 | 260.27 | 138.43 | 256.91 | 140.26 | 253.05 | 140.69 | 235.76 | 135.65 | 27.9 | 33.3 | 32.3 | 9.4 | 12.2 | 30.3 | 258.81 | 141.02 | 0.000086 | -0.000128 |
| 13 | 2025-01-06 15:00 | 2025-03-11 00:00 | 221.51 | 115.62 | -47.80% | 75.0 | 29.7 | 0.7745 | -0.3133 | 217.86 | 118.88 | 216.21 | 122.03 | 214.99 | 127.29 | 206.83 | 138.32 | 23.0 | 39.7 | 30.7 | 8.7 | 8.5 | 36.1 | 216.93 | 115.69 | -0.000015 | -0.000117 |
| 14 | 2025-10-06 18:00 | 2025-12-21 13:00 | 236.68 | 123.56 | -47.79% | 64.2 | 32.1 | 0.3922 | -0.1303 | 234.90 | 125.15 | 233.36 | 125.43 | 231.68 | 125.39 | 224.52 | 127.29 | 15.7 | 16.7 | 20.3 | 11.4 | 12.4 | 31.0 | 233.13 | 125.12 | 0.000054 | 0.000099 |
| 15 | 2025-09-14 02:00 | 2025-12-05 18:00 | 248.60 | 131.27 | -47.20% | 75.1 | 24.0 | 0.6816 | -0.5715 | 243.32 | 134.16 | 241.79 | 136.45 | 238.73 | 138.25 | 224.40 | 137.30 | 31.7 | 36.0 | 35.2 | 10.6 | 13.1 | 32.2 | 245.80 | 135.92 | -0.000004 | 0.000064 |
| 16 | 2025-10-08 19:00 | 2025-12-24 07:00 | 229.23 | 121.24 | -47.11% | 65.6 | 34.0 | 1.2791 | -0.2004 | 224.88 | 122.18 | 223.69 | 123.07 | 225.33 | 124.11 | 224.92 | 126.04 | 37.4 | 19.3 | 24.1 | 13.2 | 15.6 | 25.2 | 222.53 | 122.14 | -0.000036 | 0.000071 |
| 17 | 2025-11-20 04:00 | 2026-02-12 20:00 | 144.59 | 76.86 | -46.84% | 69.4 | 28.4 | 1.2151 | -0.4125 | 140.01 | 78.64 | 138.35 | 79.63 | 138.03 | 80.89 | 143.56 | 87.14 | 25.8 | 20.8 | 33.8 | 11.0 | 16.2 | 30.2 | 141.64 | 79.65 | -0.000102 | -0.000167 |
| 18 | 2025-10-03 15:00 | 2025-12-15 18:00 | 234.67 | 124.79 | -46.82% | 66.2 | 20.6 | -0.2642 | -0.8204 | 231.29 | 128.13 | 230.42 | 129.79 | 226.42 | 131.08 | 217.23 | 133.45 | 25.3 | 22.6 | 25.4 | 15.2 | 19.4 | 28.0 | 230.98 | 129.31 | 0.000062 | 0.000025 |
| 19 | 2025-12-04 02:00 | 2026-02-28 06:00 | 145.53 | 77.48 | -46.76% | 68.8 | 19.5 | 0.0351 | -0.1381 | 143.94 | 80.90 | 142.35 | 82.10 | 139.01 | 83.46 | 136.37 | 83.49 | 36.8 | 40.2 | 27.7 | 7.8 | 11.6 | 46.7 | 144.93 | 79.68 | 0.000100 | 0.000005 |
| 20 | 2026-01-14 20:00 | 2026-04-07 14:00 | 147.48 | 78.54 | -46.75% | 63.5 | 30.1 | 0.0838 | -0.1148 | 146.32 | 79.28 | 145.46 | 79.88 | 143.76 | 80.37 | 139.31 | 81.40 | 34.8 | 26.0 | 23.3 | 14.5 | 13.4 | 34.5 | 145.78 | 79.46 | 0.000098 | -0.000212 |

---

## Lectura en lenguaje sencillo

### RSI (14) — qué tan sobrecomprado está al inicio
- **Al inicio de las caídas grandes:** El RSI está casi siempre **alto**. De las 20 caídas, 19 empiezan con RSI mayor a 60, y varias superan 70 (zona de sobrecompra): caída 2 con **77.7**, caída 1 con **71.9**, caída 13 con **75.0**, caída 10 con **73.8**, caída 15 con **75.1**. Esto sugiere que las caídas grandes tienden a nacer después de un rally donde el activo estaba "caro" según el RSI.
- **Al final de las caídas:** El RSI baja a zona de sobreventa o neutral. 18 de 20 terminan con RSI menor a 35, y varias están por debajo de 25: caída 3 con **16.2**, caída 7 con **18.4**, caída 19 con **19.5**, caída 18 con **20.6**.

### MACD histograma — impulso del precio
- **Al inicio:** Casi todos empiezan con histograma **positivo** (impulso alcista agotándose). Ejemplos: caída 3 (1.8644), caída 6 (1.5074), caída 16 (1.2791), caída 17 (1.2151).
- **Al final:** La gran mayoría termina con histograma **negativo** (impulso bajista confirmado), excepto caída 8 (0.0042, casi plano).

### Medias móviles (EMA 9, 21, 50, 200 y SMA 200)
- **Al inicio:** El precio está **por encima** de todas las medias móviles largas. En la caída 1, precio 34.31 vs EMA200 31.40. En la caída 6, precio 286.09 vs EMA200 215.30.
- **Al final:** El precio termina **por debajo** de todas las medias móviles. En la caída 1, precio 9.99 vs EMA200 28.47. En la caída 6, precio 125.81 vs EMA200 129.40.

### ADX + DI / - DI — fuerza de tendencia
- **ADX al inicio:** Muy variable. Algunas caídas nacen con ADX bajo (caída 14 con 15.7, caída 4 con 13.9, caída 1 con 17.2), lo que significa que no hay una tendencia clara antes. Otras nacen con ADX alto (caída 6 con 66.8, caída 9 con 60.3, caída 1 con 71.2 RSI pero ADX bajo... en realidad la caída 6 tiene ADX 66.8).
- **+DI vs -DI:** Al inicio, en la mayoría el +DI es mayor que el -DI (tendencia alcista previa). Al final, el -DI suele superar al +DI.

### VWAP (precio ponderado por volumen del día)
- En la gran mayoría de las caídas, el precio de inicio está **por encima del VWAP** del día, y el precio de fin termina **por debajo del VWAP**.

### Funding rate (costo de mantener la posición cada 8h)
- **Al inicio:** Mixto, pero varios empiezan con funding positivo pequeño (0.000100 es un valor recurrente, probablemente el piso del exchange).
- **Al final:** Tiende a bajar o volverse negativo. En la caída 1 baja de 0.000100 a **-0.020000** (el más negativo del grupo). En la caída 7 baja de -0.000045 a -0.000160.

---

## Resumen de patrones en el inicio de caídas grandes

| Indicador | Valor típico al INICIO (pico) | Valor típico al FIN (valle) |
|---|---|---|
| RSI | 60-80 (zona alta, sobrecompra) | 20-35 (zona baja, sobreventa) |
| MACD histograma | Positivo (impulso alcista) | Negativo (impulso bajista) |
| Precio vs EMA200 | Por encima | Por debajo |
| Precio vs VWAP | Por encima | Por debajo |
| ADX | Muy variable (13 a 67) | Suele subir |
| Funding | Mixto, a veces positivo | Suele bajar o volverse negativo |

---

## Archivo CSV detallado

Los datos completos de las 20 caídas con todos los indicadores están guardados en:

```
results/caidas_sol_con_indicadores.csv
```

---

**Nota:** Los valores de funding se toman como el settlement más reciente en o antes del timestamp de inicio/fin de la caída. Los precios son de cierre de vela 1h. Este análisis usa solo datos locales del repositorio; no incluye datos de mercado en tiempo real posteriores al 2 de noviembre de 2026.
