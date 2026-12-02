"""Bridge from an engine's per-trade ledger to the fixed trades_v2 schema.

Only adapters whose trades already carry pnl, fees and funding can be
bridged; missing fields fail closed (no fabricated zero costs or fake MAE).
MAE is left unmeasured when the engine does not emit it, so G9 refuses the
book instead of certifying it. No number is invented here.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

REQUIRED = ("entry_ts", "exit_ts", "pnl", "ret_pct", "fees", "funding", "side")


def from_pack50(rows, symbol: str = "ALL"):
    """Convert pack50_core trade dicts into trades_v2 rows.

    net_ret = gross_ret - cost_ret - funding_ret, with funding_ret positive
    when the book PAID funding (the pack records `funding` as cash RECEIVED).
    """
    out = []
    for r in rows:
        if any(k not in r for k in REQUIRED):
            return None
        ret = float(r["ret_pct"]) / 100.0
        pnl = float(r["pnl"])
        eq0 = pnl / ret if abs(ret) > 1e-12 else None
        if eq0 is None or not np.isfinite(eq0) or eq0 <= 0:
            eq0 = float(r.get("equity_after", 0.0)) - pnl
        if not np.isfinite(eq0) or eq0 <= 0:
            return None
        fees = float(r["fees"])
        fund_cash = float(r["funding"])
        out.append({
            "entry_time": pd.to_datetime(int(r["entry_ts"]), unit="ms",
                                         utc=True).isoformat(),
            "exit_time": pd.to_datetime(int(r["exit_ts"]), unit="ms",
                                        utc=True).isoformat(),
            "symbol": str(r.get("symbol", symbol)),
            "side": int(np.sign(float(r["side"]))),
            "exit_reason": str(r.get("exit_reason", "signal")),
            "gross_ret": float((pnl + fees - fund_cash) / eq0),
            "cost_ret": float(fees / eq0),
            "funding_ret": float(-fund_cash / eq0),
            "mae": (float(r["mae"]) if "mae" in r and
                    np.isfinite(float(r["mae"])) else None),
            "mae_source": "engine" if "mae" in r else "unmeasured (G9 fail closed)",
        })
        row = out[-1]
        check = row["gross_ret"] - row["cost_ret"] - row["funding_ret"]
        if not np.isclose(check, pnl / eq0, atol=1e-9):
            return None
    return out
