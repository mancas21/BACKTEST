#!/usr/bin/env python3
"""calibrate_stop_slip.py -- replace the POLICY placeholder `slip_stop_mult`.

`_gates_v2.POLICY["slip_stop_mult"] = 3.0` is marked PLACEHOLDER. It multiplies
base slippage on stop exits in `size_aware_cost_ret` / `cost_bps`. The right
quantity is the adverse gap a stop suffers in a stress window, expressed in
units of the NORMAL quoted half-spread.

PROXY, declared honestly: the live tape only covers 2026-10 -> 2026-11, so it
cannot price the 2021/2022/2025 cascades from quotes. This script uses public
1h klines: a stop resting at the previous bar's extreme fills at the NEXT OPEN,
so `gap_bps = (prev_extreme - open) / prev_extreme * 1e4` when the open gaps
through it. That measures GAP risk, not queue position or depth impact; the
result is a floor for the multiplier, not a full microstructure estimate.

Stress windows (declared in GATES_AND_RULES.md + STRATEGY_GENERATOR_PROMPT_v2
audit F5): May 2021, the 2022 exchange collapse, 2025-10-10/11 cascade, plus
each symbol's own worst 48h in the available history.

Usage: python code/calibrate_stop_slip.py
Writes: results/stop_slip_calibration_2026-11-29.json
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
K1H = ROOT / "data" / "binance_klines_1h"
K1M = ROOT / "data" / "binance_klines_1m"
COST = ROOT / "results" / "cost_model_recorder_2026-11-29.json"
BASE_SLIP_BPS = 0.5  # vrun default; the multiplier scales THIS, not the quote
OUT = ROOT / "results" / "stop_slip_calibration_2026-11-29.json"

SYMBOLS = ["BTCUSDT", "ETHUSDT", "SOLUSDT", "XRPUSDT", "SUIUSDT", "HYPEUSDT"]
WINDOWS = {
    "may2021": ("2021-05-01", "2021-06-01"),
    "collapse2022": ("2022-05-01", "2022-07-01"),
    "cascade2025": ("2025-10-09", "2025-10-13"),
}


def load(sym: str) -> pd.DataFrame:
    p = K1H / f"{sym}_1h.csv"
    if not p.exists():
        return pd.DataFrame()
    df = pd.read_csv(p)
    if not {"open_ts", "open", "high", "low", "close"}.issubset(df.columns):
        return pd.DataFrame()
    df["ts"] = pd.to_datetime(df["open_ts"], unit="ms", utc=True)
    return df.sort_values("ts").reset_index(drop=True)


def load_1m_windows(sym: str, ranges: list[tuple[str, str]]) -> pd.DataFrame:
    """Chunked read of the 1m archive, keeping only the declared windows.

    The 1m vault starts 2023-01-01, so 2021/2022 gaps can only be measured on
    1h bars; everything from 2023 (cascade 2025 + each symbol's worst 48h) is
    resolved at 1m, which is much closer to an actual stop fill.
    """
    p = K1M / f"{sym}_1m.csv"
    if not p.exists() or not ranges:
        return pd.DataFrame()
    bounds = [(pd.Timestamp(a, tz="UTC").value // 1_000_000,
               pd.Timestamp(b, tz="UTC").value // 1_000_000) for a, b in ranges]
    keep = []
    for chunk in pd.read_csv(p, usecols=["open_ts", "open", "high", "low"],
                             chunksize=500_000):
        t = chunk["open_ts"].to_numpy(np.int64)
        m = np.zeros(len(t), bool)
        for lo, hi in bounds:
            m |= (t >= lo) & (t < hi)
        if m.any():
            keep.append(chunk[m])
    if not keep:
        return pd.DataFrame()
    d = pd.concat(keep, ignore_index=True).sort_values("open_ts").reset_index(drop=True)
    d["ts"] = pd.to_datetime(d["open_ts"], unit="ms", utc=True)
    return d


def gaps(df: pd.DataFrame, lo: str | None = None, hi: str | None = None,
         mode: str = "adverse") -> np.ndarray:
    """Adverse excursion past the previous bar's extreme (stop level), both sides.

    `gap`: only when the NEXT OPEN gaps through the stop (rare, but the closest
    thing to a real stop fill). `adverse`: the worst price reached inside the
    bar once the stop was touched — a conservative upper bound with a real
    sample size. The calibration uses `adverse` and reports `gap` separately.
    """
    d = df
    if lo:
        d = d[d["ts"] >= pd.Timestamp(lo, tz="UTC")]
    if hi:
        d = d[d["ts"] < pd.Timestamp(hi, tz="UTC")]
    if len(d) < 5:
        return np.array([])
    prev_low = d["low"].shift(1).to_numpy(float)
    prev_high = d["high"].shift(1).to_numpy(float)
    if mode == "gap":
        op = d["open"].to_numpy(float)
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.maximum(np.where(op < prev_low, (prev_low - op) / prev_low * 1e4, 0.0),
                           np.where(op > prev_high, (op - prev_high) / prev_high * 1e4, 0.0))
    else:
        low, high = d["low"].to_numpy(float), d["high"].to_numpy(float)
        with np.errstate(divide="ignore", invalid="ignore"):
            g = np.maximum(np.where(low < prev_low, (prev_low - low) / prev_low * 1e4, 0.0),
                           np.where(high > prev_high, (high - prev_high) / prev_high * 1e4, 0.0))
    return g[np.isfinite(g) & (g > 0)]


def main() -> int:
    out = {
        "schema": "stop-slip-calibration/2",
        "built_utc": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "method": ("stop resting at the previous bar's extreme, filled at the next "
                   "open when price gaps through it; 1m bars from 2023 (2025 cascade "
                   "and each symbol's worst 48h), 1h bars for 2021/2022. The "
                   "multiplier scales base_slip_bps (0.5), NOT the quote spread."),
        "limitations": ["1m vault starts 2023-01-01: 2021/2022 only at 1h",
                        "gap proxy, not queue position, depth or market impact",
                        "no live tape in the stress windows; baseline slip is the "
                        "repo default 0.5 bps/side"],
        "denominator_bps": BASE_SLIP_BPS,
        "windows": WINDOWS,
        "symbols": {},
    }
    ratios: list[float] = []
    pooled: list[float] = []
    for sym in SYMBOLS:
        h1 = load(sym)
        if h1.empty:
            continue
        per: dict = {}
        # own worst 48h from hourly closes (F5: each book needs its own worst)
        roll = h1["close"].rolling(48).apply(lambda x: x[-1] / x[0] - 1.0, raw=True)
        i = int(roll.idxmin()) if roll.notna().any() else None
        own_range = None
        if i is not None:
            a = h1.loc[max(0, i - 48), "ts"]
            b = h1.loc[min(len(h1) - 1, i + 48), "ts"]
            own_range = (a.isoformat(), b.isoformat())
        ranges = list(WINDOWS.values()) + ([own_range] if own_range else [])
        m1 = load_1m_windows(sym, ranges)

        # 1h gaps for the early windows; 1m gaps where the vault has them
        for name, (lo, hi) in WINDOWS.items():
            src = m1 if not m1.empty and lo >= "2023-01-01" else h1
            tf = "1m" if src is m1 else "1h"
            g = gaps(src, lo, hi, mode="gap") if "ts" in src.columns else \
                np.array([])
            if not len(g) and tf == "1m":
                g = gaps(h1, lo, hi, mode="gap")
                tf = "1h (1m empty)"
            if len(g):
                per[name] = {"tf": tf, "n": int(len(g)),
                             "p50_bps": round(float(np.percentile(g, 50)), 3),
                             "p95_bps": round(float(np.percentile(g, 95)), 3),
                             "max_bps": round(float(g.max()), 3)}
                pooled.extend(g.tolist())
        if own_range and not m1.empty:
            g = gaps(m1, own_range[0], own_range[1], mode="gap")
            if len(g):
                per["own_worst_48h"] = {"tf": "1m", "n": int(len(g)),
                                        "p50_bps": round(float(np.percentile(g, 50)), 3),
                                        "p95_bps": round(float(np.percentile(g, 95)), 3),
                                        "from": own_range[0], "to": own_range[1]}
                pooled.extend(g.tolist())

        if per:
            stress_p95 = max([v.get("p95_bps", 0) for v in per.values()])
            ratio = stress_p95 / BASE_SLIP_BPS
            ratios.append(ratio)
            per["slip_stop_mult_suggested"] = round(float(ratio), 2)
        out["symbols"][sym] = per

    if ratios:
        out["pooled"] = {
            "n_gap_observations": len(pooled),
            "gap_p50_bps": round(float(np.percentile(pooled, 50)), 3),
            "gap_p95_bps": round(float(np.percentile(pooled, 95)), 3),
            "gap_p99_bps": round(float(np.percentile(pooled, 99)), 3),
            "ratio_median": round(float(np.median(ratios)), 2),
            "ratio_p75": round(float(np.percentile(ratios, 75)), 2),
            "calibrated_slip_stop_mult": round(float(np.percentile(ratios, 75)), 2),
            "note": ("p75 of per-symbol worst-window gap p95 / base_slip_bps. "
                     "A floor, not an extreme-tail estimate."),
        }
    OUT.write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(f"wrote {OUT.relative_to(ROOT)}")
    if "pooled" in out:
        p = out["pooled"]
        print(f"  n={p['n_gap_observations']} gap p95={p['gap_p95_bps']} bps "
              f"p99={p['gap_p99_bps']} bps -> slip_stop_mult={p['calibrated_slip_stop_mult']}")
    return 0 if "pooled" in out else 2


if __name__ == "__main__":
    raise SystemExit(main())
