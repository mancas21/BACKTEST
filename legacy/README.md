# legacy/ — material de backtest migrado desde `trading-engines`

Migrado el **2026-12-03** desde `mancas21/trading-engines`. Últimos commits que
tocaban estos paths en el repo original: `40a4cba` (campaña 100), `9f4e1b9` (HMA) y
`fb88e6e` (taker flow). La historia se importó con `git-filter-repo` + subtree merge
(SHAs reescritos); para leerla usar el path original sobre la rama importada:

```
git log --oneline 8deb5d4 -- backtest_prompts100/btlib.py
git log --oneline 8deb5d4 -- meanrev_test.py
```

Este material **no es código de producción**: son campañas de investigación cerradas.

| Ruta | Qué es |
|---|---|
| `backtest_prompts100/` | Campaña de 100 prompts/estrategias (oct-2026): `run_all.py`, `btlib.py`, `strategies.py`, `results_100.csv/pkl`, 12 charts, `REPORT.md`, `TOP10_ESTRATEGIAS.md` |
| `scanner-engine/hma_backtest_all_pairs.py` | Backtest HMA one-off, todos los pares |
| `scanner-engine/hma_backtest_is_oos.py` | Backtest HMA IS/OOS |
| `meanrev_test.py` | Test de mean-reversion sobre flujo taker |
| `taker_edge_test.py` | Test de edge del taker flow de Binance |

## Datos

`backtest_prompts100/data/` **no se versiona** (CSV + caché feather, ~91 MB). Se
regenera con:

```
python backtest_prompts100/fetch_missing.py
```

que lee de `data/` de este repo y completa por API pública de Binance.

## Por qué está aquí

El repo live (`trading-engines`) conserva solo el puente de lectura
(`scanner-engine/backtest_link.py` + `backtest_verify.py`) y la documentación del
enlace. Todo lo que ejecuta backtests vive aquí.
