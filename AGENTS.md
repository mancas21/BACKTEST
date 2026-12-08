# AGENTS.md — backtest-system

Reglas para cualquier agente (o persona) que trabaje en este repositorio.
Cortas a propósito. Las reglas del sistema anterior, íntegras, están en
`archive_docs/AGENTS_until_2026-12-04.md`.

## 1. Lo que se usa: `backtest.py`

    python backtest.py list
    python backtest.py run <estrategia> <symbol> <tf> [--params k=v,...] [--risk 0.01] [--flip]
    python backtest.py screen --strategies all|a,b --symbols A,B --tfs 1h,15m
    python backtest.py history

- Backtestear una estrategia nueva = escribir UNA función en `strategies.py` y
  ejecutarla. Nada más: ni adapter, ni registro, ni informe, ni verificación.
- Un resultado vive en `runs/<nombre>_<clave>.json`. La clave es un hash del
  código, los parámetros, los costes y el fichero de datos: el mismo comando
  devuelve el archivo guardado. No hay bucle de reverificación.
- `code/`, `results/` y `edge/` son el sistema anterior: congelado. No se
  edita, no se vuelve a correr una campaña vieja, no se importan sus módulos.

## 2. REGLA 0 — ningún número sin archivo

Un número es un resultado solo si está dentro de un `runs/*.json`. No se
escribe una cifra a mano, no se cita de memoria, no se estima, no se mezcla con
la de otra estrategia. Si no hay archivo no hay número: se ejecuta el comando o
se dice "no medido".

## 3. Lo que es igual para todas las estrategias

- **Costes**: 11 bps de ida y vuelta (5 de comisión + 0,5 de deslizamiento por
  lado). **Funding** cobrado en cada asentamiento mientras hay posición en un perp.
  Un perp sin su fichero de funding no puede dar PASS (`funding_ok`), y
  `jup_regime` falla si falta ese fichero: no hay puerta abierta en silencio.
- **Veredicto**: ocho comprobaciones (función `verdict` de `backtest.py`):
  trades >= 30, profit factor > 1.2, retorno neto > 0, fuera de muestra (el
  último 30 % de los datos) con PF > 1 y neto > 0, verde en 2 de 3 tercios,
  los 5 mejores trades <= 100 % del beneficio, intervalo bootstrap por encima
  de 0, PF > 1 con el doble de costes. PASS solo si pasan las ocho.
- **Una estrategia, un veredicto** (REGLA 1): se juzga solo sobre su archivo.
  Que un pariente haya fallado no es evidencia de nada.
- **Fuera de muestra con PF < 1 = KILL.** Sin elegir ventanas ni pescar
  parámetros para revivir un resultado muerto.
- **Muchas celdas probadas = algunos PASS por azar.** Un PASS dentro de un
  `screen` es una hipótesis: se vuelve a correr sola con `run`, se compara con
  buy & hold y se dice cuántas celdas se probaron en total.
- **Lo que el motor no hace** no se simula de otra manera: órdenes limit,
  market making, grids, varias posiciones a la vez, pares, carteras,
  apalancamiento. Se declara "no backtesteable aquí".

## 4. Antes de tocar el motor

- `python test_backtest.py` debe pasar. Es la única prueba de que el motor
  calcula lo que dice (simulador rápido contra simulador lento, respuestas a
  mano, datos reales). Un cambio en `backtest.py` con ese test en rojo no vale.
- Cambiar `backtest.py` o una estrategia cambia la clave: lo calculado antes
  queda obsoleto y se recalcula a la siguiente corrida.
- `data/` es append-only y es la única fuente de datos de mercado.

## 5. Lo que sigue VIVO y no se toca

| qué | dónde | cómo corre |
|---|---|---|
| Grabador de order-flow | `recorder/recorder.py` | tarea `EDG_recorder_keepalive_15min` |
| Libro paper XRPUSDT (forward) | `forward/run_forward.cmd` -> `code/forward_once.py` -> `code/neutral_paper_1m.py --once` | tarea `BacktestSystem_ForwardHourly`, cada hora a :05 |

Los dos dependen de rutas dentro de `code/` y `recorder/`: no se mueven ni se
renombran. Los demás procesos Python de esta máquina (`trading-engines`) son de
otro repositorio.

## 6. Lecciones que siguen valiendo

- **El funding.** Un backtest de un perp sin funding es otro backtest.
- **TradingView** es para mirar, nunca para números.
- **Un libro con órdenes pasivas** (maker, intrabarra) no es certificable en
  barras de 5 minutos o más.
- **Portar un Pine**: se copian sus constantes y sus reglas de ejecución a una
  función de `strategies.py`. Un puerto que da cero señales casi siempre es un bug.
- **Stop del JUP (`jup_regime`).** El trailing se calcula de forma causal: la salida de la barra i
  usa solo el stop fijado por barras anteriores. Al tocarse, la estrategia queda plana en esa barra y
  no reentra hasta la siguiente señal de entrada (sin reentrada en la misma barra).
- **Datos**: `data/` tiene los klines de Binance (perps), su funding y las
  acciones de Alpaca. `python backtest.py list` muestra qué hay.
