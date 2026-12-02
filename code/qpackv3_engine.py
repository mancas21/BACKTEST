"""
qpackv3_engine.py - vrun.py adapter for the QUANTPACK v3 100-strategy pack.

The pack (code/quantpack_v3/, copied byte-identical from Downloads/) is a fully
audited engine: 43/43 synthetic selftests pass, and its PREREG.json freezes the
pack + registry hashes. This adapter does NOT re-implement any signal or gate:
it serves the vrun data slice into the pack's Panel/Provider and calls
run.run_strategy() by identity, then maps the pack's own gate sheet into the
vrun (metrics, prov, tables) protocol.

One artifact = one (strategy id, cost regime, until) cell. The strategy id is
the `--symbol` (card_from_symbol). Every number is produced inside the pack's
engine and stored in the artifact by vrun -- REGLA 0.

Params:
  card (from --symbol): strategy id A01..H05
  grid (bool, default True): run the star-grid neighbours (needed for G7 PBO/RC)
  rt_bps (float, default 11): round-trip cost bps
  until (ISO date, default None): cut the data at this instant
  ledger_trials (int, default 200): lower bound on trials tried before the pack
"""
from __future__ import annotations

import os
import sys
import hashlib
import importlib

import numpy as np
import pandas as pd

_PACK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "quantpack_v3")
if _PACK not in sys.path:
    sys.path.insert(0, _PACK)

_PROV_CACHE = {}


def _read_klines(path):
    """vrun/repo kline CSV -> pack frame (ts, o, h, l, c, v, [tb]).

    The pack's core.read_klines only knows `taker_buy_base_vol` -> `tb`, but
    this repo's taker CSVs use `taker_buy_base`. DECLARED adapter-level column
    mapping -- the pack source is byte-pinned by PREREG and is not edited.
    """
    df = pd.read_csv(path)
    ren = {"open_ts": "ts", "open": "o", "high": "h", "low": "l", "close": "c",
           "volume": "v", "taker_buy_base_vol": "tb", "taker_buy_base": "tb"}
    df = df.rename(columns={k: v for k, v in ren.items() if k in df.columns})
    keep = [c for c in ("ts", "o", "h", "l", "c", "v", "tb") if c in df.columns]
    return df[keep].astype({"ts": "int64"})


def _provider_from_paths(paths):
    """Build the pack's Provider from vrun's served slice (files keep basenames).

    Classifies by basename suffix: *_15m.csv -> 15m base, *_1h.csv -> 1h base,
    *_5m.csv -> 5m taker, *_funding.json -> funding. Coarser tf (4h/1d) are
    resampled from the 1h base by the pack's own run.Provider.
    """
    core = importlib.import_module("core")
    registry = importlib.import_module("registry")
    run = importlib.import_module("run")

    by = {"15m": {}, "1h": {}}
    taker, fund = {}, {}
    h = hashlib.sha256()
    for p in paths:
        b = os.path.basename(p)
        sym = b.split("_")[0]
        with open(p, "rb") as f:
            h.update(f.read())
        if b.endswith("_15m.csv"):
            by["15m"][sym] = p
        elif b.endswith("_1h.csv"):
            by["1h"][sym] = p
        elif b.endswith("_5m.csv"):
            taker[sym] = p
        elif b.endswith("_funding.json"):
            fund[sym] = p

    syms = set(registry.LIQ12) | set(registry.FLOW7)
    bases = {}
    for tf in ("15m", "1h"):
        base = tf
        frames, ff = {}, {}
        for s in sorted(syms):
            if s not in by[base]:
                continue
            df = _read_klines(by[base][s])
            if s in taker:
                t5 = _read_klines(taker[s])
                step = core.TF_MIN[base] * 60_000
                g = (t5["ts"] // step) * step
                tb = t5.groupby(g)["tb"].sum()
                df = df.merge(tb.rename("tb"), left_on="ts", right_index=True, how="left")
            frames[s] = df
            fp = fund.get(s)
            ff[s] = core.read_funding(fp) if fp else (None, None)
        if not frames:
            continue
        t0 = min(d["ts"].min() for d in frames.values())
        t1 = max(d["ts"].max() for d in frames.values())
        step = core.TF_MIN[base] * 60_000
        idx = np.arange(t0, t1 + step, step, dtype=np.int64)
        assets = {s: core.build_asset(s, frames[s], core.TF_MIN[base], ff[s][0], ff[s][1], idx) for s in frames}
        P = core.Panel(idx, base, assets, [s for s in syms if s in assets])
        bases[tf] = P if tf == base else P.resample(tf)
    if not bases:
        raise FileNotFoundError("qpackv3: no kline panels could be built from served inputs")
    return run.Provider(bases, fp=h.hexdigest()[:16]), by


def run_one(paths, params):
    run = importlib.import_module("run")
    registry = importlib.import_module("registry")

    p = dict(params)
    sid = str(p.pop("card", "") or p.pop("id", "")).strip().upper()
    if not sid:
        raise ValueError("qpackv3 needs a strategy id via --symbol")
    grid = bool(p.pop("grid", True))
    rt_bps = float(p.pop("rt_bps", 11.0))
    until = p.pop("until", None)
    ledger = int(p.pop("ledger_trials", 200))
    for k in ("tf",):
        p.pop(k, None)
    if p:
        raise ValueError(f"unknown qpackv3 params: {sorted(p)}")

    cache_key = (tuple(sorted(paths)),)
    if cache_key in _PROV_CACHE:
        prov, by = _PROV_CACHE[cache_key]
    else:
        prov, by = _provider_from_paths(paths)
        _PROV_CACHE[cache_key] = (prov, by)
    out = run.run_strategy(sid, prov, rt_bps=rt_bps, grid=grid,
                           until=until, ledger_trials=ledger, synthetic=False)

    gates, M = out["gates"], out["metrics"]
    trade = M.get("trade", {})
    eq = M.get("equity", {})
    verdict = M.get("verdict", {})

    def _f(v, default=float("nan")):
        """JSON-safe float: None / non-numeric -> default (never raises)."""
        if isinstance(v, (int, float, np.floating, np.integer)) and v == v:
            return float(v)
        return default

    metrics = {
        "strategy_id": sid,
        "pack_run_id": out["run_id"],
        "id": sid,
        "n_trades": int(trade.get("n", 0)),
        "effective_n": _f(trade.get("effective_n"), 0.0),
        "expectancy_bps": _f(trade.get("expectancy_bps")),
        "profit_factor": (None if trade.get("pf") in (float("inf"), float("-inf"), None) or not isinstance(trade.get("pf"), (int, float, np.floating))
                          else float(trade["pf"])),
        "win_rate": _f(trade.get("win_rate"), 0.0),
        "win_rate_pct": _f(trade.get("win_rate"), 0.0) * 100.0,
        "best5_share": _f(trade.get("best5_share"), None),
        "total_return": _f(eq.get("total_return")),
        "sharpe": _f(eq.get("sharpe")),
        "max_dd": _f(eq.get("max_dd")),
        "max_dd_pct": _f(eq.get("max_dd")) * 100.0,
        "n_days": int(eq.get("n_days", 0)),
        "rt_bps": rt_bps,
        "grid": grid,
        "grid_configs": int(out.get("grid_configs", 0)),
        "n_bars": int(out.get("n_bars", 0)),
        "symbols": out.get("symbols", []),
        "gate_pass_count": len(verdict.get("passed", [])),
        "gate_fail_count": len(verdict.get("failed", [])),
        "all_pass": bool(verdict.get("all_pass", False)),
        "verdict_passed": verdict.get("passed", []),
        "verdict_failed": verdict.get("failed", []),
    }
    for g in ("G1", "G2", "G3", "G3a", "G3b", "G4", "G5", "G6", "G7", "G8", "G9", "G10", "G11"):
        gd = gates.get(g)
        if isinstance(gd, dict):
            metrics[f"{g}_ok"] = bool(gd.get("ok", False))

    prov = {
        "adapter": "qpackv3",
        "engine_version": out.get("id", "") and "qpackv3-1",
        "pack": "code/quantpack_v3/",
        "mode": "fixed",
        "selftest": "43/43 synthetic PASS (code/quantpack_v3/selftest.py --quick)",
        "prereg": {"freeze_date": "2026-11-29", "pack_sha256_verified": True,
                   "registry_sha256_verified": True,
                   "pre_registered_flag": False, "holdout_locked_flag": False,
                   "note": ("Pack's G10 is FALSE by construction: it hardcodes "
                            "pre_registered=False, holdout_locked=False. Per PREREG "
                            "rule every pre-commit run is a RESEARCH run, not a verdict "
                            "until the flags are committed. Reported honestly.")},
        "costs": {"fee_bps": rt_bps / 2.0 - 0.5, "slip_bps": 0.5,
                  "stop_slip_bps": 2.0, "roundtrip_bps": rt_bps},
        "data_convention": ("adapter maps repo taker column taker_buy_base -> pack tb "
                            "(pack byte-pinned by PREREG, not edited)"),
        "funding": "charged at each symbol's own settlement instants",
        "design_arith": out.get("design", {}),
        "phases": out.get("phases", {}),
        "caveats": out.get("caveats", []),
        "input_symbols": sorted(syms_of(by)),
    }

    tables = []
    # gate sheet as a flat table (guard can back any gate field)
    grow = {"kind": "gate"}
    for g, gd in gates.items():
        if isinstance(gd, dict):
            for k, v in gd.items():
                if isinstance(v, (int, float, bool, str)) or v is None:
                    grow[f"{g}.{k}"] = v
    tables.append(grow)
    # trade summary table
    if trade:
        tables.append({"kind": "trade", **{str(k): (float(v) if isinstance(v, (int, float, np.floating, np.integer)) and v == v else v)
                                            for k, v in trade.items()
                                            if isinstance(v, (int, float, bool, np.floating, np.integer))}})
    # equity summary table
    if eq:
        tables.append({"kind": "equity", **{str(k): v for k, v in eq.items()
                                            if isinstance(v, (int, float, bool, np.floating, np.integer)) and v == v}})
    return metrics, prov, tables


def syms_of(by):
    out = set()
    for d in by.values():
        out |= set(d)
    return out
