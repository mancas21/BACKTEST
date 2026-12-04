# JUP regime engine — backtest en el motor nuevo (`backtest.py`)

- Fuente: `Downloads/Estrategia JUP regime engine, deriv-MISTRAL.txt` (2 tarjetas: 901 = Donchian 30h, 902 = Donchian 96h).
- Port a `strategies.py`: funcion `jup_regime(b, hh_n=...)`. Senal en barra cerrada, fill en apertura siguiente, stop inicial 3 ATR y trail chandelier 3 ATR.
- Gates: close > VWAP(48), CVD-z(96) > 0 sobre CLV*volumen, funding real mediana-3 < 4e-5 (solo settlements conocidos, merge_asof backward). El funding se cobra ademas en cada asentamiento mientras hay posicion.
- Costes: 11 bps ida y vuelta (5 comision + 0.5 deslizamiento por lado).
- Datos: `data/binance_klines_1h/JUPUSDT_1h.csv` (24,053 barras, 2024-01-31 .. 2026-10-29, sin gaps) y `data/binance_funding/JUPUSDT_funding.json` (4,647 asentamientos).
- Verificacion del motor: `python test_backtest.py` -> todas las pruebas pasan antes de correr.
- Las cifras del texto fuente (por ejemplo las de la tarjeta 901/902) son autor-reportadas, no evidencia; ninguna se cita abajo. Cada numero sale de un archivo `runs/*.json`.

## Veredicto

Ninguna de las dos tarjetas pasa la bateria completa de ocho comprobaciones, en ninguno de los dos timeframes. En 1h la tarjeta 902 con sizing al 1 % de riesgo por trade llega muy cerca: pasa siete de ocho y solo falla por concentracion (los cinco mejores trades superan el 100 % del beneficio). La tarjeta 901 con sizing al 1 % de riesgo pasa cuatro de ocho. En 15m todas las variantes se degradan: solo pasan la comprobacion de muestra suficiente y fallan las otras siete.

## Celdas (sizing al 1 % de riesgo por trade)

| tarjeta | parametros | n | PF | retorno % | maxDD % | OOS PF | OOS n | checks pasados | veredicto | archivo |
|---|---|---:|---:|---:|---:|---:|---:|---|---|---|
| 901 | hh_n=30 | 165 | 1.13 | +9.50 | -14.69 | 1.77 | 47 | 4 de 8 | FAIL | `runs/1ad4aa17/jup_regime_JUPUSDT_1h_11c31676f021f606.json` |
| 902 | hh_n=96 | 96 | 1.64 | +24.43 | -10.11 | 2.91 | 31 | 7 de 8 | FAIL | `runs/1ad4aa17/jup_regime_JUPUSDT_1h_21b2eb613ac45b80.json` |

## Celdas (sizing al 100 % del equity por trade)

| tarjeta | parametros | n | PF | retorno % | maxDD % | OOS PF | checks pasados | veredicto | archivo |
|---|---|---:|---:|---:|---:|---:|---|---|---|
| 901 | hh_n=30 | 165 | 0.87 | -33.68 | -71.68 | 1.46 | 2 de 8 | FAIL | `runs/1ad4aa17/jup_regime_JUPUSDT_1h_066b2948be614bee.json` |
| 902 | hh_n=96 | 96 | 1.37 | +80.07 | -36.34 | 2.21 | 6 de 8 | FAIL | `runs/1ad4aa17/jup_regime_JUPUSDT_1h_6809c3876580ada8.json` |

## Celdas en 15m

Mismo motor y mismas dos tarjetas sobre `data/binance_klines_15m/JUPUSDT_15m.csv` (96,982 barras, 2024-01-31 .. 2026-11-06, sin gaps; los 4,647 settlements de funding se cobran igual). El timeframe mas corto multiplica el numero de senales y el coste de giro, y el resultado se degrada frente a 1h.

| tarjeta | TF | sizing | n | PF | retorno % | maxDD % | OOS PF | checks pasados | veredicto | archivo |
|---|---|---|---:|---:|---:|---:|---:|---|---|---|
| 901 | 15m | 1 % riesgo | 690 | 0.74 | -55.49 | -60.50 | 0.88 | 1 de 8 | FAIL | `runs/1ad4aa17/jup_regime_JUPUSDT_15m_a9f87558a38eec7e.json` |
| 902 | 15m | 1 % riesgo | 435 | 0.77 | -37.55 | -42.67 | 0.91 | 1 de 8 | FAIL | `runs/1ad4aa17/jup_regime_JUPUSDT_15m_9cb6501e69c67524.json` |
| 901 | 15m | 100 % equity | 690 | 0.72 | -90.57 | -93.30 | 0.75 | 1 de 8 | FAIL | `runs/1ad4aa17/jup_regime_JUPUSDT_15m_792aaa878aef9cb3.json` |
| 902 | 15m | 100 % equity | 435 | 0.74 | -75.78 | -81.26 | 0.81 | 1 de 8 | FAIL | `runs/1ad4aa17/jup_regime_JUPUSDT_15m_ab954971d547a2f6.json` |

En 15m solo pasa la comprobacion de muestra suficiente (mas de 30 trades). El unico check que pasa es ese; PF, retorno, fuera de muestra, tercios, concentracion, significancia y doble coste fallan en las cuatro variantes. Buy & hold de JUPUSDT en la misma ventana da -64.46%.

## Por que fallan

- **901 (1 % riesgo):** PF 1.13 por debajo del umbral 1.2; solo un tercio de la ventana en verde; los cinco mejores trades suman mas que todo el beneficio; el intervalo bootstrap del retorno medio incluye cero.
- **902 (1 % riesgo):** unico fallo es la concentracion: los cinco mejores trades son una parte desproporcionada del beneficio. El intervalo bootstrap queda justo por encima de cero y el PF aguanta el doble de costes. Es una hipotesis de concentracion, no un alpha validado.
- Con sizing al 100 % del equity el resultado es peor en terminos de robustez (mas drawdown y menor significancia), asi que el port no rescata la tarjeta cambiando el tamano.

## Contexto

Buy & hold de JUPUSDT sobre la misma ventana da una perdida grande; el port logra retornos positivos en las configuraciones con sizing al 1 % de riesgo, pero no suficiente para pasar la bateria. No se recomienda operar esta estrategia. No se han probado variantes de parametros: hacerlo seria pescar parametros para revivir un resultado muerto.
