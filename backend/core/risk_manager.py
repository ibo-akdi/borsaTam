"""
Risk Yönetimi Modülü — Stop-loss, pozisyon büyüklüğü, VaR/CVaR
"""
import pandas as pd
import numpy as np
from typing import Optional
import logging
from scipy import stats

from utils.constants import COMMISSION_RATE, RISK_FREE_RATE, TRADING_DAYS_PER_YEAR

logger = logging.getLogger(__name__)


class RiskManager:
    """Risk yönetim motoru"""

    # ── Stop-Loss Hesaplama ──

    @staticmethod
    def atr_stop_loss(
        current_price: float,
        atr: float,
        multiplier: float = 2.0,
        direction: str = "long",
    ) -> dict:
        """ATR tabanlı stop-loss"""
        if direction == "long":
            stop = current_price - (atr * multiplier)
            risk_pct = (current_price - stop) / current_price
        else:
            stop = current_price + (atr * multiplier)
            risk_pct = (stop - current_price) / current_price

        return {
            "stop_loss": round(stop, 2),
            "risk_pct": round(risk_pct * 100, 2),
            "method": "ATR",
            "multiplier": multiplier,
        }

    @staticmethod
    def percentage_stop_loss(
        current_price: float,
        pct: float = 0.05,
        direction: str = "long",
    ) -> dict:
        """Yüzde tabanlı stop-loss"""
        if direction == "long":
            stop = current_price * (1 - pct)
        else:
            stop = current_price * (1 + pct)

        return {
            "stop_loss": round(stop, 2),
            "risk_pct": round(pct * 100, 2),
            "method": "percentage",
            "pct": pct,
        }

    @staticmethod
    def support_stop_loss(
        current_price: float,
        support_level: float,
        buffer_pct: float = 0.01,
    ) -> dict:
        """Destek seviyesi tabanlı stop-loss"""
        stop = support_level * (1 - buffer_pct)
        risk_pct = (current_price - stop) / current_price

        return {
            "stop_loss": round(stop, 2),
            "risk_pct": round(risk_pct * 100, 2),
            "method": "support_level",
            "support": support_level,
        }

    # ── Take-Profit ──

    @staticmethod
    def calculate_take_profit(
        entry_price: float,
        stop_loss: float,
        rr_ratios: list[float] = [1.5, 2.0, 3.0],
    ) -> list[dict]:
        """Risk/Reward oranına göre take-profit seviyeleri"""
        risk = abs(entry_price - stop_loss)
        targets = []

        for rr in rr_ratios:
            tp = entry_price + (risk * rr)
            targets.append({
                "rr_ratio": rr,
                "target_price": round(tp, 2),
                "potential_pct": round((tp - entry_price) / entry_price * 100, 2),
            })

        return targets

    # ── Trailing Stop ──

    @staticmethod
    def trailing_stop(
        prices: pd.Series,
        trail_pct: float = 0.05,
    ) -> pd.Series:
        """Trailing stop hesapla"""
        running_max = prices.expanding().max()
        trailing_stop = running_max * (1 - trail_pct)
        return trailing_stop

    # ── Pozisyon Büyüklüğü ──

    @staticmethod
    def fixed_pct_position(
        capital: float,
        risk_per_trade: float,
        entry_price: float,
        stop_loss: float,
    ) -> dict:
        """Sabit yüzde risk ile pozisyon büyüklüğü"""
        risk_amount = capital * risk_per_trade
        risk_per_share = abs(entry_price - stop_loss)

        if risk_per_share == 0:
            return {"shares": 0, "position_value": 0, "risk_amount": 0}

        shares = int(risk_amount / risk_per_share)
        position_value = shares * entry_price
        commission = position_value * COMMISSION_RATE

        return {
            "shares": shares,
            "position_value": round(position_value, 2),
            "risk_amount": round(risk_amount, 2),
            "risk_per_share": round(risk_per_share, 2),
            "commission": round(commission, 2),
            "total_cost": round(position_value + commission, 2),
            "weight": round(position_value / capital * 100, 2),
        }

    @staticmethod
    def kelly_criterion(
        win_rate: float,
        avg_win: float,
        avg_loss: float,
    ) -> dict:
        """Kelly Criterion pozisyon büyüklüğü"""
        if avg_loss == 0:
            return {"kelly_pct": 0, "half_kelly": 0}

        b = avg_win / abs(avg_loss)
        kelly = win_rate - ((1 - win_rate) / b)
        kelly = max(0, kelly)
        half_kelly = kelly / 2

        return {
            "kelly_pct": round(kelly * 100, 2),
            "half_kelly": round(half_kelly * 100, 2),
            "recommendation": f"Sermayenin %{half_kelly * 100:.1f}'ını riskle (Half Kelly)",
        }

    @staticmethod
    def volatility_position(
        capital: float,
        target_risk: float,
        daily_volatility: float,
        entry_price: float,
    ) -> dict:
        """Volatilite tabanlı pozisyon büyüklüğü"""
        if daily_volatility == 0:
            return {"shares": 0, "position_value": 0}

        # Hedef portföy volatilitesi ile uyumlu pozisyon
        position_value = (capital * target_risk) / (daily_volatility * np.sqrt(TRADING_DAYS_PER_YEAR))
        shares = int(position_value / entry_price)

        return {
            "shares": shares,
            "position_value": round(shares * entry_price, 2),
            "daily_volatility": round(daily_volatility * 100, 2),
            "annual_volatility": round(daily_volatility * np.sqrt(TRADING_DAYS_PER_YEAR) * 100, 2),
            "weight": round(shares * entry_price / capital * 100, 2),
        }

    # ── Portföy Risk Metrikleri ──

    @staticmethod
    def calculate_var(
        returns: pd.Series,
        confidence: float = 0.95,
        method: str = "historical",
        portfolio_value: float = 100000,
    ) -> dict:
        """Value at Risk hesapla"""
        if returns.empty:
            return {"var": 0, "cvar": 0}

        if method == "historical":
            var = float(np.percentile(returns.dropna(), (1 - confidence) * 100))
        elif method == "parametric":
            mu = returns.mean()
            sigma = returns.std()
            var = float(stats.norm.ppf(1 - confidence, mu, sigma))
        else:
            var = float(np.percentile(returns.dropna(), (1 - confidence) * 100))

        # CVaR (Expected Shortfall)
        cvar = float(returns[returns <= var].mean()) if len(returns[returns <= var]) > 0 else var

        return {
            "var_pct": round(var * 100, 4),
            "var_amount": round(portfolio_value * abs(var), 2),
            "cvar_pct": round(cvar * 100, 4),
            "cvar_amount": round(portfolio_value * abs(cvar), 2),
            "confidence": confidence,
            "method": method,
        }

    @staticmethod
    def calculate_max_drawdown(equity_curve: pd.Series) -> dict:
        """Maximum drawdown detaylı analiz"""
        peak = equity_curve.expanding().max()
        drawdown = (equity_curve - peak) / peak

        max_dd = float(drawdown.min())
        max_dd_idx = drawdown.idxmin()

        # Drawdown başlangıç ve bitiş
        peak_idx = equity_curve[:max_dd_idx].idxmax() if max_dd_idx is not None else None

        # Recovery
        recovery_idx = None
        if max_dd_idx is not None:
            post_dd = equity_curve[max_dd_idx:]
            recovered = post_dd[post_dd >= equity_curve[peak_idx]] if peak_idx else pd.Series()
            if not recovered.empty:
                recovery_idx = recovered.index[0]

        return {
            "max_drawdown": round(max_dd * 100, 2),
            "peak_date": str(peak_idx) if peak_idx else None,
            "trough_date": str(max_dd_idx) if max_dd_idx else None,
            "recovery_date": str(recovery_idx) if recovery_idx else "Henüz toparlanmadı",
            "current_drawdown": round(float(drawdown.iloc[-1]) * 100, 2) if len(drawdown) > 0 else 0,
        }

    # ── Korelasyon Riski ──

    @staticmethod
    def correlation_risk(returns_dict: dict[str, pd.Series], threshold: float = 0.7) -> dict:
        """Portföy korelasyon riski analizi"""
        if len(returns_dict) < 2:
            return {"high_correlation_pairs": [], "avg_correlation": 0}

        # DataFrame oluştur
        df = pd.DataFrame(returns_dict).dropna()
        if df.empty:
            return {"high_correlation_pairs": [], "avg_correlation": 0}

        corr_matrix = df.corr()

        # Yüksek korelasyon çiftleri
        high_pairs = []
        tickers = list(returns_dict.keys())
        for i in range(len(tickers)):
            for j in range(i + 1, len(tickers)):
                corr_val = float(corr_matrix.iloc[i, j])
                if abs(corr_val) >= threshold:
                    high_pairs.append({
                        "pair": f"{tickers[i]} - {tickers[j]}",
                        "correlation": round(corr_val, 4),
                        "risk": "high" if abs(corr_val) >= 0.85 else "moderate",
                    })

        # Ortalama korelasyon
        upper_triangle = corr_matrix.where(
            np.triu(np.ones(corr_matrix.shape), k=1).astype(bool)
        )
        avg_corr = float(upper_triangle.stack().mean()) if not upper_triangle.stack().empty else 0

        return {
            "high_correlation_pairs": high_pairs,
            "avg_correlation": round(avg_corr, 4),
            "diversification_score": round((1 - abs(avg_corr)) * 100, 1),
        }

    # ── Risk Özeti ──

    def full_risk_analysis(
        self,
        current_price: float,
        atr: float,
        support_level: Optional[float] = None,
        capital: float = 100000,
        risk_per_trade: float = 0.02,
    ) -> dict:
        """Kapsamlı risk analizi"""
        # Stop-loss seçenekleri
        stops = {
            "atr_2x": self.atr_stop_loss(current_price, atr, 2.0),
            "atr_3x": self.atr_stop_loss(current_price, atr, 3.0),
            "pct_3": self.percentage_stop_loss(current_price, 0.03),
            "pct_5": self.percentage_stop_loss(current_price, 0.05),
        }

        if support_level:
            stops["support"] = self.support_stop_loss(current_price, support_level)

        # En uygun stop-loss: ATR 2x
        best_stop = stops["atr_2x"]["stop_loss"]

        # Pozisyon büyüklüğü
        position = self.fixed_pct_position(capital, risk_per_trade, current_price, best_stop)

        # Take-profit
        targets = self.calculate_take_profit(current_price, best_stop)

        return {
            "current_price": current_price,
            "stop_loss_options": stops,
            "recommended_stop": best_stop,
            "position_sizing": position,
            "take_profit_targets": targets,
            "risk_reward_ratios": [t["rr_ratio"] for t in targets],
        }


# Singleton
risk_manager = RiskManager()
