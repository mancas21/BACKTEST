#!/usr/bin/env python
"""Harness runner for the attached Klinger + Double EMA Python strategy.

Signal AND execution are imported BY IDENTITY from `code/klinger_source.py`,
a byte-identical copy of the attachment (sha bound into every run_id). The
harness only sets the source's own Params cost fields, injects real funding
as the source's own `df["funding"]` column at settlement bars, and wraps the
result in an artifact with the repo gates. See results/klinger_pre_registration.md.

Audit: code/_klinger_audit.py (source selftest + parity/identity proven first).
"""
from __future__ import annotations

import json
import os

import numpy as np
import pandas as pd

import klinger_source as S

SOURCE_SHA = "ef1d8894e853054369edf0d1d41b0b2db855943431cce99314b5966a9c826ffe"


def load(path):
    """Repo CSVs use `open_ts`; the source's loader expects `timestamp`.
    Only the column NAME is adapted — every value and indicator rule is the
    source's own (its load_ohlcv logic is reproduced verbatim after rename)."""
    d = pd.read_csv(path)
    d.columns = [str(c).strip().lower() for c in d.columns]
    if "open_ts" in d.columns and "timestamp" not in d.columns:
        d = d.rename(columns={"open_ts": "timestamp"})
    tcol = next((c for c in ("timestamp", "open_time", "time", "datetime", "date")
                 if c in d.columns), None)
    t = d[tcol]
    t = pd.to_datetime(t, unit="ms" if pd.api.types.is_numeric_dtype(t) and
                       t.max() > 1e11 else "s") if pd.api.types.is_numeric_dtype(t) \
        else pd.to_datetime(t)
    d = d.set_index(t).drop(columns=[tcol])
    need = ["open", "high", "low", "close", "volume"]
    d = d[~d.index.duplicated()].sort_index()
    return d[need].astype(float).dropna(subset=need)
REPO = (5.0, 0.5)
AUTHOR = (5.0, 1.0)
ZERO = (0.0, 0.0)


def with_funding(df, path):
    d = df.copy()
    d["funding"] = 0.0
    if not path or not os.path.exists(path):
        return d
    recs = json.load(open(path, encoding="utf-8"))
    ns = d.index.as_unit("ns").to_numpy(np.int64)
    for r in recs:
        t = int(r["t"]) * 1_000_000
        i = int(np.searchsorted(ns, t, side="right") - 1)
        if 0 <= i < len(d):
            d.iloc[i, d.columns.get_loc("funding")] += float(r["r"])
    return d


def run_case(df, p):
    sig = S.generate_signals(df, p)
    res = S.backtest(df, sig, p)
    return sig, res


def summarize(df, res, p):
    tr = res.trades
    eq = res.equity.to_numpy(float)
    n = len(tr)
    pos = tr.loc[tr.ret > 0, "ret"].to_numpy(float)
    neg = -tr.loc[tr.ret <= 0, "ret"].to_numpy(float)
    r = tr.ret.to_numpy(float)
    q = S._boot_lb(r, B=2000) if n else float("nan")
    split = int(len(df) * 0.7)
    cut = df.index[split]
    te = tr[tr.entry_time >= cut] if n else tr
    bh = float(df["close"].iloc[-1] / df["close"].iloc[0] - 1.0) * 100.0
    top5 = np.sort(pos)[::-1][:5]
    return dict(n_trades=n, net_pct=round(float((eq[-1] - 1.0) * 100), 4),
                profit_factor=round(float(pos.sum() / neg.sum()), 6)
                if neg.sum() > 0 else (None if pos.sum() <= 0 else float("inf")),
                max_dd_pct=round(float((eq / np.maximum.accumulate(eq) - 1).min() * 100), 4),
                win_pct=round(float(n and (r > 0).mean() * 100), 3) if n else None,
                expectancy_bps=round(float(r.mean() * 1e4), 4) if n else None,
                boot_exp_lb=round(float(q * 1e4), 4) if n else None,
                test_n=int(len(te)),
                test_net_pct=round(float((np.prod(1.0 + te.ret.to_numpy(float)) - 1) * 100), 4)
                if len(te) else 0.0,
                conc_top5_share_pct=round(float(top5.sum() / pos.sum() * 100), 4)
                if pos.sum() > 0 else None,
                bh_return_pct=round(bh, 4),
                exposure_pct=round(float((res.pos.to_numpy(int) != 0).mean() * 100), 3),
                warmup=p.warmup, bars=int(len(df)))


def run_one(paths, params):
    tf = str(params["tf"])
    if tf != "1h":
        raise RuntimeError(f"Klinger strategy declares 1h, got {tf!r}")
    costs = str(params.get("costs", "repo")).lower()
    if costs not in ("repo", "author", "zero"):
        raise ValueError(f"unknown costs {costs!r}")
    use_funding = bool(params.get("funding", True))
    sym = str(params.get("symbol") or os.path.basename(paths[0]).split("_")[0])
    p = S.Params()
    fee, slip = {"repo": REPO, "author": AUTHOR, "zero": ZERO}[costs]
    p.fee_bps, p.slip_bps = fee, slip
    raw = load(paths[0])
    fp = paths[1] if len(paths) > 1 and str(paths[1]).endswith(".json") else None
    df = with_funding(raw, fp if use_funding else None)
    sig, res = run_case(df, p)
    m = summarize(df, res, p)
    # in-artifact controls on identical signals
    plain = raw.copy()
    for key, (ff, ss) in (("author", AUTHOR), ("zero", ZERO)):
        q = S.Params()
        q.fee_bps, q.slip_bps = ff, ss
        _, rr = run_case(plain, q)
        m[f"net_{key}_pct"] = summarize(plain, rr, q)["net_pct"]
    m.update(dict(strategy="klinger", symbol=sym, timeframe="1h", costs=costs,
                  fee_bps_per_side=fee, slippage_bps_per_side=slip,
                  cost_bp_roundtrip=2 * (fee + slip),
                  funding_charged=bool(use_funding and fp),
                  source_sha256=SOURCE_SHA,
                  window_start_utc=str(df.index[0]), window_end_utc=str(df.index[-1])))
    gates = dict(n=m["n_trades"] >= 100,
                 pf=m["profit_factor"] is not None and m["profit_factor"] > 1.2,
                 net=m["net_pct"] > 0,
                 oos=m["test_net_pct"] > 0,
                 boot=m["boot_exp_lb"] is not None and m["boot_exp_lb"] > 0,
                 conc=m["conc_top5_share_pct"] is not None and
                 m["conc_top5_share_pct"] < 100,
                 bh=m["net_pct"] > m["bh_return_pct"])
    m["gates"] = gates
    m["gate_pass"] = all(gates.values()) and m["n_trades"] >= 100
    prov = dict(adapter="klinger", engine_version="klinger-1",
                source_sha256=SOURCE_SHA, source_file="klinger_source.py",
                signal="imported by identity from the attachment")
    tables = []
    for _, r in res.trades.iterrows():
        tables.append({k: (str(v) if k.endswith("_time") or k == "side" else v)
                       for k, v in r.to_dict().items()})
    return m, prov, tables


if __name__ == "__main__":
    print("klinger: run via vrun.py / code/_klinger_audit.py")
