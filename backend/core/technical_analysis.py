"""
Teknik Analiz Modülü — Tüm indikatörler ve gelişmiş analiz
"""
import pandas as pd
import numpy as np
from typing import Optional
import logging

logger = logging.getLogger(__name__)


class TechnicalAnalyzer:
    """Teknik analiz indikatörleri ve strateji sinyalleri"""

    # ── Trend İndikatörleri ──

    @staticmethod
    def sma(series: pd.Series, period: int) -> pd.Series:
        """Simple Moving Average"""
        return series.rolling(window=period).mean()

    @staticmethod
    def ema(series: pd.Series, period: int) -> pd.Series:
        """Exponential Moving Average"""
        return series.ewm(span=period, adjust=False).mean()

    @staticmethod
    def wma(series: pd.Series, period: int) -> pd.Series:
        """Weighted Moving Average"""
        weights = np.arange(1, period + 1)
        return series.rolling(period).apply(lambda x: np.dot(x, weights) / weights.sum(), raw=True)

    # ── Momentum İndikatörleri ──

    @staticmethod
    def rsi(series: pd.Series, period: int = 14) -> pd.Series:
        """Relative Strength Index"""
        delta = series.diff()
        gain = delta.where(delta > 0, 0).rolling(window=period).mean()
        loss = (-delta.where(delta < 0, 0)).rolling(window=period).mean()
        rs = gain / (loss + 1e-10)
        return 100 - (100 / (1 + rs))

    @staticmethod
    def stochastic(
        high: pd.Series, low: pd.Series, close: pd.Series,
        k_period: int = 14, d_period: int = 3
    ) -> tuple[pd.Series, pd.Series]:
        """Stochastic Oscillator (%K, %D)"""
        lowest_low = low.rolling(k_period).min()
        highest_high = high.rolling(k_period).max()
        k = 100 * (close - lowest_low) / (highest_high - lowest_low + 1e-10)
        d = k.rolling(d_period).mean()
        return k, d

    @staticmethod
    def macd(
        series: pd.Series,
        fast: int = 12, slow: int = 26, signal: int = 9
    ) -> tuple[pd.Series, pd.Series, pd.Series]:
        """MACD (Line, Signal, Histogram)"""
        ema_fast = series.ewm(span=fast, adjust=False).mean()
        ema_slow = series.ewm(span=slow, adjust=False).mean()
        macd_line = ema_fast - ema_slow
        signal_line = macd_line.ewm(span=signal, adjust=False).mean()
        histogram = macd_line - signal_line
        return macd_line, signal_line, histogram

    @staticmethod
    def cci(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 20) -> pd.Series:
        """Commodity Channel Index"""
        tp = (high + low + close) / 3
        sma_tp = tp.rolling(period).mean()
        mad = tp.rolling(period).apply(lambda x: np.abs(x - x.mean()).mean(), raw=True)
        return (tp - sma_tp) / (0.015 * mad + 1e-10)

    @staticmethod
    def williams_r(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Williams %R"""
        highest_high = high.rolling(period).max()
        lowest_low = low.rolling(period).min()
        return -100 * (highest_high - close) / (highest_high - lowest_low + 1e-10)

    # ── Volatilite İndikatörleri ──

    @staticmethod
    def bollinger_bands(
        series: pd.Series, period: int = 20, std_dev: float = 2.0
    ) -> tuple[pd.Series, pd.Series, pd.Series]:
        """Bollinger Bands (Upper, Middle, Lower)"""
        middle = series.rolling(period).mean()
        std = series.rolling(period).std()
        upper = middle + (std_dev * std)
        lower = middle - (std_dev * std)
        return upper, middle, lower

    @staticmethod
    def atr(high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14) -> pd.Series:
        """Average True Range"""
        tr1 = high - low
        tr2 = abs(high - close.shift(1))
        tr3 = abs(low - close.shift(1))
        true_range = pd.concat([tr1, tr2, tr3], axis=1).max(axis=1)
        return true_range.rolling(period).mean()

    @staticmethod
    def keltner_channels(
        high: pd.Series, low: pd.Series, close: pd.Series,
        ema_period: int = 20, atr_period: int = 10, multiplier: float = 2.0
    ) -> tuple[pd.Series, pd.Series, pd.Series]:
        """Keltner Channels"""
        middle = close.ewm(span=ema_period, adjust=False).mean()
        tr = pd.concat([
            high - low,
            abs(high - close.shift(1)),
            abs(low - close.shift(1))
        ], axis=1).max(axis=1)
        atr_val = tr.rolling(atr_period).mean()
        upper = middle + multiplier * atr_val
        lower = middle - multiplier * atr_val
        return upper, middle, lower

    # ── Volume İndikatörleri ──

    @staticmethod
    def obv(close: pd.Series, volume: pd.Series) -> pd.Series:
        """On Balance Volume"""
        direction = np.where(close > close.shift(1), 1, np.where(close < close.shift(1), -1, 0))
        return (volume * direction).cumsum()

    @staticmethod
    def vwap(high: pd.Series, low: pd.Series, close: pd.Series, volume: pd.Series) -> pd.Series:
        """Volume Weighted Average Price"""
        typical_price = (high + low + close) / 3
        cum_tp_vol = (typical_price * volume).cumsum()
        cum_vol = volume.cumsum()
        return cum_tp_vol / (cum_vol + 1e-10)

    @staticmethod
    def mfi(
        high: pd.Series, low: pd.Series, close: pd.Series,
        volume: pd.Series, period: int = 14
    ) -> pd.Series:
        """Money Flow Index"""
        typical_price = (high + low + close) / 3
        money_flow = typical_price * volume
        
        delta = typical_price.diff()
        positive_flow = money_flow.where(delta > 0, 0).rolling(period).sum()
        negative_flow = money_flow.where(delta <= 0, 0).rolling(period).sum()
        
        mf_ratio = positive_flow / (negative_flow + 1e-10)
        return 100 - (100 / (1 + mf_ratio))

    # ── Trend Gücü ──

    @staticmethod
    def adx(
        high: pd.Series, low: pd.Series, close: pd.Series, period: int = 14
    ) -> tuple[pd.Series, pd.Series, pd.Series]:
        """Average Directional Index (ADX, +DI, -DI)"""
        tr = pd.concat([
            high - low,
            abs(high - close.shift(1)),
            abs(low - close.shift(1))
        ], axis=1).max(axis=1)
        
        plus_dm = high.diff()
        minus_dm = -low.diff()
        
        plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
        minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0)
        
        atr_val = tr.rolling(period).mean()
        plus_di = 100 * (plus_dm.rolling(period).mean() / (atr_val + 1e-10))
        minus_di = 100 * (minus_dm.rolling(period).mean() / (atr_val + 1e-10))
        
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di + 1e-10)
        adx_val = dx.rolling(period).mean()
        
        return adx_val, plus_di, minus_di

    # ── Ichimoku Cloud ──

    @staticmethod
    def ichimoku(
        high: pd.Series, low: pd.Series, close: pd.Series,
        tenkan: int = 9, kijun: int = 26, senkou_b: int = 52
    ) -> dict[str, pd.Series]:
        """Ichimoku Cloud"""
        tenkan_sen = (high.rolling(tenkan).max() + low.rolling(tenkan).min()) / 2
        kijun_sen = (high.rolling(kijun).max() + low.rolling(kijun).min()) / 2
        senkou_a = ((tenkan_sen + kijun_sen) / 2).shift(kijun)
        senkou_b_val = ((high.rolling(senkou_b).max() + low.rolling(senkou_b).min()) / 2).shift(kijun)
        chikou = close.shift(-kijun)
        
        return {
            "tenkan_sen": tenkan_sen,
            "kijun_sen": kijun_sen,
            "senkou_a": senkou_a,
            "senkou_b": senkou_b_val,
            "chikou_span": chikou,
        }

    # ── Fibonacci Retracements ──

    @staticmethod
    def fibonacci_levels(high_price: float, low_price: float) -> dict[str, float]:
        """Fibonacci retracement seviyeleri"""
        diff = high_price - low_price
        return {
            "0.0%": high_price,
            "23.6%": high_price - 0.236 * diff,
            "38.2%": high_price - 0.382 * diff,
            "50.0%": high_price - 0.5 * diff,
            "61.8%": high_price - 0.618 * diff,
            "78.6%": high_price - 0.786 * diff,
            "100.0%": low_price,
        }

    # ── Destek / Direnç Tespiti ──

    @staticmethod
    def find_support_resistance(
        df: pd.DataFrame, window: int = 20, num_levels: int = 5
    ) -> dict[str, list[float]]:
        """Pivotlara dayalı destek/direnç seviyeleri"""
        pivots_high = df["high"].rolling(window, center=True).max()
        pivots_low = df["low"].rolling(window, center=True).min()
        
        # Yükseklerin en sık tekrar ettiği seviyeleri bul
        current_price = float(df["close"].iloc[-1])
        
        highs = df["high"].values
        lows = df["low"].values
        
        # Basit kümeleme
        def cluster_levels(levels, tolerance=0.02):
            levels = sorted(levels)
            clusters = []
            current_cluster = [levels[0]]
            
            for i in range(1, len(levels)):
                if abs(levels[i] - current_cluster[-1]) / current_cluster[-1] < tolerance:
                    current_cluster.append(levels[i])
                else:
                    clusters.append(np.mean(current_cluster))
                    current_cluster = [levels[i]]
            clusters.append(np.mean(current_cluster))
            return clusters
        
        # Pivot noktaları
        pivot_highs = []
        pivot_lows = []
        
        for i in range(window, len(df) - window):
            if highs[i] == max(highs[i - window:i + window + 1]):
                pivot_highs.append(highs[i])
            if lows[i] == min(lows[i - window:i + window + 1]):
                pivot_lows.append(lows[i])
        
        support = []
        resistance = []
        
        if pivot_lows:
            all_supports = cluster_levels(pivot_lows)
            support = [s for s in all_supports if s < current_price][-num_levels:]
        
        if pivot_highs:
            all_resistances = cluster_levels(pivot_highs)
            resistance = [r for r in all_resistances if r > current_price][:num_levels]
        
        return {
            "support_levels": [round(s, 2) for s in support],
            "resistance_levels": [round(r, 2) for r in resistance],
        }

    # ── Trend Tespiti ──

    @staticmethod
    def detect_trend(df: pd.DataFrame) -> dict:
        """Trend analizi"""
        close = df["close"]
        
        # EMA eğimi
        ema_20 = close.ewm(span=20, adjust=False).mean()
        ema_50 = close.ewm(span=50, adjust=False).mean()
        ema_200 = close.ewm(span=200, adjust=False).mean()
        
        ema_20_slope = (ema_20.iloc[-1] - ema_20.iloc[-5]) / ema_20.iloc[-5] if len(ema_20) > 5 else 0
        
        # ADX
        tr = pd.concat([
            df["high"] - df["low"],
            abs(df["high"] - close.shift(1)),
            abs(df["low"] - close.shift(1))
        ], axis=1).max(axis=1)
        
        plus_dm = df["high"].diff()
        minus_dm = -df["low"].diff()
        plus_dm = plus_dm.where((plus_dm > minus_dm) & (plus_dm > 0), 0)
        minus_dm = minus_dm.where((minus_dm > plus_dm) & (minus_dm > 0), 0)
        
        atr_val = tr.rolling(14).mean()
        plus_di = 100 * (plus_dm.rolling(14).mean() / (atr_val + 1e-10))
        minus_di = 100 * (minus_dm.rolling(14).mean() / (atr_val + 1e-10))
        dx = 100 * abs(plus_di - minus_di) / (plus_di + minus_di + 1e-10)
        adx_val = float(dx.rolling(14).mean().iloc[-1]) if len(dx) > 14 else 0
        
        # Higher highs / Higher lows analizi
        recent = df.tail(20)
        highs = recent["high"]
        lows = recent["low"]
        
        hh = all(highs.iloc[i] > highs.iloc[i-5] for i in range(5, len(highs), 5) if i < len(highs))
        hl = all(lows.iloc[i] > lows.iloc[i-5] for i in range(5, len(lows), 5) if i < len(lows))
        
        # Trend belirleme
        current_close = float(close.iloc[-1])
        ema_20_val = float(ema_20.iloc[-1]) if len(ema_20) > 0 else current_close
        ema_50_val = float(ema_50.iloc[-1]) if len(ema_50) > 0 else current_close
        ema_200_val = float(ema_200.iloc[-1]) if len(ema_200) > 0 else current_close
        
        trend = "sideways"
        strength = adx_val
        
        if current_close > ema_20_val > ema_50_val and ema_20_slope > 0:
            trend = "uptrend"
        elif current_close < ema_20_val < ema_50_val and ema_20_slope < 0:
            trend = "downtrend"
        
        if adx_val > 25:
            trend = f"strong_{trend}" if trend != "sideways" else trend
        
        return {
            "trend": trend,
            "strength": round(strength, 2),
            "ema_20": round(ema_20_val, 2),
            "ema_50": round(ema_50_val, 2),
            "ema_200": round(ema_200_val, 2),
            "adx": round(adx_val, 2),
            "ema_slope": round(ema_20_slope * 100, 4),
            "higher_highs": hh,
            "higher_lows": hl,
        }

    # ── Tam Analiz ──

    def analyze(self, df: pd.DataFrame) -> dict:
        """Tüm indikatörleri hesapla ve özetle"""
        if df.empty or len(df) < 30:
            return {"error": "Yetersiz veri"}

        close = df["close"]
        high = df["high"]
        low = df["low"]
        volume = df["volume"]

        # İndikatörler
        rsi_val = self.rsi(close)
        macd_line, macd_sig, macd_hist = self.macd(close)
        bb_upper, bb_middle, bb_lower = self.bollinger_bands(close)
        atr_val = self.atr(high, low, close)
        adx_val, plus_di, minus_di = self.adx(high, low, close)
        stoch_k, stoch_d = self.stochastic(high, low, close)
        obv_val = self.obv(close, volume)
        vwap_val = self.vwap(high, low, close, volume)

        # Destek/Direnç
        sr = self.find_support_resistance(df)

        # Trend
        trend_info = self.detect_trend(df)

        # Fibonacci (son 6 ayın high-low'u)
        recent = df.tail(126)
        fib = self.fibonacci_levels(float(recent["high"].max()), float(recent["low"].min()))

        # Son değerler
        idx = -1
        result = {
            "indicators": {
                "sma_20": round(float(self.sma(close, 20).iloc[idx]), 2) if len(close) >= 20 else None,
                "sma_50": round(float(self.sma(close, 50).iloc[idx]), 2) if len(close) >= 50 else None,
                "sma_200": round(float(self.sma(close, 200).iloc[idx]), 2) if len(close) >= 200 else None,
                "ema_12": round(float(self.ema(close, 12).iloc[idx]), 2),
                "ema_26": round(float(self.ema(close, 26).iloc[idx]), 2),
                "rsi_14": round(float(rsi_val.iloc[idx]), 2),
                "macd": round(float(macd_line.iloc[idx]), 4),
                "macd_signal": round(float(macd_sig.iloc[idx]), 4),
                "macd_histogram": round(float(macd_hist.iloc[idx]), 4),
                "bb_upper": round(float(bb_upper.iloc[idx]), 2),
                "bb_middle": round(float(bb_middle.iloc[idx]), 2),
                "bb_lower": round(float(bb_lower.iloc[idx]), 2),
                "atr": round(float(atr_val.iloc[idx]), 2),
                "adx": round(float(adx_val.iloc[idx]), 2) if not pd.isna(adx_val.iloc[idx]) else None,
                "plus_di": round(float(plus_di.iloc[idx]), 2) if not pd.isna(plus_di.iloc[idx]) else None,
                "minus_di": round(float(minus_di.iloc[idx]), 2) if not pd.isna(minus_di.iloc[idx]) else None,
                "stoch_k": round(float(stoch_k.iloc[idx]), 2),
                "stoch_d": round(float(stoch_d.iloc[idx]), 2),
                "obv": float(obv_val.iloc[idx]),
                "vwap": round(float(vwap_val.iloc[idx]), 2),
            },
            "support_resistance": sr,
            "trend": trend_info,
            "fibonacci": fib,
            "current_price": round(float(close.iloc[idx]), 2),
            "price_change": round(float(close.iloc[idx] - close.iloc[-2]), 2) if len(close) >= 2 else 0,
            "price_change_pct": round(float((close.iloc[idx] - close.iloc[-2]) / close.iloc[-2] * 100), 2) if len(close) >= 2 else 0,
        }

        # Skor: Teknik analiz puanı (0-100)
        score = self._calculate_technical_score(result["indicators"])
        result["technical_score"] = score

        return result

    def _calculate_technical_score(self, indicators: dict) -> int:
        """Teknik analiz puanı hesapla (0-100, 50 = nötr)"""
        score = 50  # Nötr başla

        rsi = indicators.get("rsi_14")
        if rsi:
            if rsi < 30:
                score += 15  # Aşırı satım → AL sinyali
            elif rsi < 40:
                score += 8
            elif rsi > 70:
                score -= 15  # Aşırı alım → SAT sinyali
            elif rsi > 60:
                score -= 8

        # MACD
        macd_hist = indicators.get("macd_histogram")
        if macd_hist:
            if macd_hist > 0:
                score += 10
            else:
                score -= 10

        # Bollinger Bands pozisyonu
        bb_upper = indicators.get("bb_upper")
        bb_lower = indicators.get("bb_lower")
        bb_middle = indicators.get("bb_middle")
        if bb_upper and bb_lower and bb_middle:
            # Fiyat BB alt bandına yakınsa → AL
            pass  # Fiyat bilgisi burada yok, analyze içinde hesaplanır

        # ADX trend gücü
        adx = indicators.get("adx")
        plus_di = indicators.get("plus_di")
        minus_di = indicators.get("minus_di")
        if adx and plus_di and minus_di:
            if adx > 25:
                if plus_di > minus_di:
                    score += 12
                else:
                    score -= 12

        # Stochastic
        stoch_k = indicators.get("stoch_k")
        if stoch_k:
            if stoch_k < 20:
                score += 10
            elif stoch_k > 80:
                score -= 10

        return max(0, min(100, score))

    def get_indicator_series(self, df: pd.DataFrame) -> pd.DataFrame:
        """Tüm indikatörleri DataFrame olarak döndür (grafik için)"""
        close = df["close"]
        high = df["high"]
        low = df["low"]
        volume = df["volume"]
        
        result = df.copy()
        
        # SMA'lar
        for p in [20, 50, 200]:
            if len(close) >= p:
                result[f"sma_{p}"] = self.sma(close, p)
        
        # EMA'lar
        for p in [12, 26]:
            result[f"ema_{p}"] = self.ema(close, p)
        
        # RSI
        result["rsi_14"] = self.rsi(close)
        
        # MACD
        macd_line, macd_sig, macd_hist = self.macd(close)
        result["macd"] = macd_line
        result["macd_signal"] = macd_sig
        result["macd_histogram"] = macd_hist
        
        # Bollinger
        bb_upper, bb_middle, bb_lower = self.bollinger_bands(close)
        result["bb_upper"] = bb_upper
        result["bb_middle"] = bb_middle
        result["bb_lower"] = bb_lower
        
        # ATR
        result["atr"] = self.atr(high, low, close)
        
        # Volume
        result["obv"] = self.obv(close, volume)
        
        return result


# Singleton instance
technical_analyzer = TechnicalAnalyzer()
