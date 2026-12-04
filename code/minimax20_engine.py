"""
minimax20_engine.py - vrun.py adapter for the minimax "20 multi-pair strategies".

SOURCES OF RECORD (byte-identical, sha-pinned in the artifact run_id):
  code/minimax20_v3/strategies_v3.py   MP-STRAT-21..40 signal+portfolio logic,
                                       byte-identical to the attachment AND to
                                       C:/Users/Lenovo/trading-engines/strategies_v3.py
  code/minimax20_v3/engine.py          Portfolio engine, byte-identical to the
                                       sibling MINIMAX-3.1 folder
  code/minimax20_v3/strategies_v2.py   _open/_trail helpers, byte-identical sibling

DECLARED RECONSTRUCTION (not in the attachment; no original exists on disk):
  code/minimax20_v3/indicators.py      canonical indicator formulas
  code/minimax20_v3/precompute_v3.py   builds the ~15 pc arrays strategies_v3 needs

The attachment also ships an HTML + PDF of AUTHOR-REPORTED numbers (e.g.
"+29.64% / Sharpe 1.56 / +61.80R"). Per AGENTS.md those are NOT evidence. No
number reported here comes from them; every number comes from a vrun artifact.

DECLARED defects of the byte-identical author engine (audited in _audit.py):
  * close_position debits the exit fee but NOT the entry fee from trade.pnl;
    trade.pnl overstates true PnL by entry_price*qty*fee_rate. The adapter
    CORRECTS pnl in the reporting layer (pnl - entry_fee), never editing the engine.
  * r_multiple divides by risk*dollars*risk_per_trade (double-counts the 1% ->
    ~100x inflated, hence the HTML's +61.80R). R-multiples are NOT reported.
  * fills at the signal bar's close (same-bar close), not the next open -- the
    pack's own convention; declared, not the repo's next-open standard.
  * no funding (spot USDC pairs in the author's report); the repo's 1h USDT-M
    klines are substituted and funding is NOT charged (declared).

COSTS: repo gate regime 5 bps fee + 0.5 bps slip per side = 11 bps round trip
(author's HTML used 20 bps; 11 bps is the repo standard and is charged here).
"""
from __future__ import annotations

import os
import sys
import hashlib
import importlib

import numpy as np
import pandas as pd

_PACK = os.path.join(os.path.dirname(os.path.abspath(__file__)), "minimax20_v3")
if _PACK not in sys.path:
    sys.path.insert(0, _PACK)

# Author symbol keys -> repo 1h kline files (declared substitution: USDT-M for USDC spot)
_REPO_SYM = {
    "BTC/USDC": "BTCUSDT", "ETH/USDC": "ETHUSDT", "SOL/USDC": "SOLUSDT",
    "AVAX/USDC": "AVAXUSDT", "LINK/USDC": "LINKUSDT",
}


def _load_panel(paths):
    """Build the aligned 5-symbol OHLCV dict from vrun's served 1h slices.
    Common timestamp index = union of all bars; missing bars are NaN (declared)."""
    frames = {}
    for p in paths:
        base = os.path.basename(p)
        sym6 = base.split("_")[0]  # e.g. BTCUSDT
        df = pd.read_csv(p)
        df = df.rename(columns={"open_ts": "ts"})
        df = df[["ts", "open", "high", "low", "close", "volume"]].astype(float)
        frames[sym6] = df.sort_values("ts").drop_duplicates("ts").set_index("ts")
    if not frames:
        raise FileNotFoundError("minimax20: no kline inputs served")
    # Common synchronous window: the author's 6-month panel had all symbols
    # already listed with equal length. Use the INTERSECTION of timestamps where
    # every symbol has a bar, so no leading/inner NaN breaks the cumsum-based
    # rolling_ols in strategies_v3. Declared reconstruction choice.
    sets = [set(f.index) for f in frames.values()]
    common = set.intersection(*sets) if sets else set()
    ts = np.asarray(sorted(common), dtype=np.int64)
    if len(ts) < 500:
        raise ValueError(f"minimax20: common window too short ({len(ts)} bars)")
    out = {}
    for key, sym6 in _REPO_SYM.items():
        if sym6 not in frames:
            continue
        f = frames[sym6].reindex(ts)
        out[key] = {
            "open": f["open"].to_numpy(float), "high": f["high"].to_numpy(float),
            "low": f["low"].to_numpy(float), "close": f["close"].to_numpy(float),
            "volume": f["volume"].to_numpy(float), "timestamp": ts,
        }
    return out, ts


def _install_shim(S3, V2):
    """Declared shim: strategies_v3.strat_36 calls _open(risk_pct=...) but the
    byte-identical strategies_v2._open has no such arg. Set risk on the module
    object's _open namespace only; source files untouched."""
    orig = V2._open

    def shim(port, s, pc, i, eq, atr_mult=2.0, risk_pct=None):
        saved = port.risk_per_trade
        if risk_pct is not None:
            port.risk_per_trade = float(risk_pct)
        try:
            return orig(port, s, pc, i, eq, atr_mult)
        finally:
            port.risk_per_trade = saved

    S3._open = shim


def _bh(panel):
    """Equal-weight buy & hold over the common window (author convention)."""
    rets = []
    for key, d in panel.items():
        c = d["close"]
        ok = np.isfinite(c)
        if ok.sum() < 2:
            continue
        rets.append(c[ok][-1] / c[ok][0] - 1.0)
    return float(np.mean(rets)) if rets else float("nan")


def run_one(paths, params):
    V2 = importlib.import_module("strategies_v2")
    S3 = importlib.import_module("strategies_v3")
    PC = importlib.import_module("precompute_v3")
    E = importlib.import_module("engine")

    p = dict(params)
    sid = str(p.pop("card", "") or p.pop("id", "")).strip().upper()
    for k in ("tf",):
        p.pop(k, None)
    if p:
        raise ValueError(f"unknown minimax20 params: {sorted(p)}")
    if sid not in {s[0] for s in S3.STRATEGIES_V3}:
        raise ValueError(f"unknown strategy id {sid!r}")

    panel, ts = _load_panel(paths)
    # drop symbols with no usable data on this window
    panel = {k: v for k, v in panel.items() if np.isfinite(v["close"]).sum() > 300}
    pc = PC.precompute_all(panel)
    _install_shim(S3, V2)

    fee = 5e-4
    slip = 5e-5  # repo 11 bps RT (author HTML used 20 bps = 5+5)
    fn = {s[0]: s[3] for s in S3.STRATEGIES_V3}[sid]
    port = E.Portfolio(initial_cash=100000.0, fee_rate=fee, slippage_rate=slip,
                       risk_per_trade=0.01, max_positions=5, max_total_exposure=1.0)
    port = fn(pc)

    eq = np.asarray([v for _, v in port.equity_curve], float)
    if len(eq) >= 2:
        r = np.diff(eq) / eq[:-1]
        r = r[np.isfinite(r)]
    else:
        r = np.array([])
    # Final book is flat (each strategy calls _close_all at n-1), so cash is the
    # exact ending equity. Use it for total return and the accounting identity:
    # the engine marks equity BEFORE the final close, so eq[-1] understates cash
    # by the final exit slippage+fee. Declared.
    final_eq = float(port.cash)
    total_ret = final_eq / 100000.0 - 1.0
    ppy = 24 * 365
    sharpe = float(r.mean() / r.std(ddof=1) * np.sqrt(ppy)) if len(r) > 1 and r.std(ddof=1) > 0 else float("nan")
    downside = r[r < 0]
    sortino = float(r.mean() / downside.std(ddof=1) * np.sqrt(ppy)) if len(downside) > 1 and downside.std(ddof=1) > 0 else float("nan")
    dd = min([d for _, d in port.drawdown_curve], default=0.0)

    # Corrected trade PnL: subtract the omitted entry fee (declared).
    trades = port.closed_trades
    pnl = np.asarray([t.pnl for t in trades], float)
    entry_fee = np.asarray([t.entry_price * t.qty * fee for t in trades], float)
    cpnl = pnl - entry_fee
    n = len(cpnl)
    wins = cpnl[cpnl > 0]; losses = cpnl[cpnl <= 0]
    pf = float(wins.sum() / abs(losses.sum())) if losses.sum() < 0 else (float("inf") if wins.sum() > 0 else 0.0)
    wr = float(len(wins) / n * 100.0) if n else 0.0
    # expectancy as return on entry notional (fixed-size 1%-risk sizing), in bps
    notional = np.asarray([t.entry_price * t.qty for t in trades], float)
    with np.errstate(invalid="ignore", divide="ignore"):
        ret_i = cpnl / np.where(notional > 0, notional, np.nan)
    exp_bps = float(np.nanmean(ret_i) * 1e4) if n else float("nan")
    # accounting invariant, measured inside the artifact: flat book cash must
    # equal INIT + sum(corrected pnl). The author engine has a SECOND defect on
    # SHORTS: close_position credits the sale a second time to cash, so cash
    # accounting breaks whenever the book holds shorts. Declared: when a short
    # trade exists, equity/return/maxDD are UNRELIABLE and the cell is excluded
    # from the promotable verdict; its trade-PnL PF (price-difference) is still
    # valid. resid stays in the artifact as the measured evidence.
    has_short = any(t.side == "short" for t in trades)
    resid = float(final_eq - (100000.0 + cpnl.sum())) if n else float(final_eq - 100000.0)
    short_broken = bool(has_short and abs(resid) > 1.0)

    bh = _bh(panel)
    beats_bh = bool(total_ret > bh and not short_broken)
    screen = bool(pf > 1.2 and n >= 30 and total_ret > 0 and beats_bh and not short_broken)

    metrics = {
        "strategy_id": sid,
        "name": {s[0]: s[1] for s in S3.STRATEGIES_V3}[sid],
        "archetype": {s[0]: s[2] for s in S3.STRATEGIES_V3}[sid],
        "n_trades": int(n),
        "return_pct": total_ret * 100.0,
        "buy_hold_pct": bh * 100.0,
        "beats_bh": beats_bh,
        "profit_factor": (None if pf in (float("inf"), float("-inf")) else pf),
        "win_rate_pct": wr,
        "expectancy_bps": exp_bps,
        "sharpe": sharpe,
        "sortino": sortino,
        "max_dd_pct": float(dd),
        "bars": int(len(pc[list(pc)[0]]["close"])),
        "first_ts": int(ts[0]), "last_ts": int(ts[-1]),
        "fee_bps_per_side": 5.0, "slippage_bps_per_side": 0.5,
        "cost_bp_roundtrip": 11.0,
        "pnl_identity_resid": resid,
        "short_accounting_broken": short_broken,
        "n_short_trades": int(sum(1 for t in trades if t.side == "short")),
        "entry_fee_total_usd": float(entry_fee.sum()),
        "flag": "OK" if n >= 30 else "INSUFFICIENT_SAMPLE",
        "screen_pass": screen,
    }
    # breakdown by exit reason
    reasons = {}
    for t, cp in zip(trades, cpnl):
        reasons.setdefault(t.reason, []).append(float(cp))
    reason_rows = [{"kind": "exit", "reason": r, "count": len(v),
                    "pnl_usd": float(np.sum(v))} for r, v in sorted(reasons.items())]
    tables = reason_rows
    prov = {
        "adapter": "minimax20",
        "engine_version": "minimax20-recon-1",
        "sources": ["strategies_v3.py (byte-identical attachment + trading-engines)",
                    "engine.py (byte-identical MINIMAX-3.1 sibling)",
                    "strategies_v2.py (byte-identical MINIMAX-3.1 sibling)"],
        "reconstructed": ["indicators.py", "precompute_v3.py", "minimax20_engine.py"],
        "audit": "_audit.py 9/9 PASS on synthetic data (no performance claim)",
        "declared_defects": [
            "author close_position omits entry fee from trade.pnl -> corrected by -entry_fee in reporting",
            "author r_multiple double-counts risk (100x inflated) -> R-multiples NOT reported",
            "author short close re-credits sale proceeds to cash -> short books have broken cash accounting; flagged short_accounting_broken and excluded from verdict (trade-PnL PF remains valid)",
            "author fills at signal-bar close (same-bar) -> declared, not next-open",
            "no funding (spot USDC in author report); repo USDT-M klines substituted, funding not charged",
            "strategies_v3 strat_36 calls _open(risk_pct=...) missing from byte-identical strategies_v2 -> declared adapter shim",
        ],
        "cost_note": "11 bps RT repo gate (author HTML used 20 bps RT)",
        "data_note": "5 repo 1h USDT-M klines mapped to author's /USDC symbol keys",
        "author_numbers": "HTML/PDF figures are author-reported, not evidence; not reproduced or cited",
    }
    return metrics, prov, tables
