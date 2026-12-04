# Auditoría del harness — 2026-12-04

Auditoría del propio sistema de backtest (no de una estrategia): la capa de
métricas, la batería de gates, el `run_id`, `verify`, `save_artifact`, la
capa de política v3 y la salud del corpus — engine **y datos**. Rol: quant
researcher + developer. Cada hallazgo lleva el comando que lo reproduce. Este
informe no cita ningún resultado de estrategia: los números de mercado siguen
viviendo en los artefactos que cada campaña citó.

**Las tablas exactas de esta auditoría son ficheros, no prosa** (se regeneran
con el comando que encabeza cada uno):

- `results/audit_2026-12-04_corpus_integrity.txt` y `.json` —
  `python code/_corpus_integrity.py --data --why` (y `--json`): estado de cada
  artefacto y, para cada uno que ya no casa, qué input cambió.
- `results/audit_2026-12-04_reports_integrity.txt` —
  `python code/_corpus_integrity.py --data --reports`: qué documentos citan
  artefactos que ya no son re-derivables (la lista de refresco).
- `results/audit_2026-12-04_reports_integrity_engine_only.txt` — el mismo
  barrido sin el hash de datos (solo el drift de engine, H3).
- `results/audit_2026-12-04_integrity_vs_verify.txt` — la predicción de la
  herramienta contrastada con `verify` de verdad, muestra por clase.
- `results/audit_2026-12-04_dsr_ledger.txt` — `python code/_dsr_ledger_audit.py`
- `results/audit_2026-12-04_sources_closure.txt` —
  `python code/_sources_closure_audit.py --all`
- `results/audit_2026-12-04_harness_selftest.txt` —
  `python code/_harness_audit_selftest_20261204.py`
- `results/audit_2026-12-04_quant_metrics_selftest.txt` —
  `python code/_quant_metrics_selftest.py`

Los conteos van en palabras (regla de la casa: un conteo es un número
derivado, `guard` no lo puede respaldar). Los identificadores de artefactos
que ya no son re-derivables **no se escriben aquí a propósito**: este informe
se pasa a sí mismo la regla de la sección "Reglas", y están en los ficheros
de arriba, línea por línea.

## Resumen: qué cambió en el estado del mundo

De los nueve mil setenta y tres artefactos almacenados, **mil trescientos
treinta y nueve son re-derivables por hash hoy**: engine idéntico byte a byte,
y todos los demás hashes que `verify` compara (entorno, ledger, política,
inputs bajo su corte) coinciden con el disco. Solo falta la re-ejecución del
engine, que es trabajo de `verify`. Los demás no lo son, por cuatro causas
distintas y acumulables: el código del engine cambió, los datos cambiaron
dentro del corte, la lista de inputs que lee el comando cambió, o el engine
desapareció.

1. **G5 nunca se evaluaba.** **Corregido.**
2. **G7 nunca se evaluaba en producción, y su bar de deflación está
   contaminado.** Cableado corregido; el bar **abierto**.
3. **Más de la mitad del corpus tiene un engine editado después de escribirse**
   (drift de código, más el de `sources`). **Abierto: decisión.**
4. **Diez adapters importan código que su `run_id` no liga.** **Abierto.**
5. **Los datos NO son append-only.** Huecos de klines y de funding se
   rellenaron después de escritos los artefactos que los leían: ciento
   cuarenta y un artefactos con engine exacto están STALE, entre ellos los
   cuatro que `AGENTS.md` cita como verificados para `fvgup`. **Abierto:
   refresco.**
6. **La identidad de los inputs es movible.** Ciento cincuenta y un artefactos
   leen hoy otro conjunto — u otro fichero con el mismo nombre en otro
   directorio y con otra historia — que cuando se calcularon. **Abierto.**
7. **El `run_id` lleva rutas absolutas.** Los mismos bytes en otro directorio
   dan STALE: los artefactos versionados solo verifican en esta máquina y
   ruta. **Abierto: decisión.**
8. **`verify` tenía cuatro defectos más** (traza en vez de rechazo, una
   llamada que descartaba su propio resultado, un core comparado a medias, y
   un artefacto de tercera generación reconstruido sin su entorno).
   **Corregidos.**
9. **La capa de política v3 declara cosas que no hace** (cubos por régimen,
   sentido de `cleared`, embargo sin relación con la duración de las
   posiciones). **Abierto: no se editó, porque un adapter liga ese fichero por
   hash.**

## Hallazgos

### H1 — G5 muerto: `_benchmark_series` leía la forma equivocada (CORREGIDO, alto)

`vrun._benchmark_series` exigía filas de `inputs` con forma de lista y los
artefactos las guardan como diccionarios, así que devolvía vacío siempre. Se
midió sobre el corpus entero antes y después de la corrección (los conteos
están en `results/audit_2026-12-04_harness_selftest.txt` y en la tabla del
fichero de integridad). Dos defectos más en la misma función: relee el fichero
original completo en vez del corte congelado que el `run_id` liga, y no
compara ni un byte contra el hash grabado.

Corrección (`code/vrun.py`): lee las dos formas; sirve el mismo slice
congelado que corrió el engine y se niega si sus bytes ya no hashean al
artefacto; recorta la serie a la ventana operada (primer entry, último exit)
para que libro y benchmark se midan sobre los mismos días. Si no puede
servirse, `compute_gates_v2` devuelve la causa en `benchmark_note`.

Artefactos reales sobre los que se comprobó que G5 ahora evalúa (ninguno de
ellos pasa la batería completa; eso no es lo que se midió aquí):

- cien BTCUSDT 1h — `478fa71886cadf22`
- cien SUIUSDT 1h — `097890ec766df229`
- tspider XLE 5m — `0406c2a1637742ee`
- tspider VOO 1w — `01e5a9fb6a64e749`

Los únicos `trades_v2` que siguen sin benchmark son los de `cien` con
marcas de tiempo en mil novecientos setenta (H9).

### H2 — G7 muerto en producción y con el bar contaminado (cableado CORREGIDO; bar ABIERTO, alto)

**Cableado.** `compute_gates_v2` pasaba `n_trials` y `trial_sr_var` desde las
métricas del propio artefacto. Cero artefactos del corpus los declaran: además
de muerto, el diseño permitía que un engine fijase su propio conteo de trials.
Ahora el harness lee el ledger encadenado (`_trial_ledger_context`), verifica su
cadena, y con la cadena rota no aporta nada (fail-closed). La declaración del
artefacto queda como respaldo declarado y el resultado lo nombra en
`trial_ledger`.

**El bar.** El DSR deflada con el máximo esperado de N trials
(Bailey y Lopez de Prado, dos mil catorce), y su varianza V[SR] es
`TrialLedger.sr_variance()`: la varianza transversal de los `sr_daily`
guardados. Ese estimador presupone trials intercambiables, ruido alrededor de
cero. Lo que hay guardado es otra cosa (`python code/_dsr_ledger_audit.py`):

- de mil cuatrocientos ochenta y seis trials contados, solo unos cuatrocientos
  quince llevan `sr_daily`;
- diecinueve de ellos tienen un Sharpe diario absoluto de media unidad o más
  (el peor roza la unidad negativa: un libro arruinado) y aportan cerca del
  sesenta por ciento de la suma de cuadrados;
- el bar resultante es más de seis veces el mejor `sr_daily` que ningún trial
  ha producido. El máximo esperado bajo la hipótesis nula no puede superar por
  seis veces el máximo realizado;
- con el estimador de **muestreo** (lo que la fórmula significa si los trials
  no tienen habilidad: Var(SR) ≈ uno entre T menos uno, con T leído del span
  de cada artefacto) el bar baja a cerca de una vez y media el mejor trial
  realizado, y en unidades-t pasa de cerca de veinte a unos cuatro a seis para
  un candidato de mil a dos mil días.

No es honestidad del detector: es un benchmark mal especificado. Los robustos
(winsorizado, IQR, MAD) quedan a modo de diagnóstico en la tabla; ninguno se
ha aplicado al gate.

**No se ha tocado la política.** Cambiar el estimador cambia veredictos y, por
la doctrina del repo, exige pre-registro y recalibrar nulo y potencia con la
política final. El camino propuesto está en "Decisiones".

### H3 — Drift de engine: más de la mitad del corpus (ABIERTO, alto)

`python code/_corpus_integrity.py` clasifica cada artefacto sin correr nada,
comparando el `engine_sha256` de su core con el hash de los `sources` del
adapter tal como están hoy en disco:

- cuatro mil setecientos setenta y un artefactos (algo más de la mitad) tienen
  el engine exacto;
- cuatro mil doscientos noventa y dos derivan porque **cambió el código** del
  engine después de escribirse el artefacto;
- cuatrocientos cincuenta y cuatro derivan porque el adapter hoy hashea
  ficheros que entonces no (precedente existente: `p100screen` añadió seis,
  `pack50` añadió `tv2_bridge.py`, `gatecal` añadió `_gates_v2.py`);
- cuarenta y nueve huérfanos (`sax`, engine perdido, conocido) y cinco
  truncados (H5).

Se probó y se descartó la hipótesis del fin de línea: el drift de fin de línea
explica una fracción despreciable. Es código editado. La causa estructural es
que los engines se editan en sitio sin conservar los bytes anteriores: tocar el
`Book` compartido (`code/p100_screen_engine.py`) arrastra más de mil artefactos.

Por documento (`--reports`, solo engine; tabla en
`results/audit_2026-12-04_reports_integrity_engine_only.txt`): de ciento
veintisiete documentos que citan al menos un identificador, sesenta y seis
citan solo artefactos con engine exacto y sesenta y uno citan al menos uno que
no. Con drift completo: los dos de `scalpma20`, `QWEN50`, los dos de `s101`,
`cbpack_funding`, `pack100`, `cand7`, `bt_cien`, y casi todo `pack50`. Las
campañas recientes (`tspider`, `xsml`, `prompts100`, `qpackv3`, `emavwapv2`)
están limpias.

Casar el hash del engine es necesario, no suficiente: H11 y H12 son la prueba.

### H4 — Dependencias sin hash en los `sources` (ABIERTO, alto)

`engine_sha256` cubre la lista `sources` declarada a mano.
`python code/_sources_closure_audit.py` calcula el cierre estático de imports
de cada adapter y lo compara con lo declarado. Diez adapters importan código
del repo que su `run_id` no liga: un edit a ese fichero cambia los números del
artefacto sin cambiar el id. Todos los imports son reales y usados (lógica de
señal o bootstrap que acaba dentro del artefacto):

| adapter | fichero sin ligar | importado por |
|---|---|---|
| capfloor, ewexh, smcrot | `capfloor_rotation_v1.py`, `smc_structure_rotation_v1.py` | `strat151_ports.py` |
| fvgup | `fvg_upgrades_portfix.py` | `fvgup_engine.py` |
| mpv3, rsidiv | `quant_metrics.py` | `mpv3_engine.py`, `rsidiv_engine.py` |
| pack50c, pack50d | `pack50b_strats.py` | `pack50b_engine.py` |
| qs096 | `qs_strats.py` | `qs096_engine.py`, `qs_d_strats.py` |
| qsf | `pack50_core.py` | `qs_flow_strats.py` |

Consecuencia práctica inmediata: la corrección de `quant_metrics.py` de esta
sesión tocó solo Sortino, Calmar y la anualización, que esos engines no usan.
Se comprobó a nivel de función contra la versión de git: cambiaron
exactamente tres funciones, se añadieron cuatro auxiliares de calendario, y las
esos engines llaman (`ljung_box_test`, `block_bootstrap`) son idénticas byte a
byte; `block_bootstrap` conservó su corriente aleatoria a propósito.

### H5 — `save_artifact` no era atómico (CORREGIDO, medio)

`json.dump` escribía directo a la ruta final: un error de serialización a
mitad (un `np.bool_`, un `Timestamp`) o un proceso matado dejaba un fichero
truncado con nombre de `run_id`. Hay cinco en disco, contados por el manifiesto
SHA y por la cadena. `verify` ya los rechazaba, pero con un mensaje que suena a
tampering.

Corrección (`code/vrun.py`): se serializa primero (un fallo no escribe nada) y
se mueve con `os.replace`. Un artefacto válido existente del mismo id **no se
reescribe** (`results/runs/` es append-only: solo cambiaría `created_utc`); si
una re-corrida deriva métricas distintas bajo el mismo id, se conserva el
original y se avisa. Un fichero que no es JSON válido es residuo y se reemplaza.
`load_artifact` nombra el residuo por lo que es y `artifact_path` valida que el
id sean dieciséis hex.

### H6 — `quant_metrics.py` (CORREGIDO, medio; solo scorecard)

- **Sortino.** El denominador dividía por el número de barras por debajo del
  objetivo en vez de por N: es la semidesviación condicional, no la desviación
  al objetivo. Subestimaba la razón (ya medido: cerca de siete décimas en un
  libro mitad y mitad, y menos de cuatro décimas en un libro con alto acierto).
- **Calmar.** Con pérdida mayor que el capital lanzaba `TypeError` (potencia
  fraccional de base negativa: complejo) y tiraba el scorecard abajo. Ahora la
  ruina es menos cien por cien y la insolvencia se informa como no finito.
- **Anualización.** Una tabla de seis etiquetas con fallback silencioso a la
  hora: `3m`, `30m`, `8h`, `120m`, `240m` y `1w` se anualizaban como si fueran
  horarias (el Sharpe semanal, inflado más de doce veces), y todo libro de
  equidades usaba el calendario veinticuatro sobre siete. Ahora la frecuencia
  se deduce de la etiqueta y sigue el calendario (cripto o sesiones RTH); una
  barra que no es un intervalo temporal (renko, range) se declara no
  anualizable en vez de dar un número equivocado. El scorecard informa del
  calendario usado en `annualization`.

Ningún gate lee Sortino ni Calmar.

### H7 — `verify` corría el engine para descubrir el drift (CORREGIDO, bajo)

`verify` ejecutaba el engine entero y recién después comparaba los hashes.
Ahora compara primero: con más de la mitad del corpus derivado, eso era una
corrida completa por artefacto. El mensaje distingue código editado de lista de
`sources` crecida.

### H8 — Tres scripts con error de sintaxis (ABIERTO, bajo)

`code/_fixer.py`, `code/_patch_debug.py` y `code/_trim.py` son residuos de
heredocs mal cerrados (una comilla colgada): parches de un solo uso, sin
referencias, fuera de todo `sources`. Corregirlos los volvería ejecutables y
parchean otros ficheros por ruta absoluta, así que lo correcto es borrarlos.
No se han borrado: `AGENTS.md` prohíbe borrar en `code/` y son varios los
directorios tocados. Están en git: la operación es reversible.

### H9 — Observado, no corregido

- `code/cien_engine.py`: seis artefactos `cien` de celdas remuestreadas
  (`resample_to` cuatro horas y un día) tienen los tiempos de `trades_v2` en
  mil novecientos setenta (epoch en milisegundos leído como nanosegundos). El
  engine actual ya produce milisegundos correctos y esos artefactos no casan
  con él: son de una versión anterior al fix y fallan cerrado.
- `deflated_sharpe`: con un número efectivo de trials entre uno y dos la
  expansión asintótica da un `sr0` negativo. El máximo esperado bajo la nula no
  puede ser negativo; un floor en cero sería correcto. No hay artefacto en ese
  rango, así que no se tocó.
- `guard` es comprobación de procedencia, no de verificación: un informe puede
  salir `GUARD OK` citando artefactos derivados. `_corpus_integrity.py
  --data --report` cubre ese hueco hoy sin re-correr nada; cablearlo a `guard`
  sería el paso siguiente.
- La varianza del ledger mezcla trials con horizontes muy distintos (el más
  corto, un mes; la mediana, unos tres años y medio).
- `block_bootstrap` (`quant_metrics.py`) es un bucle puro de Python: lento con
  miles de trades. No se vectorizó porque `mpv3` y `rsidiv` lo llaman dentro de
  sus artefactos con esa corriente aleatoria exacta.
- **Tres idiosincrasias del hash de corte de `vrun._slice_serve`**, medidas y
  fijadas por test, ninguna alcanzable en el corpus almacenado y ninguna
  corregida (corregirlas cambiaría `run_id`s ya publicados): con cabecera y
  corte antes de la primera fila se hashea la cabecera (el engine lee un
  fichero solo-cabecera; el comentario del código dice "cero bytes"); en un
  fichero con líneas en blanco (los CSV exportados por el taker) la línea en
  blanco previa a la primera fila excluida queda fuera del slice, así que "un
  corte tras la última fila hashea el fichero completo" no se cumple para
  esos ficheros; y un slice vacío de funding registra el hash de cero bytes
  mientras que el fichero servido contiene la lista vacía. Además el corte
  admite CSV sin cabecera pero `_read_input` no puede describir ese slice
  (toma la primera fila como cabecera): ningún artefacto lee un fichero sin
  cabecera.
- **Asentamientos de funding ausentes dentro del histórico.** Contando
  cadencias hoy: a BTC le faltan cinco asentamientos internos, a ETH cuatro, a
  SOL dos y a SUI uno; cada uno es un cobro de funding que ningún backtest
  puede aplicar. Varios símbolos de cadencia de cuatro horas tienen
  espaciados irregulares (la cadencia cambia a lo largo de la vida del
  contrato). `FUNDING_MANIFEST` mide la cobertura de la ventana operada, no
  los huecos internos: conviene añadir ese control a
  `code/datacheck_funding.py`.
- **Generaciones sin uso.** Ningún artefacto almacenado liga el entorno
  (`env_sha256`) ni el ledger (`ledger_sha256`); tres ligan la política v3
  (familía A, los tres).

### H10 — Lo que esta auditoría NO cubrió

No se auditaron en profundidad el pipeline por etapas de `code/bt.py` más
allá de `one` ni la lógica de señal de engines individuales. Sus selftests
existentes se ejecutaron y pasan; eso no es una revisión de su matemática.

### H11 — Los datos no son append-only: huecos rellenados (ABIERTO, alto)

La segunda generación del `run_id` descansa en una premisa: "los ficheros de
datos son append-only y crecen", así que un artefacto congela un corte y hashea
solo lo anterior, y "un append ya no puede volver STALE un artefacto". La
premisa es cierta para lo que se añade al final y falsa para lo que se añade
dentro.

`python code/_corpus_integrity.py --data --why` recalcula, sin materializar
slices, el hash de cada input bajo el corte congelado de su propio artefacto.
Ciento cuarenta y un artefactos de engine exacto ya no casan, y las cuarenta y
ocho combinaciones (fichero, corte) que hay detrás son todas del mismo tipo:
**el mismo primer registro que al escribir el artefacto, y más filas antes del
corte**. No se borró nada ni se amplió la historia hacia atrás: se rellenaron
huecos. Dieciséis ficheros:

- funding de BTC, ETH, HYPE, JUP, SOL, SPX, SUI y XRP;
- klines nativos de quince minutos de BTC, ETH, HYPE, SOL, SUI y XRP;
- `HYPEUSDT_1h.csv` y `XRPUSDT_1m.csv`.

Los ficheros actuales son regulares (los tres de quince minutos comprobados no
tienen ni un duplicado ni un espaciado distinto de quince minutos), así que lo
que los artefactos almacenados leyeron era un histórico con huecos: menos
barras, y asentamientos de funding que no se cobraron. Es la lección de funding
del propio `AGENTS.md`, en miniatura.

Órdenes de magnitud medidos: el slice congelado de BTC a quince minutos pasa
de doscientas cincuenta y un mil quinientas cuarenta barras a doscientas
cincuenta y un mil setecientas treinta y siete (unas cuarenta y nueve horas de
histórico que faltaban); el de XRP a un minuto gana unas sesenta y ocho mil
barras (unas siete semanas); los cuatro ficheros de quince minutos que lee
`scalpwave` ganan cinco barras cada uno (setenta y cinco minutos comunes a los
cuatro símbolos: un paro de bolsa rellenado después); el funding de XRP gana
entre veintiuno y cuarenta y tres asentamientos según el corte.

**Qué publicado descansa sobre ellos** (tabla por documento en
`results/audit_2026-12-04_reports_integrity.txt`):

- los cuatro identificadores que `AGENTS.md` cita para `fvgup` como
  "verifican bit a bit" están en esta clase; `verify` sobre uno de ellos sale
  con código tres;
- `smqe11`: sus dieciséis; `ml4tfund`: sus siete;
- `qs096`: veintitrés de veinticuatro; `qs097`: los veinticuatro (doce por
  datos, doce por lista de inputs, H12);
- `htffvg`: diez de doce; `ema921`: cinco de ciento uno por datos y dos por
  lista; `nontrend50`: seis y veinticinco; `top10`, `CIEN_REPORT` y
  `equities_transfer`: uno o dos cada uno; `scalpwave`: cuatro; `hmatrend` y
  `cbpackf`: por lista de inputs.

`AGENTS.md` en conjunto cita cincuenta y un identificadores: dieciocho casan
del todo, cuatro están en esta clase, catorce son heredados con hash de
fichero completo (STALE esperado tras cualquier extensión), diez tienen el
engine editado y cinco unos `sources` crecidos.

No es una fabricación: son instantáneas de bytes antiguos (código de salida
tres de `verify`). Pero un informe que diga de ellos "verifican bit a bit" hoy
es falso, y sus números se calcularon con un funding y un histórico de klines
incompletos. Re-correr actualiza los identificadores y puede mover cifras.

### H12 — La identidad de los inputs es movible (ABIERTO, medio-alto)

Ciento cincuenta y un artefactos de engine exacto leen hoy **otra lista de
inputs** que la que grabaron, y `verify` los da STALE. Tres causas:

1. **Apareció un fichero de funding.** Varios adapters declaran "funding donde
   exista el fichero". Cuando se descargó el funding de un símbolo nuevo
   (`JUPUSDT`, `ARBUSDT`, `NEARUSDT`, `BEATUSDT`, …), el mismo comando pasó
   a leer un fichero más.
2. **El mismo nombre en otro directorio.** Para varios símbolos existía solo el
   CSV con columnas de taker; más tarde apareció el nativo (o cambió el orden de
   resolución) y el comando lee ahora otro fichero, con otra historia:
   `UNIUSDT_1h.csv` pasa de nueve mil seiscientas noventa y seis barras
   (directorio taker) a cincuenta y cuatro mil cuarenta y una (nativo);
   `JUPUSDT_15m.csv` de setenta mil ochenta a noventa y seis mil ochocientas
   ochenta y seis. Veinte artefactos son de este subtipo.
3. Cambios de orden o de resolución propios del adapter.

Por campaña: `fingrad` cuarenta y nueve, `cbpack` cuarenta y tres, `nontrend50`
veinticinco, `qs096` trece, `qs097` doce, y sueltos en `ema921`, `smqe`,
`cbpackf` y `hmatrend`.

Consecuencia para el método: **añadir un fichero de datos es cambiar qué lee un
comando ya publicado.** La celda se re-clava (otro `run_id`) y la anterior deja
de ser re-derivable sin que nadie haya tocado ni código ni datos antiguos.

El mensaje STALE de `verify` ocultaba el subtipo dos (mostraba solo el nombre
del fichero, así que parecía el mismo fichero creciendo) y, cuando se añadía un
input, no nombraba cuál. Corregido en H14.

### H13 — El `run_id` lleva rutas absolutas (ABIERTO, decisión, alto)

`core.inputs` guarda cada input como ruta absoluta (`C:\...\data\...`, con
barras invertidas en esta máquina) y el `run_id` es el hash del core entero.
Comprobado en todos los inputs examinados. Y `results/runs/` está versionado en
git.

Se demostró con un clon mínimo real (el directorio `code/`, un artefacto y los
ficheros exactos que leyó, copiados a un directorio temporal): con los **mismos
bytes** — mismo hash y mismo número de barras a ambos lados — `verify` en el
clon responde STALE con código tres. Es lo que obtendrá cualquiera que clone el
repositorio en otra ruta, otro usuario u otro sistema operativo: la publicación
de los artefactos no es reproducible fuera de este directorio, y una corrida
nueva en el clon produce identificadores distintos para los mismos bytes.

No se tocó: hacerlo bien (rutas relativas al repositorio en el core) cambia
todos los `run_id` ya publicados. Las opciones están en "Decisiones".

### H14 — `verify`: cuatro defectos más (CORREGIDO, medio)

1. **Traza en vez de rechazo.** Un adapter que ya no resuelve los inputs de un
   artefacto almacenado escapaba como `KeyError` sin capturar. Ahora la
   resolución de inputs se pregunta antes de correr nada y se rechaza con
   código dos, nombrando la causa.
2. **`data_dir` llamaba una lambda cuyo resultado descartaba.** Con una fuente
   de datos alternativa el override reemplaza toda la lista, pero el código
   llamaba antes a la lambda del adapter, que no conoce el timeframe de
   equidades. Dos artefactos almacenados de `scalpwave` sobre un diario de
   renta variable no eran re-derivables solo por eso. La resolución de inputs vive
   ahora en una sola función (`vrun._resolve_inputs`) usada por las corridas,
   `verify` y la herramienta de integridad; la lista final no cambia para
   ningún otro artefacto, así que no se mueve ningún `run_id`. Uno de los dos
   verifica bit a bit: `37b7af84e45bb772`.
3. **El core se comparaba a medias.** `verify` comparaba cinco claves y los
   inputs; `policy_hash`, `edge_family`, `policy_version` y `cut_enforced`
   también son parte del `run_id` y una edición de política pasaba como OK.
   Ahora el `run_id` re-derivado tiene que ser el del artefacto. Montar ese
   check destapó un defecto latente: `verify` reconstruía los artefactos de
   tercera generación sin `env_gen3`, así que su core re-derivado perdía
   `env_sha256` y no era su propio id (invisible mientras solo se compararan
   cinco claves). Ahora cada artefacto se reconstruye bajo sus propias
   banderas de generación. Ningún artefacto almacenado es de tercera
   generación (H9); los tres que ligan la política v3 siguen verificando:
   `815a32fa4a737378`, `7f4070dbad93b490`.
4. **El mensaje STALE no decía qué se movió.** Ahora distingue "los datos
   cambiaron" de "el adapter lee otro fichero" (con los dos directorios) y
   nombra los inputs que se añadieron o quitaron (H12).

### H15 — La capa de política v3 declara cosas que no hace (ABIERTO, medio; NO editada)

`code/gates_v3.py` (ciento veinticuatro líneas) se leyó entera y se midió sobre
los libros `trades_v2` almacenados. **No se editó**: el adapter `gatecalv3`
declara ese fichero en `sources`, así que cualquier edición deriva sus
artefactos (H3). Corregirlo es, a la vez, decidir re-correr esa campaña.

1. **El "embargo" de G3 no es una purga y su anchura no guarda relación con
   la posición.** Mide cinco veces la mediana de los huecos entre entradas, en
   ambos lados del corte. La purga que evita el solapamiento (la posición
   abierta a caballo del corte) ya la hacía la capa v2, por tiempo de salida.
   Medido sobre los ciento veinticinco libros evaluables: anchura mediana de
   unas quinientas ochenta horas (veinticuatro días) contra una mediana de
   posición de un día; en un solo libro el embargo es más corto que su propia
   posición mediana; en doce libros **vacía el libro entero** (de una a siete
   operaciones) y el resultado es una excepción; retira setecientas cuarenta y
   siete operaciones en ciento dieciocho libros; cambia el PF fuera de muestra
   en noventa y tres, el veredicto de G3 en seis y el de la batería completa en
   ninguno.
2. **La familia E declara cubos de G4 por régimen; no existen.**
   `family_policy` convierte `"regime"` en seis cubos y la capa v2 agrupa
   siempre por mes natural de salida. El hash de política liga una propiedad
   que el código no tiene.
3. **`cleared` sale verdadero con el forward pendiente.** En v3, si G10 está
   pendiente, `cleared` vale lo mismo que el veredicto del backtest; en v2 vale
   falso. Nadie consume hoy esa bandera para un veredicto, pero viaja en el
   resultado.
4. **El test "G11 no tiene veto" no puede fallar:** muta un resultado ya
   calculado y lo compara consigo mismo.

## Reglas que cambian para todo agente

- `save_artifact` **no sobrescribe** un artefacto válido existente. Si imprime
  `WARNING: artifact ... already exists with DIFFERENT metrics`, esa re-corrida
  no reprodujo el original: se investiga con `verify`, no se ignora.
- `compute_gates_v2` lee el **ledger** para G7; un engine ya no necesita (ni
  puede) fijar el conteo de trials en sus métricas.
- G5 se evalúa sobre la ventana operada y el benchmark sale del corte
  congelado. Un `benchmark_note` en el resultado explica por qué no hubo serie.
- `verify` falla rápido con el motivo (código editado o `sources` crecido),
  rechaza por nombre cuando el adapter ya no resuelve los inputs, compara el
  **core entero** (el `run_id` re-derivado) y dice qué input se movió.
- **Antes de publicar: `python code/_corpus_integrity.py --data --report
  <informe>`.** Sale dos si el informe cita un artefacto que no se puede
  re-derivar del disco de hoy. "Verifica bit a bit" es una afirmación con
  fecha: se re-comprueba, no se hereda.
- **"Append-only" solo cubre lo que se añade al final.** Rellenar huecos,
  ampliar funding hacia atrás, o **añadir un fichero de datos** (un funding
  nuevo, un kline nativo de un símbolo que vivía en el taker) cambia lo que lee
  un comando ya publicado. Después de cualquier operación así:
  `python code/_corpus_integrity.py --data --why` y refrescar los informes
  afectados.
- Los inputs de un adapter son parte de la identidad de la celda: un cambio en
  la resolución de ficheros es un cambio de estrategia a todos los efectos y
  se declara.
- Toda edición de un engine deja derivados todos los artefactos previos de ese
  engine. Hasta que exista una copia inmutable de los bytes (ver Decisiones),
  cada fix de engine es también una decisión de re-correr una campaña.
  `gates_v3.py`, `_gates_v2.py`, `gate2.py` y `quant_metrics.py` están en esa
  situación para los adapters que los declaran.

## Validación

- `python code/_quant_metrics_selftest.py` — todo pasa, con casos de regresión
  para Sortino, Calmar, la anualización y el calendario de equidades.
- `python code/_harness_audit_selftest_20261204.py` — ochenta y siete
  comprobaciones, todas pasan: `save_artifact` atómico, `artifact_path`,
  residuo truncado, las dos formas de `inputs`, hash que no casa, ventana
  operada, cableado del ledger; y para la herramienta de integridad, el hash
  in situ igual al que `vrun` registra (con respuesta conocida por
  construcción, y con las propiedades fijadas donde `vrun` tiene una
  idiosincrasia), la clasificación etapa por etapa sobre un adapter falso, y
  el código de salida del modo `--report`.
- **La herramienta contra `verify` de verdad** (re-ejecutando el engine,
  `results/audit_2026-12-04_integrity_vs_verify.txt`): quince identificadores,
  tres por clase predicha más los de la lista anterior — **quince de quince
  coinciden**, con el mismo fichero, el mismo conteo de barras y el mismo
  prefijo de hash en el mensaje. Dos de los que verifican bit a bit:
  `e21714e6018337ae` (ffs) y `66339fcc5f69a55d` (cvrmd).
- `python code/_auditfix_selftest_20261121.py` — todo pasa, antes y después de
  los cambios en `verify`. `_cut_hash_selftest.py`, `_gates_v2_selftest.py`,
  `_gates_v3_selftest.py` y `_env_gen3_selftest.py` pasan.
- `python code/vrun.py verify 2a2f3438e5272ca1` (eqpack) y
  `python code/vrun.py verify 01e5a9fb6a64e749` (tspider) reproducen bit a bit
  con el harness nuevo.
- `python code/doc_lint.py` — PASS.

Durante la sesión las expectativas de varios tests nuevos estaban mal y el
código bien (respuestas "conocidas" que derivaban de una regla que `vrun` no
sigue, fixtures que se sobrescribían entre sí o no eran coherentes con su
propio core). Los tests también cazaron defectos reales de lo nuevo: un caso
en que el hash de la herramienta no era el de `vrun`, una ruta resuelta contra
el directorio de trabajo, un falso positivo de versión que afectaba a mil
trescientos noventa y seis artefactos, y la bandera `env_gen3` de `verify`.
Dos afirmaciones propias se retiraron al comprobarlas: los artefactos
truncados no son los que cita `AGENTS.md` para `fvgup`, y `verify` no crashea
con ellos.

## Decisiones abiertas para el operador

1. **Dependencias sin hash (H4).** Declarar el cierre completo en `sources`
   deja no verificables cerca de novecientos artefactos ya publicados (la
   mayoría de `qsf`) hasta re-correr. La alternativa es que `verify` re-derive
   cada artefacto con la lista de ficheros que él mismo grabó
   (`provenance.engine_files`) y que solo las corridas nuevas liguen el cierre.
   Recomendación: la segunda, porque no toca el museo.
2. **El bar del DSR (H2).** Pre-registrar el estimador de muestreo como política
   nueva y recalibrar nulo y potencia con él. Sin recalibración no se toca.
   La herramienta ya mide ambos estimadores.
3. **Drift del corpus (H3).** Dos piezas: una copia inmutable de los bytes de
   cada engine, ligada al artefacto en el momento de guardar (para que los
   artefactos futuros sobrevivan a las ediciones), y decidir qué hacer con los
   informes que citan artefactos que ya no casan: re-correrlos o marcarlos
   como históricos no re-derivables. Recuperar los bytes viejos de los kits de
   auditoría y copias es posible y no se intentó.
4. **Los tres scripts (H8):** borrar o conservar.
5. **Integridad en `guard` (H9):** si se quiere que `guard` rechace informes
   con artefactos derivados, cableando la comprobación de
   `_corpus_integrity.py --data --report`.
6. **Refresco tras el relleno de datos (H11, H12).** La lista por documento
   está en `results/audit_2026-12-04_reports_integrity.txt`. Re-correr regenera
   identificadores y puede mover cifras (los asentamientos de funding que
   faltaban se cobran); marcar como histórico no. Recomendación: re-correr las
   campañas cuyo informe afirma "verifica bit a bit" y que hoy no lo hace, en
   orden de antigüedad de datos, y hasta entonces citarlas como instantáneas.
7. **`run_id` independiente de la ruta (H13).** Tres opciones: rutas relativas
   al repositorio en el core (correcto, pero re-clava los nueve mil setenta y
   tres identificadores y cada cita de cada informe); que `verify` compare los
   inputs por hash y ruta relativa, de modo que el mismo bytes verifique en
   cualquier clon, aceptando que una corrida nueva en el clon dé otro id; o
   documentar que los artefactos solo verifican en esta máquina.
   Recomendación: la segunda ahora (no toca el museo) y la primera solo con un
   plan de migración.
8. **La capa v3 (H15).** Definir los cubos por régimen o retirar la etiqueta;
   alinear `cleared` con v2; decidir el embargo (ancho por duración de la
   posición, o ninguno, porque la purga ya está en v2) y devolver un fallo
   nombrado cuando vacía un libro. Cualquier edición deriva la campaña
   `gatecalv3` y exige re-calibrar.
