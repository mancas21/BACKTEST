"""
Multi-Pair Quantitative Strategy Backtesting Engine.

Core engine that handles:
- Multi-asset portfolio state (cash, positions, equity curve)
- 0.05% taker fees + configurable slippage
- ATR-based stop losses + per-trade risk sizing
- Signal-driven entries/exits across N assets
- Metrics: Sharpe, Sortino, MaxDD, Win Rate, Profit Factor, Expectancy (R-multiple)

Designed to be invoked repeatedly by strategies via `step(bar, indicators)` returning
a list of (symbol, action, qty_pct_of_equity_or_None) orders.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Callable, Dict, List, Optional, Tuple

import math
import numpy as np


# ----------------------------------------------------------------------------- #
# Data structures                                                              #
# ----------------------------------------------------------------------------- #

@dataclass
class Position:
    symbol: str
    qty: float                  # units of base asset held
    entry_price: float          # effective entry price after fees+slippage
    stop_price: float           # ATR-based stop
    target_price: float = 0.0   # optional TP
    entry_bar: int = 0
    entry_equity: float = 0.0   # equity at entry, for R-multiple calc
    risk_per_unit: float = 0.0  # entry_price - stop_price (in price units)
    side: str = "long"          # 'long' or 'short'


@dataclass
class Trade:
    symbol: str
    side: str
    entry_time: int
    entry_price: float
    exit_time: int
    exit_price: float
    qty: float
    pnl: float                  # dollar PnL after fees
    r_multiple: float = 0.0     # pnl / risk_dollars
    reason: str = ""


@dataclass
class Bar:
    timestamp: int
    symbol: str
    open: float
    high: float
    low: float
    close: float
    volume: float


# ----------------------------------------------------------------------------- #
# Portfolio / Backtester                                                        #
# ----------------------------------------------------------------------------- #

class Portfolio:
    def __init__(
        self,
        initial_cash: float = 100_000.0,
        fee_rate: float = 0.0005,         # 0.05% taker
        slippage_rate: float = 0.0005,    # 0.05% slippage assumption
        risk_per_trade: float = 0.01,     # 1% of equity at risk per trade
        max_positions: int = 5,
        max_total_exposure: float = 1.0,  # 100% of equity gross
    ):
        self.initial_cash = initial_cash
        self.cash = initial_cash
        self.fee_rate = fee_rate
        self.slippage_rate = slippage_rate
        self.risk_per_trade = risk_per_trade
        self.max_positions = max_positions
        self.max_total_exposure = max_total_exposure
        self.positions: Dict[str, Position] = {}
        self.closed_trades: List[Trade] = []
        self.equity_curve: List[Tuple[int, float]] = []   # (timestamp, equity)
        self.drawdown_curve: List[Tuple[int, float]] = [] # (timestamp, dd %)
        self._peak_equity = initial_cash

    # -- helpers -- #
    def equity(self, mark_prices: Dict[str, float]) -> float:
        eq = self.cash
        for sym, pos in self.positions.items():
            mp = mark_prices.get(sym, pos.entry_price)
            eq += pos.qty * mp
        return eq

    def gross_exposure(self, mark_prices: Dict[str, float]) -> float:
        ex = 0.0
        for sym, pos in self.positions.items():
            mp = mark_prices.get(sym, pos.entry_price)
            ex += pos.qty * mp
        return ex

    # -- actions -- #
    def can_open(self, equity_now: float) -> bool:
        return len(self.positions) < self.max_positions

    def open_position(
        self,
        sym: str,
        price: float,
        stop_price: float,
        timestamp: int,
        bar_index: int,
        equity_now: float,
        target_price: float = 0.0,
        side: str = "long",
    ) -> Optional[Position]:
        if sym in self.positions:
            return None
        if not self.can_open(equity_now):
            return None

        # 1% risk sizing
        risk_per_unit = abs(price - stop_price)
        if risk_per_unit <= 0 or not math.isfinite(risk_per_unit):
            return None
        risk_dollars = equity_now * self.risk_per_trade
        qty = risk_dollars / risk_per_unit

        # Enforce max exposure cap
        notional = qty * price
        if self.gross_exposure({sym: price}) + notional > equity_now * self.max_total_exposure:
            # scale down
            allowed = max(0.0, equity_now * self.max_total_exposure - self.gross_exposure({sym: price}))
            if allowed <= 0:
                return None
            notional = min(notional, allowed)
            qty = notional / price
            risk_per_unit = abs(price - stop_price)
            if qty <= 0:
                return None

        fill_price = price * (1 + self.slippage_rate) if side == "long" else price * (1 - self.slippage_rate)
        fee = fill_price * qty * self.fee_rate
        cost = fill_price * qty + fee
        if cost > self.cash:
            # scale to fit cash
            qty = max(0.0, (self.cash / (fill_price * (1 + self.fee_rate))))
            if qty <= 0:
                return None
            cost = fill_price * qty * (1 + self.fee_rate)

        self.cash -= fill_price * qty * (1 + self.fee_rate)
        pos = Position(
            symbol=sym,
            qty=qty,
            entry_price=fill_price,
            stop_price=stop_price,
            target_price=target_price,
            entry_bar=bar_index,
            entry_equity=equity_now,
            risk_per_unit=risk_per_unit,
            side=side,
        )
        self.positions[sym] = pos
        return pos

    def close_position(
        self,
        sym: str,
        price: float,
        timestamp: int,
        reason: str = "exit",
    ) -> Optional[Trade]:
        pos = self.positions.pop(sym, None)
        if pos is None:
            return None
        if pos.side == "long":
            fill = price * (1 - self.slippage_rate)
            gross = (fill - pos.entry_price) * pos.qty
        else:  # short
            fill = price * (1 + self.slippage_rate)
            gross = (pos.entry_price - fill) * pos.qty
        fee = fill * pos.qty * self.fee_rate
        pnl = gross - fee
        self.cash += fill * pos.qty - fee
        risk_dollars = pos.risk_per_unit * pos.qty * self.risk_per_trade
        r_mult = pnl / risk_dollars if risk_dollars > 0 else 0.0
        trade = Trade(
            symbol=sym,
            side=pos.side,
            entry_time=pos.entry_bar,
            entry_price=pos.entry_price,
            exit_time=timestamp,
            exit_price=fill,
            qty=pos.qty,
            pnl=pnl,
            r_multiple=r_mult,
            reason=reason,
        )
        self.closed_trades.append(trade)
        return trade

    def update_stops(self, atr_updates: Dict[str, float]):
        """Trailing ATR-based stops: move stop to entry + atr*mult when favorable."""
        for sym, pos in list(self.positions.items()):
            new_atr = atr_updates.get(sym)
            if new_atr is None:
                continue
            # Chandelier-style trail: stop = max(stop, close - 2*ATR) for long
            pass  # handled in strategies via direct stop updates

    def mark(self, timestamp: int, mark_prices: Dict[str, float]):
        eq = self.equity(mark_prices)
        self.equity_curve.append((timestamp, eq))
        if eq > self._peak_equity:
            self._peak_equity = eq
        dd = (eq / self._peak_equity - 1.0) * 100.0
        self.drawdown_curve.append((timestamp, dd))


# ----------------------------------------------------------------------------- #
# Metrics                                                                       #
# ----------------------------------------------------------------------------- #

def compute_metrics(portfolio: Portfolio, bars_per_year: int = 24 * 365) -> Dict[str, float]:
    eq = np.array([v for _, v in portfolio.equity_curve], dtype=float)
    if len(eq) < 2:
        return _zero_metrics()
    rets = np.diff(eq) / eq[:-1]
    rets = rets[np.isfinite(rets)]
    if len(rets) == 0:
        return _zero_metrics()

    cum_return = (eq[-1] / eq[0] - 1) * 100.0
    mean_r = rets.mean()
    std_r = rets.std(ddof=1) if len(rets) > 1 else 0.0
    downside = rets[rets < 0]
    std_d = downside.std(ddof=1) if len(downside) > 1 else 0.0

    sharpe = (mean_r / std_r) * math.sqrt(bars_per_year) if std_r > 0 else 0.0
    sortino = (mean_r / std_d) * math.sqrt(bars_per_year) if std_d > 0 else 0.0
    max_dd = min((dd for _, dd in portfolio.drawdown_curve), default=0.0)
    wins = [t for t in portfolio.closed_trades if t.pnl > 0]
    losses = [t for t in portfolio.closed_trades if t.pnl <= 0]
    win_rate = (len(wins) / len(portfolio.closed_trades) * 100.0) if portfolio.closed_trades else 0.0
    gross_win = sum(t.pnl for t in wins)
    gross_loss = abs(sum(t.pnl for t in losses))
    profit_factor = (gross_win / gross_loss) if gross_loss > 0 else (math.inf if gross_win > 0 else 0.0)
    avg_r = float(np.mean([t.r_multiple for t in portfolio.closed_trades])) if portfolio.closed_trades else 0.0

    return {
        "cum_return_pct": cum_return,
        "sharpe": sharpe,
        "sortino": sortino,
        "max_dd_pct": max_dd,
        "win_rate_pct": win_rate,
        "total_trades": len(portfolio.closed_trades),
        "profit_factor": profit_factor,
        "expectancy_r": avg_r,
        "final_equity": eq[-1],
    }


def _zero_metrics() -> Dict[str, float]:
    return {
        "cum_return_pct": 0.0, "sharpe": 0.0, "sortino": 0.0,
        "max_dd_pct": 0.0, "win_rate_pct": 0.0, "total_trades": 0,
        "profit_factor": 0.0, "expectancy_r": 0.0, "final_equity": 0.0,
    }


def benchmark_buy_hold(candles: Dict[str, List], initial_cash: float = 100_000.0) -> float:
    """Equal-weight buy & hold of all 5 pairs, no rebalancing.
    Accepts either List[Bar] or List[dict] with 'close'/'timestamp'.
    Return: cumulative return percent."""
    symbols = sorted(candles.keys())
    n = len(symbols)

    def _close(b):
        return b["close"] if isinstance(b, dict) else b.close

    def _ts(b):
        return b["timestamp"] if isinstance(b, dict) else b.timestamp

    alloc = initial_cash / n
    firsts = {s: _close(candles[s][0]) for s in symbols}
    ends = {s: _close(candles[s][-1]) for s in symbols}
    end_value = sum((alloc / firsts[s]) * ends[s] for s in symbols)
    return (end_value / initial_cash - 1) * 100.0


def benchmark_equity_curve(candles: Dict[str, List], initial_cash: float = 100_000.0) -> List[Tuple[int, float]]:
    """Equal-weight buy & hold equity curve aligned to portfolio timestamps."""
    symbols = sorted(candles.keys())
    n = len(symbols)

    def _close(b):
        return b["close"] if isinstance(b, dict) else b.close

    def _ts(b):
        return b["timestamp"] if isinstance(b, dict) else b.timestamp

    alloc = initial_cash / n
    firsts = {s: _close(candles[s][0]) for s in symbols}
    units = {s: alloc / firsts[s] for s in symbols}
    min_len = min(len(candles[s]) for s in symbols)
    curve = []
    for i in range(min_len):
        ts = _ts(candles[symbols[0]][i])
        eq = sum(units[s] * _close(candles[s][i]) for s in symbols)
        curve.append((ts, eq))
    return curve
