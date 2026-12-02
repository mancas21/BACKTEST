# QUANTPACK v3

100 rewritten crypto-perp strategies for `mancas21/backtest` + the code to run, test and pre-register them.

* `STRATEGY_PACK_V3.md` - the spec: status, design changes, execution contract, math/statistics, 28 template cards, 100 strategy cards, old->new mapping (all 100 old ranks covered), protocol, limitations.
* `strategies.json` - machine-readable registry (parameters, grids, filters, exits, sizing, design arithmetic, replaces).
* `registry.py templates.py engine.py stats.py core.py run.py` - the implementation. `synth.py selftest.py` - synthetic verification.
* `PREREG.json` - pre-registration template: commit before any real-data run.
* `data/legacy_top100.json` - the 100 legacy rows (label/market/run_id) used for the mapping.

Nothing here has been run on real data. All self-test output is synthetic (`SYN-` run ids) and is not a performance claim.

```bash
pip install numpy pandas scipy
python selftest.py --quick
python run.py list
python run.py run A02 --data-dir /path/to/backtest/data --until 2025-10-01 --grid
python build_docs.py
```
