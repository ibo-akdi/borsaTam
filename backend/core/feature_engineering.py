"""
Feature Engineering Pipeline — ML modelleri için feature üretimi
"""
import pandas as pd
import numpy as np
from typing import Optional


class FeatureEngineer:
    """Feature engineering pipeline"""

    @staticmethod
    def add_returns(df: pd.DataFrame, periods: list[int] = [1, 5, 10, 20]) -> pd.DataFrame:
        """Getiri features ekle"""
        for p in periods:
            df[f"return_{p}d"] = df["close"].pct_change(p)
            df[f"log_return_{p}d"] = np.log(df["close"] / df["close"].shift(p))
        return df

    @staticmethod
    def add_volatility(df: pd.DataFrame, windows: list[int] = [10, 20, 60]) -> pd.DataFrame:
        """Volatilite features ekle"""
        returns = df["close"].pct_change()
        for w in windows:
            df[f"volatility_{w}d"] = returns.rolling(w).std() * np.sqrt(252)
            df[f"volatility_ewm_{w}d"] = returns.ewm(span=w).std() * np.sqrt(252)
        return df

    @staticmethod
    def add_volume_features(df: pd.DataFrame) -> pd.DataFrame:
        """Volume features ekle"""
        df["volume_sma_20"] = df["volume"].rolling(20).mean()
        df["volume_ratio"] = df["volume"] / df["volume_sma_20"]
        df["volume_change"] = df["volume"].pct_change()
        
        # Money Flow
        typical_price = (df["high"] + df["low"] + df["close"]) / 3
        df["money_flow"] = typical_price * df["volume"]
        df["money_flow_ratio"] = df["money_flow"] / df["money_flow"].rolling(20).mean()
        
        return df

    @staticmethod
    def add_price_features(df: pd.DataFrame) -> pd.DataFrame:
        """Fiyat features ekle"""
        # Mum özellikleri
        df["body_size"] = abs(df["close"] - df["open"]) / df["open"]
        df["upper_shadow"] = (df["high"] - df[["open", "close"]].max(axis=1)) / df["open"]
        df["lower_shadow"] = (df[["open", "close"]].min(axis=1) - df["low"]) / df["open"]
        df["body_ratio"] = (df["close"] - df["open"]) / (df["high"] - df["low"] + 1e-10)
        
        # Range
        df["daily_range"] = (df["high"] - df["low"]) / df["low"]
        df["gap"] = (df["open"] - df["close"].shift(1)) / df["close"].shift(1)
        
        return df

    @staticmethod
    def add_lag_features(df: pd.DataFrame, column: str = "close", lags: list[int] = [1, 2, 3, 5, 10]) -> pd.DataFrame:
        """Lag features ekle"""
        for lag in lags:
            df[f"{column}_lag_{lag}"] = df[column].shift(lag)
        return df

    @staticmethod
    def add_rolling_stats(df: pd.DataFrame, windows: list[int] = [5, 10, 20, 60]) -> pd.DataFrame:
        """Rolling istatistik features ekle"""
        for w in windows:
            df[f"close_sma_{w}"] = df["close"].rolling(w).mean()
            df[f"close_std_{w}"] = df["close"].rolling(w).std()
            df[f"close_skew_{w}"] = df["close"].rolling(w).skew()
            df[f"close_kurt_{w}"] = df["close"].rolling(w).kurt()
            df[f"close_zscore_{w}"] = (df["close"] - df[f"close_sma_{w}"]) / (df[f"close_std_{w}"] + 1e-10)
        return df

    @staticmethod
    def add_momentum_features(df: pd.DataFrame) -> pd.DataFrame:
        """Momentum features ekle"""
        # Rate of Change
        for p in [5, 10, 20]:
            df[f"roc_{p}"] = (df["close"] - df["close"].shift(p)) / df["close"].shift(p)
        
        # Acceleration
        df["acceleration"] = df["close"].pct_change().diff()
        
        # RSI-based momentum
        delta = df["close"].diff()
        gain = delta.where(delta > 0, 0).rolling(14).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(14).mean()
        rs = gain / (loss + 1e-10)
        df["rsi_momentum"] = 100 - (100 / (1 + rs))
        
        return df

    @staticmethod
    def add_target(df: pd.DataFrame, horizon: int = 5, threshold: float = 0.02) -> pd.DataFrame:
        """
        ML hedef değişkeni ekle.
        
        Args:
            horizon: Kaç gün sonrasını tahmin edeceğiz
            threshold: Al/Sat eşiği (%. Ör: 0.02 = %2)
        
        Returns:
            0 = SAT, 1 = TUT, 2 = AL
        """
        future_return = df["close"].shift(-horizon) / df["close"] - 1
        
        conditions = [
            future_return > threshold,   # AL
            future_return < -threshold,  # SAT
        ]
        choices = [2, 0]
        df["target"] = np.select(conditions, choices, default=1)  # TUT
        
        return df

    def build_features(self, df: pd.DataFrame, for_ml: bool = True) -> pd.DataFrame:
        """Tüm feature'ları ekle"""
        df = self.add_returns(df)
        df = self.add_volatility(df)
        df = self.add_volume_features(df)
        df = self.add_price_features(df)
        df = self.add_rolling_stats(df)
        df = self.add_momentum_features(df)
        
        if for_ml:
            df = self.add_lag_features(df)
            df = self.add_target(df)
        
        return df


# Singleton instance
feature_engineer = FeatureEngineer()
