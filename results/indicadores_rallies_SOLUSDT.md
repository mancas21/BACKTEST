# Indicadores técnicos en los rallyes de SOLUSDT

**Fuente:** `data/binance_klines_1h/SOLUSDT_1h.csv` + `data/binance_funding/SOLUSDT_funding.json`  
**Periodo:** 14 septiembre 2020 → 2 noviembre 2026  
**Método:** Rally = valle local → pico local siguiente (filtro de ruido 24h).  
Se muestran los **top 20 rallyes por ganancia**, con los valores de cada indicador en el momento de **inicio (valle)** y **fin (pico)**.

---

## Tabla: Top 20 rallyes con indicadores

| # | Inicio (UTC) | Fin (UTC) | Precio ini | Precio fin | Ganancia | RSI ini | RSI fin | MACD hist ini | MACD hist fin | EMA9 ini | EMA9 fin | EMA21 ini | EMA21 fin | EMA50 ini | EMA50 fin | EMA200 ini | EMA200 fin | ADX ini | ADX fin | +DI ini | +DI fin | -DI ini | -DI fin | VWAP ini | VWAP fin | Funding ini | Funding fin |
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | 2023-09-27 14:00 | 2023-11-16 06:00 | 18.85 | 67.82 | +259.9% | 39.0 | 72.2 | 0.0217 | 0.0024 | 19.11 | 65.83 | 19.12 | 64.04 | 19.21 | 61.03 | 19.38 | 54.33 | 30.6 | 40.5 | 19.7 | 35.7 | 33.1 | 11.8 | 19.13 | 66.11 | 0.000036 | 0.000319 |
| 2 | 2023-09-23 15:00 | 2023-11-11 14:00 | 19.31 | 62.11 | +221.7% | 40.1 | 78.5 | -0.0041 | 0.3181 | 19.40 | 57.37 | 19.44 | 55.41 | 19.53 | 52.06 | 19.47 | 45.13 | 20.1 | 35.4 | 12.4 | 43.6 | 21.9 | 8.7 | 19.43 | 57.43 | 0.000100 | 0.000100 |
| 3 | 2023-10-13 03:00 | 2023-12-03 00:00 | 21.12 | 65.29 | +209.2% | 37.3 | 80.9 | 0.0181 | 0.2158 | 21.27 | 63.31 | 21.36 | 62.50 | 21.62 | 61.51 | 22.22 | 59.31 | 37.4 | 33.5 | 13.9 | 40.4 | 28.5 | 8.6 | 21.31 | 64.78 | -0.000047 | 0.000100 |
| 4 | 2022-12-29 20:00 | 2023-01-28 00:00 | 8.24 | 24.72 | +199.8% | 16.4 | 62.1 | -0.0763 | 0.0775 | 9.05 | 24.35 | 9.36 | 24.20 | 9.83 | 24.15 | 10.98 | 23.67 | 48.8 | 20.6 | 4.7 | 26.5 | 55.0 | 14.4 | 9.03 | 24.61 | -0.000135 | 0.000100 |
| 5 | 2023-10-15 14:00 | 2023-12-04 04:00 | 21.69 | 64.94 | +199.4% | 35.9 | 64.9 | -0.0355 | 0.1461 | 21.83 | 63.94 | 21.89 | 63.57 | 21.86 | 62.92 | 22.05 | 60.36 | 17.9 | 22.8 | 14.1 | 28.5 | 23.4 | 11.7 | 21.89 | 64.20 | -0.000001 | 0.000100 |
| 6 | 2023-10-19 02:00 | 2023-12-06 08:00 | 23.27 | 66.06 | +183.9% | 35.4 | 71.1 | -0.0448 | 0.3297 | 23.49 | 63.77 | 23.64 | 62.73 | 23.64 | 62.14 | 22.90 | 60.93 | 19.8 | 29.3 | 9.3 | 33.2 | 25.1 | 13.8 | 23.35 | 63.79 | 0.000013 | 0.000459 |
| 7 | 2023-10-10 17:00 | 2023-11-29 08:00 | 21.74 | 61.24 | +181.7% | 30.6 | 78.9 | -0.0116 | 0.2022 | 22.01 | 59.16 | 22.13 | 58.14 | 22.43 | 57.20 | 22.63 | 57.02 | 34.2 | 38.0 | 16.2 | 37.1 | 28.3 | 6.6 | 22.10 | 59.29 | -0.000047 | 0.000100 |
| 8 | 2021-08-26 09:00 | 2021-09-07 07:00 | 67.00 | 187.90 | +180.5% | 34.5 | 85.3 | -0.4173 | 2.1082 | 68.83 | 177.67 | 69.83 | 167.30 | 71.07 | 155.76 | 70.06 | 131.82 | 26.5 | 48.8 | 12.8 | 43.6 | 27.0 | 7.1 | 69.89 | 181.73 | 0.000100 | 0.000100 |
| 9 | 2023-10-22 11:00 | 2023-12-09 11:00 | 28.33 | 77.21 | +172.6% | 42.2 | 69.0 | -0.2446 | 0.0647 | 28.80 | 75.93 | 28.90 | 74.55 | 28.13 | 71.65 | 25.36 | 65.45 | 42.5 | 47.7 | 18.2 | 28.5 | 23.6 | 10.9 | 29.03 | 75.68 | -0.000041 | 0.000394 |
| 10 | 2023-01-01 08:00 | 2023-01-29 21:00 | 9.72 | 26.41 | +171.7% | 39.8 | 74.7 | -0.0435 | 0.2114 | 9.84 | 25.70 | 9.88 | 25.09 | 9.83 | 24.63 | 10.42 | 23.99 | 26.9 | 35.5 | 17.7 | 36.3 | 23.5 | 5.2 | 9.87 | 25.40 | -0.000397 | 0.000100 |
| 11 | 2023-10-04 15:00 | 2023-11-19 21:00 | 22.68 | 61.35 | +170.4% | 35.3 | 64.6 | -0.0433 | 0.0800 | 23.15 | 60.58 | 23.32 | 59.92 | 23.37 | 59.24 | 21.92 | 57.06 | 22.1 | 13.6 | 12.9 | 21.1 | 27.3 | 15.2 | 23.20 | 59.82 | -0.000144 | 0.000100 |
| 12 | 2023-10-05 18:00 | 2023-11-23 09:00 | 22.64 | 58.96 | +160.4% | 37.1 | 66.3 | -0.0492 | 0.0620 | 22.92 | 58.13 | 23.05 | 57.34 | 23.17 | 56.69 | 22.19 | 56.82 | 15.8 | 27.2 | 17.4 | 23.7 | 27.1 | 10.7 | 23.10 | 58.03 | -0.000214 | 0.000100 |
| 13 | 2023-10-07 19:00 | 2023-11-25 02:00 | 23.12 | 59.62 | +157.9% | 39.4 | 69.0 | -0.0591 | 0.1365 | 23.32 | 57.90 | 23.39 | 57.63 | 23.34 | 57.33 | 22.63 | 57.02 | 21.1 | 20.0 | 17.5 | 32.7 | 21.3 | 17.9 | 23.54 | 58.24 | -0.000138 | 0.000100 |
| 14 | 2023-10-29 01:00 | 2023-12-15 11:00 | 31.49 | 79.18 | +151.4% | 40.5 | 77.0 | -0.0322 | 0.3018 | 31.70 | 77.13 | 31.84 | 75.46 | 31.96 | 73.19 | 30.41 | 70.03 | 12.4 | 25.7 | 15.8 | 31.3 | 25.1 | 11.8 | 31.56 | 76.52 | 0.000100 | 0.000169 |
| 15 | 2023-10-24 23:00 | 2023-12-10 23:00 | 30.16 | 74.91 | +148.4% | 41.8 | 59.5 | -0.1894 | 0.2711 | 30.54 | 73.86 | 30.77 | 73.50 | 30.41 | 73.00 | 27.62 | 67.89 | 27.1 | 20.9 | 13.1 | 19.0 | 21.9 | 19.1 | 31.24 | 72.98 | 0.000100 | 0.000202 |
| 16 | 2023-09-15 18:00 | 2023-11-01 17:00 | 18.60 | 44.46 | +139.1% | 38.0 | 91.7 | -0.0660 | 0.3881 | 18.82 | 40.77 | 18.89 | 39.35 | 18.78 | 37.55 | 18.79 | 33.69 | 27.0 | 59.0 | 14.5 | 46.6 | 25.0 | 3.4 | 18.96 | 40.08 | -0.000006 | -0.000411 |
| 17 | 2023-10-26 16:00 | 2023-12-12 09:00 | 30.82 | 71.80 | +133.0% | 35.8 | 58.0 | -0.1986 | 0.2629 | 31.72 | 71.15 | 32.02 | 70.75 | 31.81 | 71.03 | 29.13 | 68.56 | 20.8 | 23.2 | 11.8 | 21.9 | 25.5 | 20.4 | 32.05 | 71.20 | 0.000050 | 0.000116 |
| 18 | 2021-08-29 14:00 | 2021-09-09 09:00 | 91.71 | 212.75 | +132.0% | 45.4 | 68.5 | -0.6270 | 0.7569 | 92.76 | 206.77 | 92.99 | 196.90 | 90.13 | 183.29 | 79.48 | 151.57 | 26.4 | 33.2 | 18.7 | 25.0 | 15.0 | 10.8 | 93.93 | 208.15 | 0.000100 | 0.000308 |
| 19 | 2023-09-18 00:00 | 2023-11-05 02:00 | 18.65 | 42.68 | +128.8% | 36.5 | 65.0 | -0.0234 | 0.0332 | 18.79 | 42.10 | 18.87 | 41.66 | 18.92 | 41.00 | 18.87 | 37.73 | 31.4 | 27.9 | 6.6 | 27.2 | 32.9 | 12.6 | 18.68 | 42.28 | -0.000309 | 0.000100 |
| 20 | 2023-09-21 13:00 | 2023-11-07 20:00 | 19.39 | 44.34 | +128.7% | 29.9 | 71.6 | -0.0734 | 0.3094 | 19.68 | 42.93 | 19.86 | 42.10 | 19.90 | 41.49 | 19.46 | 39.44 | 24.6 | 20.4 | 10.9 | 33.8 | 35.1 | 11.6 | 19.75 | 42.13 | -0.000065 | 0.000206 |

---

## Lectura en lenguaje sencillo

### RSI (14) — qué tan sobrecomprado o sobrevendido está
- **Al inicio de los rallyes:** El RSI está casi siempre **bajo**. De los 20 rallyes, 18 empiezan con RSI menor a 45, y varios están por debajo de 30 (zona clásica de sobreventa): rally 4 con **16.4**, rally 7 con **30.6**, rally 20 con **29.9**. Esto sugiere que los rallyes grandes tienden a nacer después de una caída o consolidación donde el activo estaba "barato" según el RSI.
- **Al final de los rallyes:** El RSI sube a zona de sobrecompra. 15 de 20 terminan con RSI mayor a 60, y varios superan 75: rally 16 con **91.7**, rally 8 con **85.3**, rally 3 con **80.9**, rally 2 con **78.5**.

### MACD histograma — impulso del precio
- **Al inicio:** Casi todos empiezan con histograma negativo o cercano a cero (impulso bajista agotándose). Ejemplos: rally 8 (-0.4173), rally 16 (-0.0660), rally 20 (-0.0734).
- **Al final:** La gran mayoría termina con histograma positivo (impulso alcista confirmado), excepto rally 1 (0.0024, casi plano) y rally 9 (0.0647, bajo).

### Medias móviles (EMA 9, 21, 50, 200 y SMA 200)
- **Al inicio:** El precio está **por debajo** de la mayoría de las medias móviles largas. En el rally 1, precio 18.85 vs EMA200 19.38. En el rally 4, precio 8.24 vs EMA200 10.98.
- **Al final:** El precio termina **por encima** de todas las medias móviles. En el rally 1, precio 67.82 vs EMA200 54.33.

### ADX + DI / - DI — fuerza de tendencia
- **ADX al inicio:** Muy variable. Algunos rallyes nacen con ADX bajo (rally 14 con 12.4, rally 19 con 6.6, rally 20 con 24.6), lo que significa que no hay una tendencia clara antes del rally. Otros nacen con ADX alto (rally 4 con 48.8, rally 9 con 42.5), lo que indica que ya había tendencia antes del rally.
- **+DI vs -DI:** Al inicio, en varios rallyes el -DI es mayor que el +DI (tendencia bajista previa), como rally 4 (-DI 55.0 vs +DI 4.7). Al final, el +DI suele superar al -DI.

### VWAP (precio ponderado por volumen del día)
- En la gran mayoría de los rallyes, el precio de inicio está **cerca o por debajo del VWAP** del día, y el precio de fin termina **por encima del VWAP**.

### Funding rate (costo de mantener la posición cada 8h)
- **Al inicio:** Mixto. Algunos rallyes empiezan con funding negativo (los cortos le pagan a los largos, o viceversa según el signo), como rally 4 (-0.000135), rally 10 (-0.000397), rally 11 (-0.000144). Otros empiezan con funding positivo pequeño (0.000100 es un valor común, probablemente el piso o techo del exchange).
- **Al final:** Tiende a subir o mantenerse positivo. En el rally 6 sube de 0.000013 a **0.000459**, el más alto del grupo. En el rally 16 baja a -0.000411 (excepción).

---

## Resumen de patrones en el inicio de rallyes grandes

| Indicador | Valor típico al INICIO | Valor típico al FIN |
|---|---|---|
| RSI | 30-45 (zona baja) | 60-85 (zona alta) |
| MACD histograma | Negativo o cercano a 0 | Positivo |
| Precio vs EMA200 | Por debajo | Por encima |
| Precio vs VWAP | Cerca o por debajo | Por encima |
| ADX | Muy variable (6 a 48) | Suele subir |
| Funding | Mixto, a veces negativo | Suele subir o ser positivo |

---

## Archivo CSV detallado

Los datos completos de los 20 rallyes con todos los indicadores están guardados en:

```
results/rallies_sol_con_indicadores.csv
```

---

**Nota:** Los valores de funding se toman como el settlement más reciente en o antes del timestamp de inicio/fin del rally. Los precios son de cierre de vela 1h. Este análisis usa solo datos locales del repositorio; no incluye datos de mercado en tiempo real posteriores al 2 de noviembre de 2026.
