# ROADMAP — Cómo `backtest-system` hace un backtest
### Índice razonado, en doce capítulos y tres apéndices

> **Nota de alcance.** Este es un documento de **proceso/política**, equivalente a
> `GATES_AND_RULES.md`: enuncia pasos, convenciones y umbrales, pero **no publica
> resultados nuevos**. Las constantes de coste y gates son valores de `POLICY`, no
> métricas de una corrida. Las dos cifras de PF del §12.2 son narrativa citada de
> `README.md` y están respaldadas por `results/bookreplay_report.md` (run_ids
> `ce46399b5b500a43` y `ecf93a9ee8475a93`, guard OK strict). Los recuentos de
> artefactos/estrategias del §11.5 vienen del estado medido en `README.md`.
> Por eso este archivo **no es objetivo de `guard`**: los informes de resultados
> sí lo son. Ningún número aquí se presenta como evidencia de un edge.

---

## Capítulo 0 — La regla fundacional (por qué existe todo lo demás)

- **§0.1 El incidente.** El 10-oct-2026 un agente publicó un backtest completo en prosa (`+18,42% PF 1,31`) sin corrida alguna. El motor real daba PF < 1 en todos los pares y TFs. Causa raíz: *reporte desacoplado de ejecución*. [`VALIDATION_PROTOCOL.md`]
- **§0.2 REGLA 0.** "Un número es resultado solo si existe un artefacto persistido que lo respalde y ese artefacto verifica. Si no, es texto y no se reporta." [`AGENTS.md`, `README.md`]
- **§0.3 REGLA 1.** Una estrategia, un veredicto: se juzga solo con **sus propios** artefactos. La lista de muertos es historia, nunca pre-gate. [`AGENTS.md`]
- **§0.4 Consecuencia estructural.** El harness es la única fuente de números: `render` lee archivos, nunca memoria; `verify` es la comprobación previa a publicar.

## Capítulo 1 — Las fuentes de verdad (mapa del libro)

- **§1.1** `AGENTS.md` → reglas y estado vigente. **§1.2** `STATUS.md` → historial completo de veredictos. **§1.3** `VALIDATION_PROTOCOL.md` → protocolo de artefactos. **§1.4** `GATES_AND_RULES.md` → contrato de gates v2. **§1.5** `code/MAP.md` → qué hace cada archivo y qué está fijado por hash. **§1.6** `results/REPORTS.md` → índice de informes con estado `guard`. **§1.7** `results/registry/` → el universo de estrategias medidas.

## Capítulo 2 — Los datos (la única fuente de mercado)

- **§2.1** `data/` contiene klines de Binance USDⓈ-M en 1m/5m/15m/1h/1d, variantes *taker*, funding, aggTrades y equities de Alpaca. [`RUNBOOK.md`, `code/MAP.md §7`]
- **§2.2** CSVs canónicos: `open_ts,open,high,low,close,volume` (ms UTC). Los TFs superiores se derivan con `cvrmd_port.resample(bars, N)`; no hace falta descargar más resolución.
- **§2.3** Descarga por ZIP mensual de `data.binance.vision` (1 request/mes, no 350 REST), merge idempotente, detección del mes de listado por búsqueda binaria. [`code/cvrmd_fetch_1m.py`]
- **§2.4** Integridad: `datacheck_klines.py` → `KLINES_MANIFEST.json`; `FUNDING_MANIFEST.json`; aggTrades con su propio manifiesto; `instruments_check.py` sobre `exchangeInfo`.
- **§2.5** El funding **nunca** se asume cada 8h: `infer_funding_intervals` detectó moda de 4h en JUP e intervalos de 16h en BTC. Se cobra del archivo de liquidaciones de cada símbolo.
- **§2.6** Los CSV son append-only y su SHA-256 entra en el `run_id`. Eso motiva el corte temporal del Capítulo 5.

## Capítulo 3 — La idea: spec y pre-registro (antes de correr)

- **§3.1** Toda estrategia publicada tiene una receta exacta en `content/specs.md`; `code/x_spec_check.py` verifica que cada token numérico existe en el fuente citado.
- **§3.2** Pre-registro (G10): spec + grid + gates + **holdout final bloqueado**, con commit hash anterior a la corrida. Cada consulta al holdout se cuenta. Sin pre-registro, el artefacto lleva `pre_registered: false` y recibe el haircut de múltiples pruebas (G7).
- **§3.3** Cadena de prompts maestros: v5.2 (ingeniería de indicadores: ¿la señal informa?) → v6.1 (puente a edge transable) → batería de gates del repo. Un `INFORMATIVE` de indicador **no** es un pase del repo: no tiene `run_id`. [`edge/`]
- **§3.4** Portar un Pine exige: (a) traducir señal y convenciones, (b) paridad/self-check en datos reales con ALL PASS, (c) solo entonces correr por `vrun.py`. Los ports con "cero señales" se tratan como bug. [`AGENTS.md §353`]
- **§3.5** Si el fuente ya es Python, se porta la **señal**, no la estrategia: hay que declarar y medir relleno, empate, gaps, sizing, costes, una-posición-o-no y prioridad. Pruebas *known-answer* en **ambos** sentidos (largo y corto).
- **§3.6** Nuevos adaptadores salen de `code/adapter_template.py`: port → pruebas → registro → corrida → gates → informe con `guard`.

## Capítulo 4 — Los motores (la capa que genera señales y PnL)

- **§4.1** `code/` aloja motores por familia: `cbpack_engine.py`, `cvrmd_backtest.py`, `botstrat_backtest.py`, `mp20_report_ports.py`, `grid_audit.py`, `xrp_neutral_engine.py`, más los packs LLM/DS/Qwen/QS/SMQE/etc. [`code/MAP.md §§1–3`]
- **§4.2** Los motores **hash-locked** no se editan: sus bytes forman parte del `run_id`, y `_engine_lock.json` registra sustituciones (orphaned vs current).
- **§4.3** Los costes se **inyectan por parámetro**, nunca editando el motor: los defaults auditados (p. ej. slip 2,0 bps en `cbpack_engine`) se conservan para paridad por SHA-256.
- **§4.4** `vrun.py` registra **43 adaptadores**; cada uno declara `inputs(tf, symbol)`, `run(paths, params)`, `sources` y, si aplica, `cut_enforced: False`. Añadir engine = añadir una entrada: hashing, render, verify y guard se aplican solos.

## Capítulo 5 — El harness: de corrida a artefacto

- **§5.1** Entrada: `python code/vrun.py run --strategy <s> --tf <tf> --symbol <sym> [--set k=v | --params '{...}'] [--cut-ts ...]`.
- **§5.2** `make_artifact()` resuelve los archivos de entrada del adaptador (o los redirige con `data_dir`, que se excluye de los parámetros del motor pero entra en el `core`). [`vrun.py:4248`]
- **§5.3** Se **sirve** al motor un slice temporal en un directorio temporal con el mismo nombre de archivo base: el hash cubre exactamente los bytes que el motor leyó.
- **§5.4** El motor devuelve `(metrics, provenance, tables)`. Se añaden `engine_sha256`, `engine_version`, `harness_sha256`; un source declarado ausente es error duro (F11), no hash constante.
- **§5.5** `run_id = sha256(canonical_json(core))[:16]`, donde `core = {strategy, params, inputs[[path,sha,bars]], engine_sha256, engine_version, cut_ts}`.
- **§5.6** Se persiste `results/runs/<run_id>.json` con `schema, run_id, created_utc, metrics, tables, core, cmd, inputs, provenance`. **Sin artefacto no hay número.**

## Capítulo 6 — Corte temporal y estabilidad del `run_id` (generación 2)

- **§6.1** Problema: con hash de archivo completo, cada append de datos volvía STALE todo el corpus (1.280 artefactos de una vez).
- **§6.2** Solución (6-nov-2026): `cut_ts="auto"` congela el corte en medianoche UTC del día de creación y hashea **solo los bytes anteriores**: filas `open_ts < cut_ts` (prefijo byte-exacto) y registros de funding `t < cut_ts` (serialización canónica).
- **§6.3** `--cut-ts <ISO>` fija un instante para reproducir una ventana antigua; `--cut-ts full` restaura la comparación legacy. Los artefactos antiguos sin `cut_ts` no se migran.
- **§6.4** Honestidad del corte: un adaptador que resuelve sus propios paths debe declarar `cut_enforced: False`; el artefacto lo registra en vez de fingir protección (N6).
- **§6.5** Un append ya no invalida nada. **STALE** ahora significa edición *dentro* del corte, motor cambiado o parámetros cambiados.

## Capítulo 7 — La ejecución del backtest (convenciones contables)

- **§7.1** Señal sobre barra cerrada → fill al **siguiente open**; salida por señal una barra tarde; stops y targets **intrabar**; en empate, **stop primero**; `flat-by` una barra tarde; filtros de TF superior solo con la última barra cerrada.
- **§7.2** PF y expectancia se definen sobre **retornos porcentuales por trade a tamaño fijo**; el resultado compuesto en moneda se reporta aparte y etiquetado.
- **§7.3** Costes direccionales: **5 bps fee + 0,5 bps slip por lado = 11 bps RT**, medidos en libros vivos (25-oct); el preset 6+5 = 22 bps queda solo como sensibilidad. Nodos delgados usan el máximo entre 11 bps y su RT medido (`results/cost_model_2026-10-25.json`), con `cost_source` y `cost_bp_roundtrip` dentro del artefacto (N9).
- **§7.4** Funding: se cobra **antes** de los stops intrabar (el settlement ocurre al abrir la barra, N11); los libros de pares detectan stop sobre el rango envolvente de las piernas y usan la beta **de entrada** para la fee de salida (N5).
- **§7.5** Libros de pares: dollar-neutral, mitad del equity por pierna, costes y funding en ambas. Fills maker de grid requieren *trade-through* o modelo probabilístico declarado.
- **§7.6** Invariante contable forzada **dentro de cada artefacto**: `equity[-1] − INITIAL == suma(pnl)`. Detecta comisiones cobradas del lado equivocado y falla ruidosamente.
- **§7.7** Un mismo artefacto lleva los resultados a costes del pack, costes de gate, 2× gate, coste cero y (si candidato) coste de breakeven medido por bisección con re-corridas reales.
- **§7.8** Límite declarado: si una barra toca stop y objetivo, el orden real es desconocido; OHLC ≥ 5m no certifica libros maker intra-bar sin fills a 1m o registro forward.

## Capítulo 8 — Las puertas (criba y promoción)

- **§8.1 Criba (v1, suelo).** PF ex-costes > 1,2 · n ≥ 30 · neto > 0 · verde en ≥ 2/3 de años · vecindario estable · walk-forward/OOS. **OOS PF < 1 = KILL**, sin bucles de rescate ni window-picking.
- **§8.2 Promoción (v2, G1–G11).** Batería estadística **medida dentro del artefacto** por `gate2.py` / `_gates_v2.py`, con `policy_hash` propio. [`GATES_AND_RULES.md §1`]
  - **G1** límite inferior bootstrap del 95% de expectancia > 0 bps, PF > 1,2 secundario.
  - **G2** ≥ 100 trades (≥ 30 por símbolo), con N efectivo ajustado por autocorrelación.
  - **G3** split purgado 70/30 **y** 5 folds (≥ 70% de folds puntuables con PF > 1); parámetros congelados.
  - **G4** buckets por mes de salida: ≥ 5 trades, ≥ 6 buckets, ≥ 60% verdes, peor ≥ −15% del capital inicial.
  - **G5** direccionales baten buy&hold; neutrales, alfa ajustada por beta con t > 2.
  - **G6** resultado > 0 tras quitar el top 5% de trades, el mejor mes y la mejor semana ISO.
  - **G7** deflated Sharpe / PBO-CSCV / White-RC / BH-FDR, con el trial ledger `results/_trial_ledger.json`.
  - **G8** PF > 1 al doble de coste **y** coste de breakeven ≥ 2× el coste de gate.
  - **G9** P95 del maxDD bootstrap ≤ 35% sobre mark-to-market; falla cerrado sin leverage declarado o sin MAE; sin trade que alcance la distancia de liquidación.
  - **G10** pre-registro con commit hash y holdout bloqueado.
  - **G11** si win rate ≥ 75%, debe superar por ≥ 5 pp la win-rate de breakeven `1/(1+payoff)`.
- **§8.3 Aplicación.** Desde el 19-nov, la batería v2 es **compuerta de promoción**, no consejo: `bt.py` filtra cada superviviente con `vrun.compute_gates_v2()` y **falla cerrado** si no hay `gates_v2` ni `trades_v2` (F1). Un bloque guardado es **caché**, no certificado: con `trades_v2` se recalcula y un `policy_hash` ajeno se rechaza (N8).
- **§8.4 Fail-closed.** N-A falla, PF nulo (libro sin perdedoras) falla, estimadores de cola con < 500 réplicas fallan (N3), claves de concentración ambiguas se rechazan en vez de adivinarse (N2).
- **§8.5 Calibración.** La batería misma se mide con libros nulos de entrada aleatoria sobre precios reales: tasa de falsos positivos y curva de potencia. [`results/gate_calibration_report.md`] Potencia conjunta v2: 0,095 a n=300 con filo de +20 bps — es la potencia honesta del detector.
- **§8.6 Anti-manipulación.** `results/runs/_CHAIN.jsonl` encadena los bytes de cada artefacto (hash-chain sidecar-first) y `results/_trial_ledger.jsonl` encadena los ensayos.

## Capítulo 9 — El orquestador: de idea a veredicto

- **§9.1 Camino ONE (el estándar).** `python code/bt.py one --strategy <s> --tf <tf> --symbol <sym> [--set k=v]` → un artefacto, una batería idéntica para todos, un veredicto. Sin contexto de hermanos. El reporte cae en `results/bt_one/` y debe pasar `guard --strict`.
- **§9.2 Batería estándar de ONE:** `pf`, `n`, `net`, `thirds ≥ 2/3`, `oos_pf`, `oos_net`, `conc`, `g6conc`, `boot_ci`, `v2`. Cada gate lee el artefacto propio; N-A = FAIL.
- **§9.3 Camino CAMPAÑA.** `python code/bt.py --plan results/bt_plans/<name>.json [--workers N] [--dry-run] [--from-stage ...]`. `bt.py` es un **orquestador delgado**: no reimplementa ningún gate ni inventa parámetros.
- **§9.4 Etapas** (`STAGES = screen, wf, neighborhood, stats`), cada una imprime duración y supervivientes y **se detiene anticipadamente** si se vacía:
  1. **screen** — gates baratos sobre todos los jobs;
  2. **wf** — walk-forward declarado, solo supervivientes;
  3. **neighborhood** — sweeps de parámetros, solo supervivientes; la regla es la **conjunción** plan + `POLICY` (`nb_pass_frac` 0,70 / `nb_pf_ratio_min` 0,75);
  4. **stats** — scorecard institucional (Sharpe, Sortino, Calmar, Ljung-Box, bootstrap, margen/liquidación) en consola y sidecar, **nunca citado** en el informe;
  5. **report** — Markdown con `run_id`s y `vrun guard --report --strict`.
- **§9.5 Formato del plan.** Jobs independientes con `label, role, needs, strategy, tf, symbol, set/param/values`; reglas `[alias_1|alias_2, op, valor]`. La primera alias presente gana; si faltan todas, la regla **falla** (ausencia nunca es pase).

## Capítulo 10 — Verificación y publicación

- **§10.1** `render <run_id>` → los números salen **solo del artefacto**.
- **§10.2** `verify <run_id>` → re-corre y exige reproducción bit a bit. Códigos: **0 OK · 2 REFUSED** (manipulado/no reproducible, no publicar) · **3 STALE** (bytes de datos cambiados dentro del corte, re-correr) · **4 ORPHANED** (motor borrado; `pverify --skip-orphaned`).
- **§10.3** `guard --report <archivo> [--strict]` → extrae todos los números con aspecto de métrica y **REFUSA** si alguno no está en los artefactos citados; `--strict` exige además alineación de símbolo y TF.
- **§10.4** `stats`, `stale`, `neighborhood`, `matrix`/`pmatrix`, `pverify`, `show` → scorecard, auditoría de obsolescencia, estabilidad, corridas masivas en paralelo.
- **§10.5** Obligación del agente antes de publicar: correr `vrun.py`, renderizar desde artefacto, citar `run_id` y ruta junto a **cada tabla**, verificar y hacer `guard` del archivo. Escenarios sintéticos se etiquetan y **nunca** llevan `run_id`.

## Capítulo 11 — Registro, ranking e informes

- **§11.1** `strategy_registry.py` produce `results/registry/strategies.jsonl` (una fila por estrategia medida) y vistas por par/TF/familia.
- **§11.2** Builders (`_*_build_report.py`, `_*_assemble_report.py`) **re-renderizan desde artefactos**; nunca tienen números escritos en el código. `_assert_report_totals.py` reconcilia los recuentos.
- **§11.3** `results/REPORTS.md` es el índice con estado `guard` por informe: solo los **OK** son citables; un REFUSED se lee como narrativa, no como evidencia.
- **§11.4** Catálogos de investigación (`TOP100_ESTRATEGIAS.md`, `TOP_OOS_ROBUST.md`, `CANDIDATES_V2_VALIDATION.md`) son **ranking relativo / priorización**, no veredictos de supervivencia.
- **§11.5** Estado medido (8-nov): 5.342 artefactos, 1.721 estrategias en el registro, la gran mayoría KILLED/REJECTED. Un CANDIDATE es sobreviviente de criba, nunca alfa probada.

## Capítulo 12 — El puente al forward (fuera del backtest)

- **§12.1** `recorder/` (Track-R) graba order-flow en vivo: bookTicker, depth, liquidaciones. `recorder_replay.py` audita la cinta.
- **§12.2** Lección que originó la regla de fills: la convención same-bar de 15m fabricaba covers; un grid medía **PF 1,30** y al resolver toques en orden temporal real de 1m daba **0,93**. De ahí el adaptador `bookreplay` sobre aggTrades oficiales. Ver `results/bookreplay_report.md` (run_ids `ce46399b5b500a43` y `ecf93a9ee8475a93`).
- **§12.3** Los libros paper del VPS (`~/paper`, `~/mp18`, `~/neutral-paper`) fueron **retirados y borrados el 16-nov-2026**; quedan archivados en `backups/vps_retired_paper_mp18_*.tar.gz`. `RUNBOOK.md §3` es histórico, **no operativo**.
- **§12.4** Veredicto de cierre: el backtest es un filtro de淘汰; el árbitro de un edge es el forward, y hoy **ninguna estrategia del repo está validada para operar**.

---

## Apéndice A — Comandos, en orden de uso

```powershell
# 1. datos
python code/cvrmd_fetch_1m.py --status
python code/datacheck_klines.py

# 2. una corrida, un artefacto
python code/vrun.py run --strategy <s> --tf 1h --symbol BTCUSDT --set k=v

# 3. números, solo desde el artefacto
python code/vrun.py render <run_id>
python code/vrun.py verify <run_id>
python code/vrun.py stats  <run_id>

# 4. veredicto aislado o campaña
python code/bt.py one --strategy <s> --tf 1h --symbol BTCUSDT
python code/bt.py --plan results/bt_plans/<name>.json --workers 4

# 5. publicación
python code/vrun.py guard --report results/<informe>.md --strict
```

## Apéndice B — Qué es canónico hoy

| Vigente | Obsoleto / no operativo |
|---|---|
| `vrun.py` + `bt.py` + gates v2 G1–G11 | Criba v1 sola como veredicto |
| `cut_ts` generación 2 (6-nov) | Hash de archivo completo |
| Coste 11 bps RT + per-symbol medido | Preset 6+5 = 22 bps como gate |
| `GATES_AND_RULES.md` v2.1 + audit-fix 19-nov | Gates v1 sin recalibrar |
| `results/REPORTS.md` con guard OK | Informes REFUSED (solo narrativa) |
| `recorder/` vivo | Paper bots del VPS (retirados 16-nov) |

## Apéndice C — Trampas que el roadmap te ahorra

1. Editar un motor hash-locked cambia todos sus `run_id` y convierte sus artefactos en REFUSED.
2. Un stop y un target en la misma barra: orden real desconocido; convención "stop primero" es supuesto declarado, no verdad.
3. PF con PnL sin comisiones pero equity con comisiones puede dar PF > 1 y pérdida real: ex-coste es obligatorio.
4. Win rate alto con payoff negativo es fragilidad (G11), no calidad.
5. `gates_v2` almacenado es caché: con `trades_v2` se recalcula y el veredicto guardado puede ser rechazado.
6. Un número sin `run_id` se trata como fabricado hasta prueba en contrario.
