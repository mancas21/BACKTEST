# backtest-system

Backtests de estrategias sobre los datos de `data/`.
**Un comando, un veredicto, un archivo.**

## Uso

```
python backtest.py list
python backtest.py run ema_cross BTCUSDT 1h
python backtest.py run donchian ETHUSDT 1h --params entry=55,exit=20 --risk 0.01
python backtest.py screen --strategies all --symbols BTCUSDT,ETHUSDT,SOLUSDT --tfs 1h,15m
python backtest.py history
```

`run` imprime el resultado y las ocho comprobaciones. `screen` una tabla con
todas las combinaciones. Lo que ya se calculó se carga de `runs/`; no se repite.
Los símbolos y marcos temporales disponibles son los que muestra `list`.

Tiempos medidos el 2026-12-04 en esta máquina:

| qué | sistema anterior | `backtest.py` |
|---|---|---|
| un backtest en 1h | 4,6 s (y `verify` otros 5,3 s) | 1,7 s |
| 11 estrategias sobre BTC 1m (1.051.200 barras) | 147,7 s (10 estrategias) | 23 s |
| la misma pantalla de 1m, repetida | otros 147,7 s | 4 s |
| 495 celdas en 1h (11 estrategias x 45 símbolos) | unos 38 min solo las corridas (estimado: 495 x 4,6 s) | 68 s |
| las mismas 495 celdas, repetidas | otros tantos | 10 s |

## Añadir una estrategia

Una función en `strategies.py`:

```python
@strategy
def mi_estrategia(b, n=20):
    """Una línea que diga qué hace."""
    return {"pos": position(b.close > b.sma(n))}
```

`pos` es la posición querida al cierre de cada barra: `+1`, `-1` o `0`. El motor
entra en la apertura de la barra siguiente. Los parámetros de la función son los
que se pasan con `--params`. Las salidas opcionales (`stop_dist`, `target_dist`,
`stop`, `target`, `max_bars`) están explicadas al principio de `strategies.py`.

## Qué hace y qué no hace

**Hace:** estrategias direccionales sobre barras, largos y cortos, una posición
a la vez, con comisión, deslizamiento y funding.

**No hace:** órdenes limit, market making, grids, varias posiciones a la vez,
pares, carteras, apalancamiento. Una estrategia que necesite eso no se puede
juzgar con este motor.

Las reglas del simulador están declaradas una sola vez, al principio de
`backtest.py`: entrada en la apertura siguiente, un trade por señal, el stop se
ejecuta antes que el objetivo si una barra toca los dos, un hueco se ejecuta en
la apertura, liquidación a cero.

## El veredicto

Ocho comprobaciones, iguales para todas las estrategias. PASS solo si pasan las ocho:

1. al menos 30 trades
2. profit factor mayor que 1,2 tras costes
3. retorno neto positivo
4. fuera de muestra (el último 30 % de los datos): PF mayor que 1 y neto positivo
5. verde en dos de los tres tercios de la ventana
6. los cinco mejores trades no superan el 100 % del beneficio
7. el intervalo bootstrap del retorno medio por trade está por encima de cero
8. el PF sigue por encima de 1 con el doble de comisión

`run` muestra además buy & hold al contado sobre la misma ventana, el resultado
sin comisión y con el doble de comisión, y el funding pagado.

**Un PASS dentro de un `screen` grande puede ser azar.** El 2026-12-04, con 11
plantillas sobre 45 símbolos en 1h, pasaron 6 de 495 celdas: eso es lo que
produce el azar más algún candidato. Un PASS es una hipótesis: se vuelve a
correr sola con `run` y se compara con buy & hold.

## Qué hay en el repositorio

| qué | es |
|---|---|
| `backtest.py` | el motor: datos, simulador, métricas, veredicto, línea de comandos |
| `strategies.py` | las estrategias, una función cada una |
| `test_backtest.py` | las pruebas: `python test_backtest.py` |
| `data/` | klines de Binance, funding y acciones de Alpaca |
| `runs/` | un JSON por backtest, con todos sus trades |
| `recorder/`, `forward/` | lo que sigue vivo: el grabador de order-flow y el libro paper (ver `AGENTS.md`) |
| `archive_docs/` | el README y las reglas anteriores, íntegros |
| `code/`, `results/`, `edge/` y el resto | el sistema anterior, congelado: el historial de campañas hasta el 2026-12-04 |

## Historial

Hasta el 2026-12-04 este repositorio funcionaba con `code/vrun.py` (74 adapters,
9.073 artefactos). Sigue entero como historial y sus informes siguen en
`results/`. Las reglas con las que se construyeron están en
`archive_docs/AGENTS_until_2026-12-04.md`. El motor nuevo no lo usa ni lo
reemplaza retroactivamente: los resultados viejos no se han recalculado con él.
