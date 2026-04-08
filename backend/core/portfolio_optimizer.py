"""
Portföy Optimizasyonu — Markowitz, Risk Parity, Maximum Sharpe, Minimum Variance
"""
import pandas as pd
import numpy as np
from typing import Optional
import logging
from scipy.optimize import minimize

from core.data_engine import data_engine
from utils.constants import RISK_FREE_RATE, TRADING_DAYS_PER_YEAR

logger = logging.getLogger(__name__)


class PortfolioOptimizer:
    """Portföy optimizasyonu"""

    def _get_returns(self, tickers: list[str], period: str = "1y") -> pd.DataFrame:
        """Hisse getirilerini hazırla"""
        data = data_engine.get_multiple_stocks(tickers, period=period)
        returns_dict = {}
        for ticker, df in data.items():
            if not df.empty and "close" in df.columns:
                returns_dict[ticker] = df["close"].pct_change().dropna()

        returns_df = pd.DataFrame(returns_dict).dropna()
        return returns_df

    def _portfolio_stats(
        self, weights: np.ndarray, mean_returns: np.ndarray, cov_matrix: np.ndarray
    ) -> tuple[float, float, float]:
        """Portföy istatistikleri: getiri, risk, sharpe"""
        portfolio_return = np.sum(mean_returns * weights) * TRADING_DAYS_PER_YEAR
        portfolio_std = np.sqrt(np.dot(weights.T, np.dot(cov_matrix * TRADING_DAYS_PER_YEAR, weights)))
        sharpe = (portfolio_return - RISK_FREE_RATE) / portfolio_std if portfolio_std != 0 else 0
        return portfolio_return, portfolio_std, sharpe

    # ── Maximum Sharpe ──

    def optimize_max_sharpe(
        self,
        tickers: list[str],
        period: str = "1y",
        max_weight: float = 0.30,
        min_weight: float = 0.02,
    ) -> dict:
        """Maximum Sharpe Ratio portföyü"""
        returns_df = self._get_returns(tickers, period)
        if returns_df.empty or len(returns_df.columns) < 2:
            return {"error": "Yetersiz veri"}

        available = list(returns_df.columns)
        n = len(available)
        mean_returns = returns_df.mean().values
        cov_matrix = returns_df.cov().values

        def neg_sharpe(weights):
            ret, std, sharpe = self._portfolio_stats(weights, mean_returns, cov_matrix)
            return -sharpe

        constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1}]
        bounds = [(min_weight, max_weight)] * n
        x0 = np.array([1.0 / n] * n)

        result = minimize(neg_sharpe, x0, method="SLSQP", bounds=bounds, constraints=constraints)

        if not result.success:
            logger.warning(f"Max Sharpe optimizasyonu yakınsamadı: {result.message}")

        weights = result.x
        ret, std, sharpe = self._portfolio_stats(weights, mean_returns, cov_matrix)

        return self._format_result(
            "Maximum Sharpe", available, weights, ret, std, sharpe, returns_df
        )

    # ── Minimum Variance ──

    def optimize_min_variance(
        self,
        tickers: list[str],
        period: str = "1y",
        max_weight: float = 0.30,
        min_weight: float = 0.02,
    ) -> dict:
        """Minimum Variance portföyü"""
        returns_df = self._get_returns(tickers, period)
        if returns_df.empty or len(returns_df.columns) < 2:
            return {"error": "Yetersiz veri"}

        available = list(returns_df.columns)
        n = len(available)
        mean_returns = returns_df.mean().values
        cov_matrix = returns_df.cov().values

        def portfolio_variance(weights):
            return np.dot(weights.T, np.dot(cov_matrix * TRADING_DAYS_PER_YEAR, weights))

        constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1}]
        bounds = [(min_weight, max_weight)] * n
        x0 = np.array([1.0 / n] * n)

        result = minimize(portfolio_variance, x0, method="SLSQP", bounds=bounds, constraints=constraints)

        weights = result.x
        ret, std, sharpe = self._portfolio_stats(weights, mean_returns, cov_matrix)

        return self._format_result(
            "Minimum Variance", available, weights, ret, std, sharpe, returns_df
        )

    # ── Risk Parity ──

    def optimize_risk_parity(
        self,
        tickers: list[str],
        period: str = "1y",
    ) -> dict:
        """Risk Parity portföyü (eşit risk katkısı)"""
        returns_df = self._get_returns(tickers, period)
        if returns_df.empty or len(returns_df.columns) < 2:
            return {"error": "Yetersiz veri"}

        available = list(returns_df.columns)
        n = len(available)
        mean_returns = returns_df.mean().values
        cov_matrix = returns_df.cov().values * TRADING_DAYS_PER_YEAR

        def risk_budget_objective(weights):
            portfolio_vol = np.sqrt(np.dot(weights.T, np.dot(cov_matrix, weights)))
            marginal_contribs = np.dot(cov_matrix, weights)
            risk_contribs = weights * marginal_contribs / portfolio_vol
            target_risk = portfolio_vol / n
            return np.sum((risk_contribs - target_risk) ** 2)

        constraints = [{"type": "eq", "fun": lambda w: np.sum(w) - 1}]
        bounds = [(0.01, 0.50)] * n
        x0 = np.array([1.0 / n] * n)

        result = minimize(risk_budget_objective, x0, method="SLSQP", bounds=bounds, constraints=constraints)

        weights = result.x
        ret, std, sharpe = self._portfolio_stats(weights, mean_returns, cov_matrix / TRADING_DAYS_PER_YEAR)

        return self._format_result(
            "Risk Parity", available, weights, ret, std, sharpe, returns_df
        )

    # ── Equal Weight ──

    def equal_weight(self, tickers: list[str], period: str = "1y") -> dict:
        """Eşit ağırlıklı portföy"""
        returns_df = self._get_returns(tickers, period)
        if returns_df.empty:
            return {"error": "Yetersiz veri"}

        available = list(returns_df.columns)
        n = len(available)
        weights = np.array([1.0 / n] * n)
        mean_returns = returns_df.mean().values
        cov_matrix = returns_df.cov().values

        ret, std, sharpe = self._portfolio_stats(weights, mean_returns, cov_matrix)

        return self._format_result(
            "Equal Weight", available, weights, ret, std, sharpe, returns_df
        )

    # ── Efficient Frontier ──

    def efficient_frontier(
        self,
        tickers: list[str],
        period: str = "1y",
        n_points: int = 30,
        max_weight: float = 0.30,
    ) -> dict:
        """Efficient frontier hesapla"""
        returns_df = self._get_returns(tickers, period)
        if returns_df.empty or len(returns_df.columns) < 2:
            return {"error": "Yetersiz veri"}

        available = list(returns_df.columns)
        n = len(available)
        mean_returns = returns_df.mean().values
        cov_matrix = returns_df.cov().values

        # Min ve Max getiri bul
        min_ret = float(mean_returns.min() * TRADING_DAYS_PER_YEAR)
        max_ret = float(mean_returns.max() * TRADING_DAYS_PER_YEAR)
        target_returns = np.linspace(min_ret, max_ret, n_points)

        frontier = []
        for target in target_returns:
            def portfolio_vol(weights):
                return np.sqrt(np.dot(weights.T, np.dot(cov_matrix * TRADING_DAYS_PER_YEAR, weights)))

            constraints = [
                {"type": "eq", "fun": lambda w: np.sum(w) - 1},
                {"type": "eq", "fun": lambda w, t=target: np.sum(mean_returns * w) * TRADING_DAYS_PER_YEAR - t},
            ]
            bounds = [(0.0, max_weight)] * n
            x0 = np.array([1.0 / n] * n)

            try:
                result = minimize(portfolio_vol, x0, method="SLSQP", bounds=bounds, constraints=constraints)
                if result.success:
                    vol = float(result.fun)
                    sharpe = (target - RISK_FREE_RATE) / vol if vol > 0 else 0
                    frontier.append({
                        "return": round(target * 100, 2),
                        "risk": round(vol * 100, 2),
                        "sharpe": round(sharpe, 4),
                    })
            except Exception:
                continue

        return {
            "strategy": "Efficient Frontier",
            "tickers": available,
            "frontier": frontier,
        }

    # ── Karşılaştırma ──

    def compare_strategies(self, tickers: list[str], period: str = "1y") -> dict:
        """Tüm stratejileri karşılaştır"""
        strategies = {}

        for name, func in [
            ("max_sharpe", self.optimize_max_sharpe),
            ("min_variance", self.optimize_min_variance),
            ("risk_parity", self.optimize_risk_parity),
            ("equal_weight", self.equal_weight),
        ]:
            try:
                result = func(tickers, period)
                if "error" not in result:
                    strategies[name] = {
                        "strategy": result["strategy"],
                        "annual_return": result["annual_return"],
                        "annual_risk": result["annual_risk"],
                        "sharpe_ratio": result["sharpe_ratio"],
                        "weights": result["weights"],
                    }
            except Exception as e:
                logger.warning(f"Strateji hatası ({name}): {e}")

        return {"strategies": strategies, "tickers": tickers}

    # ── Yardımcı ──

    def _format_result(
        self, strategy: str, tickers: list[str], weights: np.ndarray,
        ret: float, std: float, sharpe: float, returns_df: pd.DataFrame,
    ) -> dict:
        """Sonuçları formatla"""
        allocation = []
        for i, ticker in enumerate(tickers):
            if weights[i] > 0.005:
                allocation.append({
                    "ticker": ticker,
                    "weight": round(float(weights[i]) * 100, 2),
                })

        allocation.sort(key=lambda x: x["weight"], reverse=True)

        # Korelasyon matrisi
        corr = returns_df[tickers].corr()
        corr_data = {
            "tickers": tickers,
            "matrix": [[round(float(corr.iloc[i, j]), 4) for j in range(len(tickers))] for i in range(len(tickers))],
        }

        return {
            "strategy": strategy,
            "allocation": allocation,
            "weights": {t: round(float(w) * 100, 2) for t, w in zip(tickers, weights) if w > 0.005},
            "annual_return": round(ret * 100, 2),
            "annual_risk": round(std * 100, 2),
            "sharpe_ratio": round(sharpe, 4),
            "correlation": corr_data,
        }


# Singleton
portfolio_optimizer = PortfolioOptimizer()
