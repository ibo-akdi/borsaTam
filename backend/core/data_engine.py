"""
Veri Motoru — yfinance ile BIST hisse verilerini çekme ve yönetme
"""
import yfinance as yf
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from typing import Optional
import logging

from utils.constants import BIST_100_TICKERS, BIST_30_TICKERS
from utils.helpers import get_ticker_with_suffix

logger = logging.getLogger(__name__)


class DataEngine:
    """BIST veri motoru — yfinance wrapper"""

    def __init__(self):
        self._cache: dict[str, dict] = {}
        self._cache_ttl = 300  # 5 dakika

    def get_stock_data(
        self,
        ticker: str,
        period: str = "1y",
        interval: str = "1d",
        start: Optional[str] = None,
        end: Optional[str] = None,
    ) -> pd.DataFrame:
        """
        Hisse verilerini çek.
        
        Args:
            ticker: BIST ticker (ör: THYAO)
            period: Süre (1d, 5d, 1mo, 3mo, 6mo, 1y, 2y, 5y, max)
            interval: Aralık (1m, 5m, 15m, 30m, 1h, 1d, 1wk, 1mo)
            start: Başlangıç tarihi (YYYY-MM-DD)
            end: Bitiş tarihi (YYYY-MM-DD)
        
        Returns:
            DataFrame: OHLCV verileri
        """
        symbol = get_ticker_with_suffix(ticker)
        
        try:
            stock = yf.Ticker(symbol)
            
            if start and end:
                df = stock.history(start=start, end=end, interval=interval)
            else:
                df = stock.history(period=period, interval=interval)
            
            if df.empty:
                logger.warning(f"Veri bulunamadı: {symbol}")
                return pd.DataFrame()
            
            # Sütun isimlerini standardize et
            df.columns = [c.lower().replace(" ", "_") for c in df.columns]
            
            # Gereksiz sütunları kaldır
            for col in ["dividends", "stock_splits", "capital_gains"]:
                if col in df.columns:
                    df = df.drop(columns=[col])
            
            # Index'i datetime olarak tut
            df.index = pd.to_datetime(df.index)
            df.index = df.index.tz_localize(None)
            
            # Eksik veriyi doldur
            df = df.ffill()
            
            # Ticker sütunu ekle
            df["ticker"] = ticker
            
            return df
            
        except Exception as e:
            logger.error(f"Veri çekme hatası ({symbol}): {e}")
            return pd.DataFrame()

    def get_stock_info(self, ticker: str) -> dict:
        """Hisse detay bilgilerini çek"""
        symbol = get_ticker_with_suffix(ticker)
        
        try:
            stock = yf.Ticker(symbol)
            info = stock.info
            
            return {
                "ticker": ticker,
                "name": info.get("longName", info.get("shortName", ticker)),
                "sector": info.get("sector", "N/A"),
                "industry": info.get("industry", "N/A"),
                "market_cap": info.get("marketCap", 0),
                "pe_ratio": info.get("trailingPE"),
                "forward_pe": info.get("forwardPE"),
                "pb_ratio": info.get("priceToBook"),
                "dividend_yield": info.get("dividendYield"),
                "current_price": info.get("currentPrice", info.get("regularMarketPrice", 0)),
                "previous_close": info.get("previousClose", 0),
                "day_high": info.get("dayHigh", 0),
                "day_low": info.get("dayLow", 0),
                "volume": info.get("volume", 0),
                "avg_volume": info.get("averageVolume", 0),
                "high_52w": info.get("fiftyTwoWeekHigh"),
                "low_52w": info.get("fiftyTwoWeekLow"),
                "beta": info.get("beta"),
                "eps": info.get("trailingEps"),
                "revenue": info.get("totalRevenue"),
                "profit_margin": info.get("profitMargins"),
                "roe": info.get("returnOnEquity"),
                "roa": info.get("returnOnAssets"),
                "debt_to_equity": info.get("debtToEquity"),
                "free_cash_flow": info.get("freeCashflow"),
            }
        except Exception as e:
            logger.error(f"Bilgi çekme hatası ({symbol}): {e}")
            return {"ticker": ticker, "error": str(e)}

    def get_multiple_stocks(
        self,
        tickers: list[str],
        period: str = "1y",
        interval: str = "1d",
    ) -> dict[str, pd.DataFrame]:
        """Birden fazla hissenin verilerini çek"""
        results = {}
        symbols = [get_ticker_with_suffix(t) for t in tickers]
        
        try:
            data = yf.download(
                symbols,
                period=period,
                interval=interval,
                group_by="ticker",
                threads=True,
            )
            
            for i, ticker in enumerate(tickers):
                symbol = symbols[i]
                try:
                    if len(tickers) > 1:
                        df = data[symbol].copy()
                    else:
                        df = data.copy()
                    
                    df.columns = [c.lower().replace(" ", "_") for c in df.columns]
                    df = df.dropna(how="all")
                    df["ticker"] = ticker
                    
                    if not df.empty:
                        results[ticker] = df
                except Exception as e:
                    logger.warning(f"Veri işleme hatası ({ticker}): {e}")
                    
        except Exception as e:
            logger.error(f"Toplu veri çekme hatası: {e}")
            # Fallback: tek tek çek
            for ticker in tickers:
                df = self.get_stock_data(ticker, period, interval)
                if not df.empty:
                    results[ticker] = df
        
        return results

    def get_market_overview(self) -> dict:
        """Piyasa genel görünümü (XU100, XU030, top movers)"""
        overview = {
            "xu100": {},
            "xu030": {},
            "top_gainers": [],
            "top_losers": [],
            "most_active": [],
        }
        
        # BIST-100 endeks
        try:
            xu100 = yf.Ticker("XU100.IS")
            xu100_hist = xu100.history(period="2d")
            if len(xu100_hist) >= 2:
                current = xu100_hist["Close"].iloc[-1]
                prev = xu100_hist["Close"].iloc[-2]
                overview["xu100"] = {
                    "value": float(current),
                    "change": float(current - prev),
                    "change_pct": float((current - prev) / prev * 100),
                }
        except Exception as e:
            logger.error(f"XU100 hatası: {e}")

        # BIST-30 endeks
        try:
            xu030 = yf.Ticker("XU030.IS")
            xu030_hist = xu030.history(period="2d")
            if len(xu030_hist) >= 2:
                current = xu030_hist["Close"].iloc[-1]
                prev = xu030_hist["Close"].iloc[-2]
                overview["xu030"] = {
                    "value": float(current),
                    "change": float(current - prev),
                    "change_pct": float((current - prev) / prev * 100),
                }
        except Exception as e:
            logger.error(f"XU030 hatası: {e}")

        # Top movers: BIST-30 hisselerinden
        try:
            movers = []
            data = self.get_multiple_stocks(BIST_30_TICKERS, period="2d", interval="1d")
            
            for ticker, df in data.items():
                if len(df) >= 2:
                    current = float(df["close"].iloc[-1])
                    prev = float(df["close"].iloc[-2])
                    change_pct = (current - prev) / prev * 100
                    volume = int(df["volume"].iloc[-1]) if "volume" in df.columns else 0
                    movers.append({
                        "ticker": ticker,
                        "price": current,
                        "change": float(current - prev),
                        "change_pct": float(change_pct),
                        "volume": volume,
                    })
            
            movers.sort(key=lambda x: x["change_pct"], reverse=True)
            overview["top_gainers"] = movers[:5]
            overview["top_losers"] = movers[-5:][::-1]
            
            movers.sort(key=lambda x: x["volume"], reverse=True)
            overview["most_active"] = movers[:5]
            
        except Exception as e:
            logger.error(f"Movers hatası: {e}")
        
        return overview


# Singleton instance
data_engine = DataEngine()
