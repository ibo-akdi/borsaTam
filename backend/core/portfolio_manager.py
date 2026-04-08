"""
Portföy Yönetimi — Holdings, P&L, performans metrikleri, equity curve
"""
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Optional
import logging
import json

from utils.helpers import (
    calculate_sharpe_ratio, calculate_sortino_ratio,
    calculate_max_drawdown, calculate_returns, safe_divide,
)
from utils.constants import COMMISSION_RATE, RISK_FREE_RATE, TRADING_DAYS_PER_YEAR

logger = logging.getLogger(__name__)


class PortfolioManager:
    """Portföy yönetimi — in-memory (DB'ye kaydedilebilir)"""

    def __init__(self, initial_capital: float = 100_000):
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.holdings: dict[str, dict] = {}  # ticker -> {qty, avg_cost, entry_date}
        self.trades: list[dict] = []
        self.equity_history: list[dict] = []

    # ── İşlemler ──

    def buy(
        self,
        ticker: str,
        quantity: int,
        price: float,
        date: Optional[str] = None,
        notes: str = "",
    ) -> dict:
        """Alış işlemi"""
        commission = quantity * price * COMMISSION_RATE
        total_cost = quantity * price + commission

        if total_cost > self.cash:
            return {"error": f"Yetersiz bakiye. Gerekli: ₺{total_cost:.2f}, Mevcut: ₺{self.cash:.2f}"}

        self.cash -= total_cost

        if ticker in self.holdings:
            h = self.holdings[ticker]
            old_total = h["quantity"] * h["avg_cost"]
            new_total = quantity * price
            h["quantity"] += quantity
            h["avg_cost"] = (old_total + new_total) / h["quantity"]
        else:
            self.holdings[ticker] = {
                "quantity": quantity,
                "avg_cost": price,
                "entry_date": date or datetime.utcnow().strftime("%Y-%m-%d"),
            }

        trade = {
            "id": len(self.trades) + 1,
            "ticker": ticker,
            "type": "BUY",
            "quantity": quantity,
            "price": price,
            "commission": round(commission, 2),
            "total": round(total_cost, 2),
            "date": date or datetime.utcnow().strftime("%Y-%m-%d %H:%M"),
            "notes": notes,
        }
        self.trades.append(trade)

        logger.info(f"BUY: {ticker} x{quantity} @ ₺{price} = ₺{total_cost:.2f}")
        return trade

    def sell(
        self,
        ticker: str,
        quantity: int,
        price: float,
        date: Optional[str] = None,
        notes: str = "",
    ) -> dict:
        """Satış işlemi"""
        if ticker not in self.holdings:
            return {"error": f"{ticker} portföyde yok"}

        h = self.holdings[ticker]
        if quantity > h["quantity"]:
            return {"error": f"Yetersiz lot. Mevcut: {h['quantity']}, İstenen: {quantity}"}

        commission = quantity * price * COMMISSION_RATE
        total_revenue = quantity * price - commission
        pnl = (price - h["avg_cost"]) * quantity - commission

        self.cash += total_revenue

        h["quantity"] -= quantity
        if h["quantity"] == 0:
            del self.holdings[ticker]

        trade = {
            "id": len(self.trades) + 1,
            "ticker": ticker,
            "type": "SELL",
            "quantity": quantity,
            "price": price,
            "commission": round(commission, 2),
            "total": round(total_revenue, 2),
            "pnl": round(pnl, 2),
            "date": date or datetime.utcnow().strftime("%Y-%m-%d %H:%M"),
            "notes": notes,
        }
        self.trades.append(trade)

        logger.info(f"SELL: {ticker} x{quantity} @ ₺{price}, P&L: ₺{pnl:.2f}")
        return trade

    # ── Portföy Durumu ──

    def get_holdings(self, current_prices: Optional[dict[str, float]] = None) -> list[dict]:
        """Mevcut pozisyonları döndür"""
        holdings_list = []
        total_value = self.cash

        for ticker, h in self.holdings.items():
            current = current_prices.get(ticker, h["avg_cost"]) if current_prices else h["avg_cost"]
            market_value = h["quantity"] * current
            cost_basis = h["quantity"] * h["avg_cost"]
            pnl = market_value - cost_basis
            pnl_pct = safe_divide(pnl, cost_basis) * 100

            total_value += market_value

            holdings_list.append({
                "ticker": ticker,
                "quantity": h["quantity"],
                "avg_cost": round(h["avg_cost"], 2),
                "current_price": round(current, 2),
                "market_value": round(market_value, 2),
                "cost_basis": round(cost_basis, 2),
                "pnl": round(pnl, 2),
                "pnl_pct": round(pnl_pct, 2),
                "entry_date": h.get("entry_date", ""),
            })

        # Weight hesapla
        for h in holdings_list:
            h["weight"] = round(safe_divide(h["market_value"], total_value) * 100, 2)

        holdings_list.sort(key=lambda x: x["market_value"], reverse=True)
        return holdings_list

    def get_summary(self, current_prices: Optional[dict[str, float]] = None) -> dict:
        """Portföy özet"""
        holdings = self.get_holdings(current_prices)
        total_market = sum(h["market_value"] for h in holdings)
        total_cost = sum(h["cost_basis"] for h in holdings)
        total_pnl = total_market - total_cost
        total_value = self.cash + total_market

        return {
            "total_value": round(total_value, 2),
            "cash": round(self.cash, 2),
            "invested": round(total_market, 2),
            "total_cost": round(total_cost, 2),
            "total_pnl": round(total_pnl, 2),
            "total_pnl_pct": round(safe_divide(total_pnl, total_cost) * 100, 2) if total_cost > 0 else 0,
            "total_return_pct": round((total_value - self.initial_capital) / self.initial_capital * 100, 2),
            "holdings_count": len(holdings),
            "cash_weight": round(safe_divide(self.cash, total_value) * 100, 2),
        }

    # ── Performans Metrikleri ──

    def get_performance(self, equity_curve: Optional[list[float]] = None) -> dict:
        """Performans metrikleri"""
        if not equity_curve or len(equity_curve) < 2:
            return {"error": "Yetersiz equity curve verisi"}

        equity = pd.Series(equity_curve)
        returns = equity.pct_change().dropna()

        if returns.empty:
            return {"error": "Getiri hesaplanamadı"}

        total_return = (equity.iloc[-1] - equity.iloc[0]) / equity.iloc[0]
        max_dd, dd_duration = calculate_max_drawdown(equity)

        # Trade statistics
        winning_trades = [t for t in self.trades if t.get("type") == "SELL" and t.get("pnl", 0) > 0]
        losing_trades = [t for t in self.trades if t.get("type") == "SELL" and t.get("pnl", 0) <= 0]
        all_sell_trades = [t for t in self.trades if t.get("type") == "SELL"]

        win_rate = safe_divide(len(winning_trades), len(all_sell_trades)) * 100 if all_sell_trades else 0
        avg_win = np.mean([t["pnl"] for t in winning_trades]) if winning_trades else 0
        avg_loss = np.mean([abs(t["pnl"]) for t in losing_trades]) if losing_trades else 0
        profit_factor = safe_divide(sum(t["pnl"] for t in winning_trades), sum(abs(t["pnl"]) for t in losing_trades))

        return {
            "total_return": round(total_return * 100, 2),
            "annualized_return": round((1 + total_return) ** (TRADING_DAYS_PER_YEAR / max(len(returns), 1)) - 1, 4) * 100,
            "sharpe_ratio": round(calculate_sharpe_ratio(returns, RISK_FREE_RATE), 4),
            "sortino_ratio": round(calculate_sortino_ratio(returns, RISK_FREE_RATE), 4),
            "max_drawdown": round(max_dd * 100, 2),
            "max_drawdown_duration": dd_duration,
            "volatility": round(float(returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR) * 100), 2),
            "calmar_ratio": round(safe_divide(total_return, abs(max_dd)), 4) if max_dd != 0 else 0,
            "total_trades": len(self.trades),
            "sell_trades": len(all_sell_trades),
            "win_rate": round(win_rate, 2),
            "avg_win": round(float(avg_win), 2),
            "avg_loss": round(float(avg_loss), 2),
            "profit_factor": round(profit_factor, 2),
            "best_day": round(float(returns.max() * 100), 2),
            "worst_day": round(float(returns.min() * 100), 2),
        }

    def get_trade_history(self, ticker: Optional[str] = None) -> list[dict]:
        """İşlem geçmişi"""
        if ticker:
            return [t for t in self.trades if t["ticker"] == ticker]
        return self.trades

    def reset(self, initial_capital: float = 100_000):
        """Portföyü sıfırla"""
        self.initial_capital = initial_capital
        self.cash = initial_capital
        self.holdings = {}
        self.trades = []
        self.equity_history = []


# Singleton
portfolio_manager = PortfolioManager()
