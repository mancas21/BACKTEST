# Forward paper — libro local XRPUSDT

**Estado: activo desde 2026-11-29.** PAPER ONLY: sin claves, sin órdenes, sin VPS.
La única fuente es Binance REST público, a través de `code/neutral_paper_1m.py`
(engine 1m auditado, `_neutral_1m_audit.py` 12/12 PASS).

## Por qué estaba parado

El 16-nov-2026 se borraron los libros del VPS (`~/paper`, `~/mp18`,
`~/neutral-paper`): el inventario decía que seguían vivos cuando ya no existían
(`AGENTS.md:96-128`, tombstone). Eso eliminó el **árbitro** del lab: sin forward,
ningún resultado es evidencia de un edge operable (`README.md:102-103`).
Esto **no** revierte ningún backtest; `cvrmd` como adapter sigue intacto.

## Qué se revivió

- `code/forward_once.py` — fija `XRP_BOT_HOME`, `XRP_BOT_DATA`, `NEUTRAL_SYMBOL`
  y llama al runner auditado: `--init` **una sola vez**, `--once` por ciclo.
- `forward/run_forward.cmd` + tarea programada `BacktestSystem_ForwardHourly`.
- `forward/XRPUSDT/` — libro aislado: `xrp_paper_bot_day0.json` (congelado),
  `xrp_paper_bot_status_1m.json`, `xrp_paper_bot_events_1m.csv` (append-only),
  `forward_1m_tape.csv` (solo ventana forward), `runs/<run_id>.json`.

## Arreglo crítico (F05)

El runner pasaba al engine una cinta 1m con **toda la historia**. Eso cambiaba
fills anteriores al día 0: el engine pasaba de 2.568.593 a 2.990 al re-escalar a
25 USDT y el status mostraba **−99,88 % en el primer ciclo**. Era el salto de
bootstrap disfrazado de forward, exactamente lo que `paper_forward.py` advierte.
Ahora la cinta se **filtra a `ts >= day0.last_bar + 15m`** antes de servirse:
`day0_replay_matches=true`, `tape_isolated=true`, P&L forward 0,00 al iniciar.

## Reglas del árbitro

- **Day 0 se escribe una vez.** `forward_once.py` nunca lo recalcula: existe →
  usa `--once`; no existe → `--init`. Si se pierde, el libro empieza de cero y
  se documenta, nunca se reconstruye un baseline "acomodaticio".
- **Cobertura 1m.** `one_m.forward_coverage_ok` debe ser `true` para citar el
  resultado como 1m. Con `false`, el número no es 1m (ver `RUNBOOK.md:91-94`).
- **Kill:** `forward_pf < 1.0` con `n >= 30` lots cerrados tras el día 0
  (`neutral_paper_1m.py:663-673`). Antes de eso, `sample accumulating`.
- **Salud:** un status que envejece significa que el ciclo murió
  (`RUNBOOK.md:100-101`). Revisar `forward/forward_once.log` y el `updated_utc`.
- **Sin capital** hasta 30–60 días de forward válido (`paper_status_check.md:56`).

## Uso

```powershell
python code\forward_once.py            # init si hace falta + un ciclo
python code\forward_once.py --status   # estado del libro
```

**No ejecutar** `code/deploy_xrp_live_bot.sh` ni `--arm-live`: son la vía a
claves live y están fuera de este track.
