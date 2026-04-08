"""
Yardımcı fonksiyonlar
"""
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional


def format_number(value: float, decimals: int = 2) -> str:
    """Sayıyı formatla (binlik ayırıcı ile)"""
    if abs(value) >= 1_000_000_000:
        return f"{value / 1_000_000_000:.{decimals}f}B"
    elif abs(value) >= 1_000_000:
        return f"{value / 1_000_000:.{decimals}f}M"
    elif abs(value) >= 1_000:
        return f"{value / 1_000:.{decimals}f}K"
    return f"{value:.{decimals}f}"


def format_percentage(value: float, decimals: int = 2) -> str:
    """Yüzde formatla"""
    return f"{value * 100:.{decimals}f}%"


def calculate_returns(prices: pd.Series, method: str = "simple") -> pd.Series:
    """Getiri hesapla"""
    if method == "log":
        return np.log(prices / prices.shift(1))
    return prices.pct_change()


def calculate_sharpe_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.45,
    periods_per_year: int = 252,
) -> float:
    """Sharpe Ratio hesapla"""
    if returns.std() == 0:
        return 0.0
    daily_rf = (1 + risk_free_rate) ** (1 / periods_per_year) - 1
    excess_returns = returns - daily_rf
    return float(np.sqrt(periods_per_year) * excess_returns.mean() / excess_returns.std())


def calculate_max_drawdown(equity_curve: pd.Series) -> tuple[float, int]:
    """Maximum drawdown hesapla, (drawdown, süre) döndür"""
    peak = equity_curve.expanding().max()
    drawdown = (equity_curve - peak) / peak
    max_dd = float(drawdown.min())
    # Drawdown süresi
    dd_duration = 0
    current_duration = 0
    for i in range(1, len(drawdown)):
        if drawdown.iloc[i] < 0:
            current_duration += 1
            dd_duration = max(dd_duration, current_duration)
        else:
            current_duration = 0
    return max_dd, dd_duration


def calculate_sortino_ratio(
    returns: pd.Series,
    risk_free_rate: float = 0.45,
    periods_per_year: int = 252,
) -> float:
    """Sortino Ratio hesapla"""
    daily_rf = (1 + risk_free_rate) ** (1 / periods_per_year) - 1
    excess_returns = returns - daily_rf
    downside_returns = excess_returns[excess_returns < 0]
    if len(downside_returns) == 0 or downside_returns.std() == 0:
        return 0.0
    return float(np.sqrt(periods_per_year) * excess_returns.mean() / downside_returns.std())


def get_ticker_with_suffix(ticker: str, suffix: str = ".IS") -> str:
    """Ticker'a BIST suffix ekle"""
    if not ticker.endswith(suffix):
        return f"{ticker}{suffix}"
    return ticker


def safe_divide(numerator: float, denominator: float, default: float = 0.0) -> float:
    """Güvenli bölme"""
    if denominator == 0 or pd.isna(denominator):
        return default
    return numerator / denominator


def get_date_range(period: str = "1y") -> tuple[datetime, datetime]:
    """Period string'den tarih aralığı al"""
    end = datetime.now()
    period_map = {
        "1mo": timedelta(days=30),
        "3mo": timedelta(days=90),
        "6mo": timedelta(days=180),
        "1y": timedelta(days=365),
        "2y": timedelta(days=730),
        "5y": timedelta(days=1825),
    }
    delta = period_map.get(period, timedelta(days=365))
    start = end - delta
    return start, end


def classify_trend(adx: float, plus_di: float, minus_di: float) -> str:
    """ADX ve DI'ye göre trend sınıflandır"""
    if adx > 25:
        if plus_di > minus_di:
            return "strong_uptrend"
        else:
            return "strong_downtrend"
    elif adx > 20:
        if plus_di > minus_di:
            return "weak_uptrend"
        else:
            return "weak_downtrend"
    return "sideways"
