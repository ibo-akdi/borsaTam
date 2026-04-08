"""
Backtesting Motoru — Event-driven backtesting, walk-forward validation
"""
import pandas as pd
import numpy as np
from datetime import datetime
from typing import Optional, Callable
import logging

from core.data_engine import data_engine
from core.technical_analysis import technical_analyzer
from utils.constants import COMMISSION_RATE, RISK_FREE_RATE, TRADING_DAYS_PER_YEAR
from utils.helpers import calculate_sharpe_ratio, calculate_max_drawdown, safe_divide

logger = logging.getLogger(__name__)


class BacktestEngine:
    """Event-driven backtesting motoru"""

    def run(
        self,
        strategy: str,
        ticker: str,
        start_date: str,
        end_date: str,
        initial_capital: float = 100_000,
        params: Optional[dict] = None,
    ) -> dict:
        """Backtest çalıştır"""
        params = params or {}

        # Veri çek
        df = data_engine.get_stock_data(ticker, start=start_date, end=end_date)
        if df.empty or len(df) < 30:
            return {"error": f"Yetersiz veri: {len(df)} bar"}

        # Strateji seç
        strategy_func = self._get_strategy(strategy)
        if strategy_func is None:
            return {"error": f"Bilinmeyen strateji: {strategy}"}

        # Backtest çalıştır
        result = self._execute(df, strategy_func, initial_capital, params)
        result["strategy"] = strategy
        result["ticker"] = ticker
        result["start_date"] = start_date
        result["end_date"] = end_date
        result["initial_capital"] = initial_capital
        result["parameters"] = params

        return result

    def _get_strategy(self, name: str) -> Optional[Callable]:
        """Strateji fonksiyonunu döndür"""
        strategies = {
            "sma_crossover": self._strategy_sma_crossover,
            "rsi_mean_reversion": self._strategy_rsi_mean_reversion,
            "macd_signal": self._strategy_macd,
            "bollinger_breakout": self._strategy_bollinger,
            "trend_following": self._strategy_trend_following,
        }
        return strategies.get(name)

    def get_strategies(self) -> list[dict]:
        """Mevcut stratejileri listele"""
        return [
            {
                "id": "sma_crossover",
                "name": "SMA Crossover",
                "description": "Kısa SMA uzun SMA'yı yukarı kestiğinde AL, aşağı kestiğinde SAT",
                "parameters": {"fast_period": 20, "slow_period": 50},
            },
            {
                "id": "rsi_mean_reversion",
                "name": "RSI Mean Reversion",
                "description": "RSI aşırı satım bölgesinden çıkınca AL, aşırı alıma girince SAT",
                "parameters": {"rsi_period": 14, "oversold": 30, "overbought": 70},
            },
            {
                "id": "macd_signal",
                "name": "MACD Signal",
                "description": "MACD sinyal çizgisini yukarı keserse AL, aşağı keserse SAT",
                "parameters": {"fast": 12, "slow": 26, "signal": 9},
            },
            {
                "id": "bollinger_breakout",
                "name": "Bollinger Breakout",
                "description": "Fiyat alt banttan çıkınca AL, üst banta dokunursa SAT",
                "parameters": {"period": 20, "std_dev": 2.0},
            },
            {
                "id": "trend_following",
                "name": "Trend Following",
                "description": "ADX > 25 ve +DI > -DI ise AL, tersi SAT. EMA filtresi ile",
                "parameters": {"adx_threshold": 25, "ema_period": 50},
            },
        ]

    # ── Strateji Fonksiyonları ──

    def _strategy_sma_crossover(self, df: pd.DataFrame, params: dict) -> pd.Series:
        """SMA Crossover strateji sinyalleri"""
        fast = params.get("fast_period", 20)
        slow = params.get("slow_period", 50)

        sma_fast = df["close"].rolling(fast).mean()
        sma_slow = df["close"].rolling(slow).mean()

        signal = pd.Series(0, index=df.index)
        signal[sma_fast > sma_slow] = 1  # AL
        signal[sma_fast <= sma_slow] = -1  # SAT

        return signal.diff().fillna(0)  # Sadece değişimlerde sinyal

    def _strategy_rsi_mean_reversion(self, df: pd.DataFrame, params: dict) -> pd.Series:
        """RSI Mean Reversion"""
        period = params.get("rsi_period", 14)
        oversold = params.get("oversold", 30)
        overbought = params.get("overbought", 70)

        rsi = technical_analyzer.rsi(df["close"], period)

        signal = pd.Series(0, index=df.index)
        signal[(rsi < oversold) & (rsi.shift(1) >= oversold)] = 2  # AL (aşırı satımdan çıkış)
        signal[(rsi > overbought) & (rsi.shift(1) <= overbought)] = -2  # SAT

        return signal

    def _strategy_macd(self, df: pd.DataFrame, params: dict) -> pd.Series:
        """MACD Signal Crossover"""
        fast = params.get("fast", 12)
        slow = params.get("slow", 26)
        sig = params.get("signal", 9)

        macd_line, signal_line, _ = technical_analyzer.macd(df["close"], fast, slow, sig)

        signal = pd.Series(0, index=df.index)
        cross_up = (macd_line > signal_line) & (macd_line.shift(1) <= signal_line.shift(1))
        cross_down = (macd_line < signal_line) & (macd_line.shift(1) >= signal_line.shift(1))

        signal[cross_up] = 2
        signal[cross_down] = -2

        return signal

    def _strategy_bollinger(self, df: pd.DataFrame, params: dict) -> pd.Series:
        """Bollinger Band Breakout"""
        period = params.get("period", 20)
        std_dev = params.get("std_dev", 2.0)

        upper, middle, lower = technical_analyzer.bollinger_bands(df["close"], period, std_dev)

        signal = pd.Series(0, index=df.index)
        # Alt bandın altından yukarı geçiş → AL
        signal[(df["close"] > lower) & (df["close"].shift(1) <= lower.shift(1))] = 2
        # Üst banda dokunma → SAT
        signal[(df["close"] >= upper)] = -2

        return signal

    def _strategy_trend_following(self, df: pd.DataFrame, params: dict) -> pd.Series:
        """Trend Following (ADX + EMA)"""
        adx_threshold = params.get("adx_threshold", 25)
        ema_period = params.get("ema_period", 50)

        adx_val, plus_di, minus_di = technical_analyzer.adx(df["high"], df["low"], df["close"])
        ema = technical_analyzer.ema(df["close"], ema_period)

        signal = pd.Series(0, index=df.index)
        # Güçlü trend + fiyat EMA üstünde + bullish DI
        buy_cond = (adx_val > adx_threshold) & (plus_di > minus_di) & (df["close"] > ema)
        sell_cond = (adx_val > adx_threshold) & (minus_di > plus_di) & (df["close"] < ema)

        prev_state = pd.Series(0, index=df.index)
        prev_state[buy_cond] = 1
        prev_state[sell_cond] = -1
        signal = prev_state.diff().fillna(0)

        return signal

    # ── Backtest Executionu ──

    def _execute(
        self,
        df: pd.DataFrame,
        strategy_func: Callable,
        initial_capital: float,
        params: dict,
    ) -> dict:
        """Stratejiyi çalıştır ve sonuçları hesapla"""
        signals = strategy_func(df, params)

        cash = initial_capital
        position = 0
        position_price = 0
        trades = []
        equity_curve = []
        dates = []

        for i in range(len(df)):
            date = df.index[i]
            close = float(df["close"].iloc[i])
            sig = float(signals.iloc[i]) if i < len(signals) else 0

            # Equity hesapla
            equity = cash + position * close
            equity_curve.append(equity)
            dates.append(date.strftime("%Y-%m-%d"))

            # AL sinyali
            if sig > 0 and position == 0:
                qty = int(cash * 0.95 / close)  # %95 sermaye ile
                if qty > 0:
                    commission = qty * close * COMMISSION_RATE
                    cost = qty * close + commission
                    if cost <= cash:
                        cash -= cost
                        position = qty
                        position_price = close
                        trades.append({
                            "date": date.strftime("%Y-%m-%d"),
                            "type": "BUY",
                            "price": round(close, 2),
                            "quantity": qty,
                            "commission": round(commission, 2),
                            "value": round(cost, 2),
                        })

            # SAT sinyali
            elif sig < 0 and position > 0:
                commission = position * close * COMMISSION_RATE
                revenue = position * close - commission
                pnl = (close - position_price) * position - commission
                cash += revenue

                trades.append({
                    "date": date.strftime("%Y-%m-%d"),
                    "type": "SELL",
                    "price": round(close, 2),
                    "quantity": position,
                    "commission": round(commission, 2),
                    "value": round(revenue, 2),
                    "pnl": round(pnl, 2),
                    "pnl_pct": round(pnl / (position * position_price) * 100, 2),
                })
                position = 0
                position_price = 0

        # Son pozisyonu kapat
        if position > 0:
            close = float(df["close"].iloc[-1])
            commission = position * close * COMMISSION_RATE
            revenue = position * close - commission
            pnl = (close - position_price) * position - commission
            cash += revenue
            equity_curve[-1] = cash

            trades.append({
                "date": df.index[-1].strftime("%Y-%m-%d"),
                "type": "SELL (close)",
                "price": round(close, 2),
                "quantity": position,
                "commission": round(commission, 2),
                "value": round(revenue, 2),
                "pnl": round(pnl, 2),
                "pnl_pct": round(pnl / (position * position_price) * 100, 2) if position_price > 0 else 0,
            })

        # Performans metrikleri
        equity_series = pd.Series(equity_curve)
        returns = equity_series.pct_change().dropna()
        final_equity = equity_curve[-1] if equity_curve else initial_capital
        total_return = (final_equity - initial_capital) / initial_capital

        max_dd, dd_dur = calculate_max_drawdown(equity_series) if len(equity_series) > 1 else (0, 0)

        sell_trades = [t for t in trades if "SELL" in t.get("type", "")]
        winning = [t for t in sell_trades if t.get("pnl", 0) > 0]
        losing = [t for t in sell_trades if t.get("pnl", 0) <= 0]
        win_rate = safe_divide(len(winning), len(sell_trades)) * 100

        gross_profit = sum(t["pnl"] for t in winning) if winning else 0
        gross_loss = sum(abs(t["pnl"]) for t in losing) if losing else 0
        profit_factor = safe_divide(gross_profit, gross_loss)

        return {
            "final_equity": round(final_equity, 2),
            "total_return": round(total_return * 100, 2),
            "sharpe_ratio": round(float(calculate_sharpe_ratio(returns, RISK_FREE_RATE)), 4) if len(returns) > 1 else 0,
            "max_drawdown": round(max_dd * 100, 2),
            "max_dd_duration": dd_dur,
            "volatility": round(float(returns.std() * np.sqrt(TRADING_DAYS_PER_YEAR) * 100), 2) if len(returns) > 1 else 0,
            "win_rate": round(win_rate, 2),
            "total_trades": len(sell_trades),
            "winning_trades": len(winning),
            "losing_trades": len(losing),
            "profit_factor": round(profit_factor, 2),
            "avg_trade_pnl": round(float(np.mean([t.get("pnl", 0) for t in sell_trades])), 2) if sell_trades else 0,
            "best_trade": round(max((t.get("pnl", 0) for t in sell_trades), default=0), 2),
            "worst_trade": round(min((t.get("pnl", 0) for t in sell_trades), default=0), 2),
            "total_commission": round(sum(t.get("commission", 0) for t in trades), 2),
            "equity_curve": [round(e, 2) for e in equity_curve],
            "dates": dates,
            "trades": trades,
        }

    # ── Walk-Forward Validation ──

    def walk_forward(
        self,
        strategy: str,
        ticker: str,
        start_date: str,
        end_date: str,
        initial_capital: float = 100_000,
        params: Optional[dict] = None,
        n_splits: int = 4,
        train_ratio: float = 0.7,
    ) -> dict:
        """Walk-forward validation"""
        params = params or {}

        df = data_engine.get_stock_data(ticker, start=start_date, end=end_date)
        if df.empty or len(df) < 100:
            return {"error": "Yetersiz veri"}

        total_bars = len(df)
        split_size = total_bars // n_splits
        results = []

        for i in range(n_splits):
            split_start = i * split_size
            split_end = min((i + 1) * split_size, total_bars)
            split_df = df.iloc[split_start:split_end]

            if len(split_df) < 30:
                continue

            train_size = int(len(split_df) * train_ratio)
            test_df = split_df.iloc[train_size:]

            if len(test_df) < 10:
                continue

            # Test döneminde backtest çalıştır
            strategy_func = self._get_strategy(strategy)
            if strategy_func:
                fold_result = self._execute(test_df, strategy_func, initial_capital, params)
                results.append({
                    "fold": i + 1,
                    "test_start": test_df.index[0].strftime("%Y-%m-%d"),
                    "test_end": test_df.index[-1].strftime("%Y-%m-%d"),
                    "total_return": fold_result["total_return"],
                    "sharpe_ratio": fold_result["sharpe_ratio"],
                    "max_drawdown": fold_result["max_drawdown"],
                    "win_rate": fold_result["win_rate"],
                    "total_trades": fold_result["total_trades"],
                })

        if not results:
            return {"error": "Walk-forward çalıştırılamadı"}

        avg_return = np.mean([r["total_return"] for r in results])
        avg_sharpe = np.mean([r["sharpe_ratio"] for r in results])
        avg_dd = np.mean([r["max_drawdown"] for r in results])

        return {
            "strategy": strategy,
            "ticker": ticker,
            "n_splits": n_splits,
            "folds": results,
            "avg_return": round(float(avg_return), 2),
            "avg_sharpe": round(float(avg_sharpe), 4),
            "avg_max_drawdown": round(float(avg_dd), 2),
            "consistency": round(float(len([r for r in results if r["total_return"] > 0]) / len(results) * 100), 1),
        }


# Singleton
backtester = BacktestEngine()
