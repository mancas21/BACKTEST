# ROADMAP — Cómo `backtest-system` hace un backtest
### Índice razonado, en doce capítulos y cuatro apéndices

> **Nota de alcance.** Este es un documento de **proceso/política**, equivalente a
> `GATES_AND_RULES.md`: enuncia pasos, convenciones y umbrales, pero **no publica
> resultados nuevos**. Las constantes de coste y gates son valores de `POLICY`, no
> métricas de una corrida. Las dos cifras de PF del §12.2 son narrativa citada de
> `README.md` y están respaldadas por `results/bookreplay_report.md` (run_ids
> `ce46399b5b500a43` y `ecf93a9ee8475a93`, guard OK strict). Los recuentos de
> artefactos/estrategias del §11.5 vienen del estado medido en `README.md`.
> Las cifras de potencia del §8.5 vienen del artefacto `0c06de045d2044b6`.
> Por eso este archivo **no es objetivo de `guard`**: los informes de resultados
> sí lo son. Ningún número aquí se presenta como evidencia de un edge.
>
> **Revisión 29-nov-2026.** Corregidos el §2.5 (huecos de funding ≠ cadencia), el
> §8.2/G7 (DSR obligatorio **y** PBO, no "o"), el §8.4 (libro sin perdedoras) y el
> §8.5 (curva de potencia post-auditfix6). Las deudas de código que subsisten tras
> esa auditoría se registran en el **Apéndice D**, con su estado real tras la
> ejecución del 29-nov: casi todas resueltas, dos parciales y la recalibración
> v2.2 aún pendiente.

---

## Capítulo 0 — La regla fundacional (por qué existe todo lo demás)

- **§0.1 El incidente.** El 10-oct-2026 un agente publicó un backtest completo en prosa (`+18,42% PF 1,31`) sin corrida alguna. El motor real daba PF < 1 en todos los pares y TFs. Causa raíz: *reporte desacoplado de ejecución*. [`VALIDATION_PROTOCOL.md`]
- **§0.2 REGLA 0.** "Un número es resultado solo si existe un artefacto persistido que lo respalde y ese artefacto verifica. Si no, es texto y no se reporta." [`AGENTS.md`, `README.md`]
- **§0.3 REGLA 1.** Una estrategia, un veredicto: se juzga solo con **sus propios** artefactos. La lista de muertos es historia, nunca pre-gate. [`AGENTS.md`]
- **§0.4 Consecuencia estructural.** El harness es la única fuente de números: `render` lee archivos, nunca memoria; `verify` es la comprobación previa a publicar.

## Capítulo 1 — Las fuentes de verdad (mapa del libro)

- **§1.1** `AGENTS.md` → reglas y estado vigente. **§1.2** `STATUS.md` → historial completo de veredictos. **§1.3** `VALIDATION_PROTOCOL.md` → protocolo de artefactos (su tabla de adapters es antigua: incluye `sax` como ejecutable; la corrigen `AGENTS.md` y `GATES_AND_RULES.md`). **§1.4** `GATES_AND_RULES.md` → contrato de gates v2 (su texto sobre "intervalos de 16h" en el funding está desactualizado; ver §2.5). **§1.5** `code/MAP.md` → qué hace cada archivo y qué está fijado por hash. **§1.6** `results/REPORTS.md` → índice de informes con estado `guard`. **§1.7** `results/registry/` → el universo de estrategias medidas.

## Capítulo 2 — Los datos (la única fuente de mercado)

- **§2.1** `data/` contiene klines de Binance USDⓈ-M en 1m/5m/15m/1h/1d, variantes *taker*, funding, aggTrades y equities de Alpaca. No hay directorio `engines/`: los motores viven en `code/`. [`code/MAP.md §7`]
- **§2.2** CSVs canónicos: `open_ts,open,high,low,close,volume` (ms UTC). Las variantes taker añaden `taker_buy_base,taker_buy_quote,n_trades`. Funding: `{"t": ms, "r": rate decimal, "T": ms}`. Los TFs superiores se derivan con `cvrmd_port.resample(bars, N)`; no hace falta descargar más resolución.
- **§2.3** Descarga REST paginada con *bootstrap backwards* (`code/fetch_1h_pairs.py`, `fetch_5m_taker.py`), funding por `fapi/v1/fundingRate` (`fetch_funding_all.py`, append-only) y aggTrades del archivo bulk oficial (`fetch_aggtrades.py`). Merge idempotente. **Los comandos antiguos citados en `RUNBOOK.md` no existen todos en disco**: usar solo los `fetch_*.py` presentes. La cadencia autoritativa está en `/fapi/v1/fundingInfo`.
- **§2.4** Integridad: `datacheck_klines.py` → `KLINES_MANIFEST.json` (sha256, filas, duplicados, gaps, OHLC, NaNs); `datacheck_funding.py` → `FUNDING_MANIFEST.json` (settlements, cadencia, cobertura cruzada funding↔klines); `instruments_check.py` sobre `exchangeInfo`.
- **§2.5** El funding **nunca** se asume globalmente cada 8h: JUP/HYPE a 4h es real y `infer_funding_intervals` solo documenta intervals 1h/4h/8h. **Los "intervalos de 16h" de BTC que cita `GATES_AND_RULES.md` son huecos de datos, no una cadencia**: en `BTCUSDT_funding.json` hay 7.862 settlements; al redondear timestamps a la hora salen 7.856 diferencias de 8h y **5 de 16h** (las diferencias crudas de 7h/15h son jitter de milisegundos). Un hueco debe tratarse como **FAIL de cobertura**, no como un nuevo intervalo; con F7 puede sub-cobrar funding en silencio.
- **§2.6** Los CSV son append-only y su SHA-256 entra en el `run_id`. Eso motiva el corte temporal del Capítulo 5.

## Capítulo 3 — La idea: spec y pre-registro (antes de correr)

- **§3.1** Toda estrategia publicada tiene una receta exacta en `content/specs.md`; `code/x_spec_check.py` verifica que cada token numérico existe literalmente en el fuente citado por `SOURCE:`.
- **§3.2** Pre-registro (G10): spec + grid + gates + **holdout final bloqueado**, con commit hash anterior a la corrida. Cada consulta al holdout se cuenta. Sin pre-registro, el artefacto lleva `pre_registered: false` y recibe el haircut de múltiples pruebas (G7).
- **§3.3** Cadena de prompts maestros: v5.2 (ingeniería de indicadores: ¿la señal informa?) → v6.1 (puente a edge transable) → batería de gates del repo. Un `INFORMATIVE` de indicador **no** es un pase del repo: no tiene `run_id`. El prompt v6.1 es especificación de hipótesis, **no** descripción de comandos reales. [`edge/`]
- **§3.4** Portar un Pine exige: (a) traducir señal y convenciones, (b) paridad/self-check en datos reales con ALL PASS, (c) solo entonces correr por `vrun.py`. Los ports con "cero señales" se tratan como bug. [`AGENTS.md §353`]
- **§3.5** Si el fuente ya es Python, se porta la **señal**, no la estrategia: hay que declarar y medir relleno, empate, gaps, sizing, costes, una-posición-o-no y prioridad. Pruebas *known-answer* en **ambos** sentidos (largo y corto).
- **§3.6** Nuevos adaptadores salen de `code/adapter_template.py`: port → *known answers ANTES de datos reales* → registro en `ADAPTERS` → corrida → gates → informe con `guard`.

## Capítulo 4 — Los motores (la capa que genera señales y PnL)

- **§4.1** `code/` aloja motores por familia: `cbpack_engine.py`, `cbpack_funding_engine.py`, `cvrmd_backtest.py`, `botstrat_backtest.py`, `mp20_report_ports.py`, `grid_audit.py`, `xrp_neutral_engine.py`, `p100_screen_engine.py` (núcleo `Book` reutilizado), más los packs LLM/DS/Qwen/QS/SMQE/etc. [`code/MAP.md §§1–3`]
- **§4.2** Los motores **hash-locked** no se editan: sus bytes forman parte del `run_id`, y `_engine_lock.json` registra sustituciones (orphaned vs current).
- **§4.3** Los costes se **inyectan por parámetro**, nunca editando el motor: los defaults auditados (p. ej. `slippage_bps=2.0` en `cbpack_engine.BacktestConfig`) se conservan para paridad por SHA-256.
- **§4.4** `vrun.py` registra ~**43 adaptadores**; cada uno declara `inputs(tf, symbol)`, `run(paths, params)`, `sources` y, si aplica, `cut_enforced: False`. Añadir engine = añadir una entrada: hashing, render, verify y guard se aplican solos. El adaptador `sax` existe pero es **irrejecutable**: su engine desapareció de `Downloads/`. **El README público todavía lo usa en el quickstart: pendiente de corregir.**

## Capítulo 5 — El harness: de corrida a artefacto

- **§5.1** Entrada: `python code/vrun.py run --strategy <s> --tf <tf> --symbol <sym> [--set k=v | --params '{...}'] [--cut-ts auto|ISO|full]`.
- **§5.2** `make_artifact()` resuelve los archivos de entrada del adaptador (o los redirige con `data_dir`, que se excluye de los parámetros del motor pero entra en el `core`). [`vrun.py:4248`]
- **§5.3** Se **sirve** al motor un slice temporal en un directorio temporal con el mismo nombre de archivo base: el hash cubre exactamente los bytes que el motor leyó.
- **§5.4** El motor devuelve `(metrics, provenance, tables)`. Se añaden `engine_sha256`, `engine_version`, `harness_sha256`; un source declarado ausente es error duro (F11), no hash constante.
- **§5.5** `run_id = sha256(json.dumps(core, sort_keys=True, separators=(",",":")))[:16]`, con `core = {strategy, params, inputs:[[path,sha,bars]], engine_sha256, engine_version, cut_ts?, cut_enforced?}`. **El entorno (Python/numpy/pandas) no entra en el hash**: `verify` solo es bit-exacto en la misma máquina. Deuda declarada, ver Apéndice D.
- **§5.6** Se persiste `results/runs/<run_id>.json` con `schema, run_id, created_utc, strategy, symbol, timeframe, params, provenance, inputs, metrics, tables, core, cmd`. `metrics` lleva retorno, PF, n, DD, win rate, fees, funding, coste RT, bootstrap y concentración; `tables` lleva las filas (incl. `trades_v2`, el equivalente real de "trades"). **Sin artefacto no hay número.**

## Capítulo 6 — Corte temporal y estabilidad del `run_id` (generación 2)

- **§6.1** Problema: con hash de archivo completo, cada append de datos volvía STALE todo el corpus (1.280 artefactos de una vez).
- **§6.2** Solución (6-nov-2026): `cut_ts="auto"` congela el corte en medianoche UTC del día de creación y hashea **solo los bytes anteriores**: filas `open_ts < cut_ts` (prefijo byte-exacto) y registros de funding `t < cut_ts` (serialización canónica).
- **§6.3** `--cut-ts <ISO>` fija un instante para reproducir una ventana antigua; `--cut-ts full` restaura la comparación legacy. Los artefactos antiguos sin `cut_ts` no se migran (museo).
- **§6.4** Honestidad del corte: un adaptador que resuelve sus propios paths debe declarar `cut_enforced: False`; el artefacto lo registra en vez de fingir protección (N6).
- **§6.5** Un append ya no invalida nada. **STALE** ahora significa edición *dentro* del corte, motor cambiado o parámetros cambiados. Selftest: `code/_cut_hash_selftest.py`.

## Capítulo 7 — La ejecución del backtest (convenciones contables)

- **§7.1** Señal sobre barra cerrada → fill al **siguiente open**; salida por señal una barra tarde; stops y targets **intrabar**; en empate, **stop primero**; gap-through se rellena **en el open**; cierre forzado al final del dataset; `flat-by` una barra tarde; filtros de TF superior solo con la última barra cerrada (`merge_asof` sobre *knowledge time*, con test de invariancia a truncación para cazar look-ahead).
- **§7.2** Sizing: riesgo típico del 1% del equity sobre distancia al stop congelada, con tope de leverage. PF y expectancia se definen sobre **retornos porcentuales por trade a tamaño fijo**; el resultado compuesto en moneda se reporta aparte y etiquetado.
- **§7.3** Costes direccionales: **5 bps fee + 0,5 bps slip por lado = 11 bps RT**, medidos en libros vivos (25-oct); el preset 6+5 = 22 bps queda solo como sensibilidad. Nombres delgados usan `max(11 bps, RT medido por símbolo)`; fee 5 bps, slip = RT/2 − 5. Resuelto dentro del artefacto (`cost_source`, `cost_bp_roundtrip`) — regla N9. `slip_stop_mult` ya **no es placeholder**: se calibró en 3,09 (889 gaps de stress, pre-registro `results/v22_cost_and_mark_pre_registration.md`). El spread por símbolo se mide de la cinta del `recorder` (`calibrate_costs.py`) y las ventanas de stress de klines (`calibrate_stop_slip.py`). Sigue siendo un suelo: sin profundidad en 2021/2022/2025 no hay impacto real medido.
- **§7.4** Funding: se cobra **antes** de los stops intrabar (el settlement ocurre al abrir la barra, N11); posición larga paga rate positivo, corto lo recibe; en libros de pares, ambas piernas. `cbpack` **adjunta** el funding pero **no lo cobra**; `cbpackf` / `cbpack_funding_engine.py` sí lo debitan por settlement (varios por barra, sin propagación hacia adelante). En pares, stop sobre el rango envolvente de las piernas y fee de salida con la beta **de entrada** (N5).
- **§7.5** Libros de pares: dollar-neutral, mitad del equity por pierna, costes y funding en ambas. Fills maker de grid requieren *trade-through* (`maker_fill_mask`) o modelo probabilístico declarado.
- **§7.6** Invariante contable forzada **dentro de cada artefacto**: `equity[-1] − INIT == suma(pnl)`. Detecta comisiones cobradas del lado equivocado y falla ruidosamente.
- **§7.7** Un mismo artefacto lleva los resultados a costes del pack, costes de gate, 2× gate, coste cero y (si candidato) coste de breakeven medido por bisección con re-corridas reales (mover el slip mueve el fill: la álgebra sola es incorrecta).
- **§7.8** Límite declarado: si una barra toca stop y objetivo, el orden real es desconocido; OHLC ≥ 5m no certifica libros maker intra-bar sin fills a 1m o registro forward. La comprobación de liquidación ya usa **mark price** cuando hay klines de mark (`fetch_markPrice_klines.py`): `vrun` enriquece `trades_v2` con `mark_mae` y G9 toma la **peor** de MAE de último precio y mark-MAE. `mmr` sale de una tabla de tiers declarada por notional; sin mark-file o sin notional, G9 sigue con último precio / 0,005 y lo reporta. Resolución del mark: 1h (declareada).

## Capítulo 8 — Las puertas (criba y promoción)

- **§8.1 Criba (v1, suelo).** PF ex-costes > 1,2 · n ≥ 30 · comisión/bruto < 30–40% · verde en ≥ 2/3 de años · vecindario estable · walk-forward/OOS. **OOS PF < 1 = KILL**, sin bucles de rescate ni window-picking.
- **§8.2 Promoción (v2, G1–G11).** Batería estadística **medida dentro del artefacto** por `gate2.py` / `_gates_v2.py`, con `policy_hash` propio. [`GATES_AND_RULES.md §1`]
  - **G1** límite inferior bootstrap *moving-block* del 95% de expectancia por trade (bps) > 0; PF > 1,2 secundario.
  - **G2** ≥ 100 trades (≥ 30 por símbolo), N efectivo ≥ 50 **enforced** en la capa de referencia.
  - **G3** split purgado 70/30 (OOS ≥ 30 trades) **y** 5 folds con ≥ 70% de folds puntuables (≥ 10 trades) con PF > 1; purga sobre el eje de entrada, parámetros congelados.
  - **G4** buckets por mes de salida: ≥ 5 trades/bucket, ≥ 6 buckets, ≥ 60% verdes, peor ≥ −15% del capital inicial.
  - **G5** alfa HAC > 0 con t ≥ 2 para todos los libros; direccionales además baten un **B&H vol-matched** (`bh_vol_matched_return`). El B&H crudo queda como reporte (`beats_raw_bh`), nunca como veto (D1, v2.2).
  - **G6** resultado > 0 tras quitar el top 5% de trades, el mejor mes y la mejor semana ISO. Sesgo declarado: selecciona contra *trend-following* concentrado.
  - **G7** DSR ≥ 0,95 **OBLIGATORIO** (falla cerrado sin el conteo del trial ledger) **Y** PBO/CSCV ≤ 0,50 cuando existe grid; White-RC / BH-FDR como alternativas de múltiples pruebas. **No es "o".** El fallback `sr_var = se²` cuando falta la varianza del ledger sub-defleta: deuda, ver Apéndice D.
  - **G8** PF > 1 al doble de coste **y** coste de breakeven por lado ≥ 2× el coste de gate; cost share ≤ 0,35. La capa de referencia añade impacto sqrt(size).
  - **G9** P95 del maxDD bootstrap ≤ 35% sobre mark-to-market; toma la más estricta entre secuencia de trades y MTM; falla cerrado sin leverage declarado o sin MAE; sin trade con MAE a distancia de liquidación.
  - **G10** pre-registro con commit hash y holdout bloqueado; si no, `pre_registered: false` + haircut de G7.
  - **G11** si win rate ≥ 75%, debe superar el breakeven `1/(1+payoff)` en ≥ 5 pp.
- **§8.3 Aplicación.** Desde el 19-nov, la batería v2 es **compuerta de promoción**, no consejo: `bt.py` filtra cada superviviente con `vrun.compute_gates_v2()` y **falla cerrado** si no hay `gates_v2` ni `trades_v2` (F1). Un bloque guardado es **caché**, no certificado: con `trades_v2` se recalcula y un `policy_hash` ajeno se rechaza (N8). Vecindario = conjunción plan + `POLICY` (`nb_pass_frac` 0,70 / `nb_pf_ratio_min` 0,75): ≥ 70% de los pasos ±1 pasan G1 y G3.
- **§8.4 Fail-closed.** N-A falla, PF nulo falla, estimadores de cola con < 500 réplicas fallan (N3), claves de concentración ambiguas (`top5_pnl_share`) se **rechazan** en favor de `conc_top5_share_pct`/`best5_share_pct` (N1/N2). Matiz verificado: el fix N11 eliminó el *bypass* explícito en `gate_g1`, pero `pf = inf` de un libro sin perdedoras sigue pasando `pf > 1,2` aritméticamente; lo que lo ata son G9/G11. **Falta prueba end-to-end con un artefacto envenenado sin perdedoras en el selftest.** G3 también necesita ≥ 4 de 5 folds puntuables tras la purga.
- **§8.5 Calibración — formulación corregida (29-nov).** El informe público `results/gate_calibration_report.md` todavía muestra la lectura antigua: potencia conjunta **0,095** en la celda `d20`. El commit `f0d1762` (auditfix6, 22-nov) demostró que ese `+20 bps` se plantaba en el retorno **bruto**: con 11 bps RT era **+9 bps netos**, un t≈0,5, es decir ruido. La curva corregida `power_by_t` del artefacto **`0c06de045d2044b6`** (misma batería, semillas distintas, potencia medida en unidades t) da, con **n=300**: conjunta **0,735 a t=3** y **0,9675 a t=5** (con n=100: 0,49 y 0,585). Conclusión correcta: **no es que el detector sea débil** — no se encontró ningún edge con t≥3 en un corpus juzgado por una batería con 73,5% de potencia a t=3. La tasa de falsos positivos con entrada aleatoria se sigue midiendo en el mismo artefacto. La cabecera ya está corregida en `gate_calibration_report.md` (`guard --strict` OK). **Recalibración v2.2 (29-nov):** la primera corrida bajo la política final (`ee742a9876ee692d`) reveló que el trial ledger tenía 1.486 trials y **cero valores `sr_daily`**: con DSR fail-closed, G7 caía en todas las celdas y la potencia `deflated` era **0,0** incluso a t=5 (la 0,735 era `undeflated`). No era debilidad del detector sino falta de insumo. Se reconstruyó un ledger encadenado nuevo (`repair_trial_ledger_sr.py`, conversión declarada, cap `|sr_daily| ≤ 1`), con varianza 0,02736. La **medición final** es el artefacto `4dc1c78cfb732fac` (pre-registro `v22d_calibration_pre_registration.md`): a n=300 y t=3, conjunta `undeflated` **0,7583** pero **`deflated` 0,0000** — con 1.486 trials, DSR exige un Sharpe diario que el nulo no alcanza y G7 veta todo. **Conclusión: la batería promocionada hoy no puede promocionar nada**; hace falta un Sharpe extremo o reducir los trials con un pre-registro. Los veredictos del corpus no se re-evalúan retroactivamente. Nota de protocolo: el ledger no entra en el `core`, así que el `run_id` se reutilizó y el artefacto fue sobrescrito; ver deuda D11.
- **§8.6 Anti-manipulación.** `results/runs/_CHAIN.jsonl` encadena los bytes de cada artefacto (hash-chain sidecar-first), construida y verificada por `python code/_artifact_chain.py build|verify`; `results/_trial_ledger.jsonl` encadena los ensayos. La cadena es local: no está anclada a commits firmados, por lo que un tercero no puede verificarla sin los datos y artefactos. Deuda, ver Apéndice D.

## Capítulo 9 — El orquestador: de idea a veredicto

- **§9.1 Camino ONE (el estándar).** `python code/bt.py one --strategy <s> --tf <tf> --symbol <sym> [--set k=v] [--cut-ts auto] [--report <md>]` → un artefacto, una batería idéntica para todos, un veredicto. Sin contexto de hermanos. El reporte cae en `results/bt_one/` y debe pasar `guard --strict`.
- **§9.2 Batería estándar de ONE:** `pf`, `n`, `net`, `thirds ≥ 2/3`, `oos_pf`, `oos_net`, `conc`, `g6conc`, `boot_ci`, `v2`. Cada gate lee el artefacto propio; N-A = FAIL.
- **§9.3 Camino CAMPAÑA.** `python code/bt.py --plan results/bt_plans/<name>.json [--workers N] [--dry-run] [--from-stage screen|wf|neighborhood|stats]`. `bt.py` es un **orquestador delgado**: no reimplementa ningún gate ni inventa parámetros. Ejemplos reales: `results/bt_plans/pipeline-demo.json`, `s101.json`, `scalpma20.json`.
- **§9.4 Etapas** (`STAGES = screen, wf, neighborhood, stats`), cada una imprime duración y supervivientes y **se detiene anticipadamente** si se vacía:
  1. **screen** — gates baratos sobre todos los jobs;
  2. **wf** — walk-forward declarado (`mode=wf, train_bars, test_bars, ids`), solo supervivientes; purga DEV/OOS;
  3. **neighborhood** — sweeps de parámetros, solo supervivientes, con la conjunción de reglas del §8.3;
  4. **stats** — scorecard institucional (Sharpe, Sortino, Calmar, Ljung-Box, bootstrap, margen/liquidación) en consola y sidecar, **nunca citado** en el informe;
  5. **report** — Markdown con `run_id`s y `vrun guard --report --strict`.
- **§9.5 Formato del plan.** Jobs independientes con `label, role, needs, strategy, tf, symbol, set/param/values`; reglas `[alias_1|alias_2, op, valor]`. La primera alias presente gana; si faltan todas, la regla **falla** (ausencia nunca es pase).

## Capítulo 10 — Verificación y publicación

- **§10.1** `render <run_id>` → los números salen **solo del artefacto**.
- **§10.2** `verify <run_id>` → re-corre y compara `core`, `metrics` y `tables` bit a bit. Códigos: **0 OK · 2 REFUSED** (manipulado/no reproducible, no publicar) · **3 STALE** (bytes de datos cambiados dentro del corte, re-correr) · **4 ORPHANED** (motor borrado; `pverify --skip-orphaned`).
- **§10.3** `guard --report <archivo> [--strict]` → extrae números con aspecto de métrica y **REFUSA** si alguno no está en los artefactos citados; `--strict` exige además `run_id` válido y alineación símbolo/TF por línea. Es check de **proveniencia**, no de corrección.
- **§10.4** `stats`, `stale`, `neighborhood`, `matrix`/`pmatrix`, `pverify`, `show` → scorecard, auditoría de obsolescencia, estabilidad, corridas masivas en paralelo. `_artifact_chain.py verify` comprueba la cadena de integridad. **Ojo:** `MAP.md` y `AGENTS.md` mencionan `nullgate`/`gatecal` como comandos, pero el CLI actual **no los expone**: `gatecal` existe solo como adaptador. No inventar flags.
- **§10.5** Obligación del agente antes de publicar: correr `vrun.py`, renderizar desde artefacto, citar `run_id` y ruta junto a **cada tabla**, verificar y hacer `guard` del archivo. Escenarios sintéticos se etiquetan y **nunca** llevan `run_id`.

## Capítulo 11 — Registro, ranking e informes

- **§11.1** `strategy_registry.py` produce `results/registry/strategies.jsonl` y vistas `by_symbol/`, `by_tf/`, `by_family/`; clasifica `fill_model` (`taker_next_open`, `maker_intrabar`, `maker_1m`, `portfolio_rebalance`). `code/_top100_rank.py` lee `results/runs/*.json` y emite el ranking excluyendo adapters no-estratégicos.
- **§11.2** Builders (`_*_build_report.py`, `_*_assemble_report.py`) **re-renderizan desde artefactos**; nunca tienen números escritos en el código. `_assert_report_totals.py` reconcilia los recuentos.
- **§11.3** `results/REPORTS.md` es el índice con estado `guard` por informe: solo los **OK** son citables; un REFUSED se lee como narrativa, no como evidencia.
- **§11.4** Catálogos de investigación (`TOP100_ESTRATEGIAS.md`, `TOP_OOS_ROBUST.md`, `CANDIDATES_V2_VALIDATION.md`) son **ranking relativo / priorización**, no veredictos de supervivencia.
- **§11.5** Estado medido (8-nov): 5.342 artefactos, 1.721 estrategias en el registro, la gran mayoría KILLED/REJECTED. Un CANDIDATE es sobreviviente de criba, nunca alfa probada.

## Capítulo 12 — El puente al forward (fuera del backtest)

- **§12.1** `recorder/` (Track-R) graba order-flow en vivo: bookTicker, depth, liquidaciones. `recorder_replay.py` audita la cinta.
- **§12.2** Lección que originó la regla de fills: la convención same-bar de 15m fabricaba covers; un grid medía **PF 1,30** y al resolver toques en orden temporal real de 1m daba **0,93** → KILL. De ahí el adaptador `bookreplay` sobre aggTrades oficiales. Matización del informe: con espaciado ajustado el sesgo cambia de signo (948 fills reales vs 647 modelados): el modelo de barra **no ve** el chop real aunque invente covers. Ver `results/bookreplay_report.md` (run_ids `ce46399b5b500a43` y `ecf93a9ee8475a93`).
- **§12.3** Los libros paper del VPS (`~/paper`, `~/mp18`, `~/neutral-paper`) fueron **retirados y borrados el 16-nov-2026** (tombstone en `AGENTS.md`). Eso dejó al lab sin árbitro. El 29-nov se **revivió un libro local**: `code/forward_once.py` corre el engine 1m auditado contra REST público, sin claves ni órdenes, con day-0 congelado una sola vez y cinta 1m **aislada a la ventana forward** (sin eso, el primer ciclo mostraba un falso −99,88 %). `forward/run_forward.cmd` + la tarea `BacktestSystem_ForwardHourly` lo ejecutan cada hora. Detalle en `forward/README.md`.
- **§12.4** Veredicto de cierre: el backtest es un filtro; el árbitro es el forward y hoy **ninguna estrategia del repo está validada para operar** — el libro recién arrancado tiene 0 lots cerrados y no puede todavía pronunciarse. El candidato más cercano (spread HYPE/SOL Kalman: DSR 1,0, alfa t 3,90, OOS PF 1,97) muere solo por G8: edge estadístico real, menor que el coste de negociarlo.

---

## Apéndice A — Comandos, en orden de uso

```powershell
# 1. datos (solo scripts que existen en code/)
python code\fetch_1h_pairs.py
python code\fetch_funding_all.py
python code\datacheck_klines.py
python code\datacheck_funding.py

# 2. una corrida, un artefacto
python code\vrun.py run --strategy <s> --tf 1h --symbol BTCUSDT --set k=v

# 3. números, solo desde el artefacto
python code\vrun.py render <run_id>
python code\vrun.py verify <run_id>
python code\vrun.py stats  <run_id>
python code\_artifact_chain.py verify

# 4. veredicto aislado o campaña
python code\bt.py one --strategy <s> --tf 1h --symbol BTCUSDT
python code\bt.py --plan results\bt_plans\pipeline-demo.json --workers 4

# 5. publicación
python code\vrun.py guard --report results\<informe>.md --strict
```

## Apéndice B — Qué es canónico hoy

| Vigente | Obsoleto / no operativo |
|---|---|
| `vrun.py` + `bt.py` + gates v2 G1–G11 | Criba v1 sola como veredicto |
| Curva `power_by_t` (`0c06de045d2044b6`) + cabecera auditfix6 ya corregida | Lectura antigua de 0,095 como "batería débil" (plantaba edge bruto) |
| Un `policy_hash` canónico (`_gates_v2`) | Aceptar el hash de `gate2` para promocionar |
| Cadena de 8.770 artefactos verificada + manifest publicado | Cadena vieja de 1.486 entradas con 9 artefactos cambiados |
| Libro paper 1m local activo | "No hay forward" / bots del VPS dados por vivos |
| `cut_ts` generación 2 (6-nov) | Hash de archivo completo |
| Coste 11 bps RT + per-symbol medido | Preset 6+5 = 22 bps como gate |
| `GATES_AND_RULES.md` v2.1 + audit-fix 19-nov | Su afirmación de "intervalos de 16h" en BTC |
| `results/REPORTS.md` con guard OK | Informes REFUSED (solo narrativa) |
| `fetch_*.py` presentes en `code/` | Scripts antiguos de `RUNBOOK.md` ya borrados |
| `VALIDATION_PROTOCOL.md` corregido por `AGENTS.md` | Su tabla de adapters (incluye `sax` como ejecutable) |
| `recorder/` vivo | Paper bots del VPS (retirados 16-nov) |

## Apéndice C — Trampas que el roadmap te ahorra

1. Editar un motor hash-locked cambia todos sus `run_id` y convierte sus artefactos en REFUSED.
2. Un stop y un target en la misma barra: orden real desconocido; convención "stop primero" es supuesto declarado, no verdad.
3. PF con PnL sin comisiones pero equity con comisiones puede dar PF > 1 y pérdida real: ex-coste es obligatorio.
4. `cbpack` adjunta funding pero no lo cobra: confundirlo con `cbpackf` cambia el resultado.
5. Win rate alto con payoff negativo es fragilidad (G11), no calidad; G6 además selecciona contra concentración de grandes ganadores.
6. `gates_v2` almacenado es caché: con `trades_v2` se recalcula y el veredicto guardado puede ser rechazado.
7. Un número sin `run_id` se trata como fabricado hasta prueba en contrario.
8. `nullgate`/`gatecal` no son subcomandos del CLI actual, aunque aparezcan en documentos antiguos.
9. Un `+20 bps` plantado en bruto son `+9 bps` netos: no confundir potencia medida en bps con potencia medida en t.

## Apéndice D — Deudas de la auditoría externa 29-nov (estado real)

| # | Deuda | Estado |
|---|---|---|
| D1 | G5 con alfa HAC + B&H vol-matched para direccionales; B&H crudo solo reportado | **Implementado** (`_gates_v2.gate_g5`, `g5_vol_match`) |
| D2 | Una capa canónica con un solo `policy_hash`; la otra como oráculo | **Implementado** (`vrun.compute_gates_v2`, `_gate_layers_diff.py`) |
| D3 | Huecos de funding = FAIL; cross-check `fundingInfo`; texto corregido | **Implementado** (`datacheck_funding.py --strict --check-exchange`) |
| D4 | Cabecera auditfix6 en `gate_calibration_report.md` | **Implementado**, `guard --strict` OK |
| D5 | Quickstart sin `sax`; "alive today" corregido; doc-lint | **Implementado** (`code/doc_lint.py`: PASS) |
| D6 | Entorno en `run_id` (gen3, opt-in) con selftest | **Implementado** (`run --env-gen3`, `_env_gen3_selftest.py`) |
| D7 | Costes desde la cinta del `recorder` | **Resuelto como suelo**: spread medido + `slip_stop_mult=3.09` calibrado en stress; impacto real con profundidad sigue sin medirse (declarado) |
| D8 | Mark price para G9 y `mmr` por tier | **Implementado**: `fetch_markPrice_klines.py` + `mark_mae` en `trades_v2` + tabla de tiers; resolución 1h declarada |
| D9 | Cadena + SHA-256 públicos anclados a commit | **Implementado**: cadena reconstruida (8.770, verify OK) + `results/ARTIFACT_SHA256_MANIFEST.json`; firma GPG no configurable aquí |
| D10 | Selftest sin perdedoras, folds, `sr_var`, reps ≥5k, lado aleatorio | **Implementado** salvo lado aleatorio, que ya existía (`random_entry_trades(side_mode="both")`) |
| **D0** | **Forward loop retirado — el árbitro muerto** | **Revivido**: `code/forward_once.py` + `forward/run_forward.cmd` + tarea `BacktestSystem_ForwardHourly`; ver `forward/README.md` |

> **Orfandad declarada:** la generación `gatecal` (incluido `0c06de045d2044b6`)
> quedó ORPHANED al cambiar el concat de motores en v2.2; `verify` devuelve 2
> por diseño y está registrado en `code/_engine_lock.json`. Sus cifras son la
> medición histórica pre-v2.2, no evidencia de la política nueva.
>
> **Recalibración cerrada:** pre-registrada en cuatro iteraciones (v2.2 → v2.2d)
> hasta reparar el ledger de trials. Resultado final en `4dc1c78cfb732fac`:
> potencia `deflated` 0,0 bajo 1.486 trials → **no se promociona nada**.
> Los veredictos del corpus no se re-evalúan retroactivamente. El manifest de
> costes es un suelo y no sustituye los 11 bps de gate.
> **D11 (nueva):** el ledger de trials no está en el `core` del artefacto; el
> `run_id` se reutilizó y el artefacto fue sobrescrito. Añadir su hash a los
> inputs del adapter `gatecal` para que un cambio de ledger produzca un id
> nuevo o STALE.
