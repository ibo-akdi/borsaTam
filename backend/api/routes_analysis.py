"""
Analiz API Endpoint'leri — Teknik ve temel analiz
"""
from fastapi import APIRouter, Query, HTTPException
from typing import Optional
import logging

from core.data_engine import data_engine
from core.technical_analysis import technical_analyzer
from core.feature_engineering import feature_engineer

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/technical/{ticker}")
async def get_technical_analysis(
    ticker: str,
    period: str = Query("1y", description="Veri periyodu"),
    interval: str = Query("1d", description="Veri aralığı"),
):
    """Hisse için tam teknik analiz"""
    try:
        df = data_engine.get_stock_data(ticker.upper(), period=period, interval=interval)
        
        if df.empty:
            raise HTTPException(status_code=404, detail=f"{ticker} için veri bulunamadı")
        
        analysis = technical_analyzer.analyze(df)
        analysis["ticker"] = ticker.upper()
        
        return analysis
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Teknik analiz hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/indicators/{ticker}")
async def get_indicator_series(
    ticker: str,
    period: str = Query("6mo"),
    interval: str = Query("1d"),
):
    """Tüm indikatör serilerini döndür (grafik için)"""
    try:
        df = data_engine.get_stock_data(ticker.upper(), period=period, interval=interval)
        
        if df.empty:
            raise HTTPException(status_code=404, detail=f"{ticker} için veri bulunamadı")
        
        result_df = technical_analyzer.get_indicator_series(df)
        
        # NaN'ları None'a çevir
        data = {
            "ticker": ticker.upper(),
            "dates": result_df.index.strftime("%Y-%m-%d").tolist(),
        }
        
        # OHLCV
        for col in ["open", "high", "low", "close", "volume"]:
            if col in result_df.columns:
                data[col] = [
                    round(x, 2) if col != "volume" else int(x)
                    for x in result_df[col].fillna(0).tolist()
                ]
        
        # İndikatörler
        indicator_cols = [c for c in result_df.columns if c not in ["open", "high", "low", "close", "volume", "ticker"]]
        for col in indicator_cols:
            values = result_df[col].tolist()
            data[col] = [round(x, 4) if x == x else None for x in values]  # NaN check
        
        return data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"İndikatör hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/support-resistance/{ticker}")
async def get_support_resistance(
    ticker: str,
    period: str = Query("1y"),
):
    """Destek/direnç seviyelerini hesapla"""
    try:
        df = data_engine.get_stock_data(ticker.upper(), period=period)
        
        if df.empty:
            raise HTTPException(status_code=404, detail=f"{ticker} için veri bulunamadı")
        
        sr = technical_analyzer.find_support_resistance(df)
        sr["ticker"] = ticker.upper()
        sr["current_price"] = round(float(df["close"].iloc[-1]), 2)
        
        # Fibonacci seviyeleri
        recent = df.tail(126)
        fib = technical_analyzer.fibonacci_levels(
            float(recent["high"].max()),
            float(recent["low"].min())
        )
        sr["fibonacci"] = fib
        
        return sr
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Destek/direnç hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/trend/{ticker}")
async def get_trend_analysis(ticker: str, period: str = Query("1y")):
    """Trend analizi"""
    try:
        df = data_engine.get_stock_data(ticker.upper(), period=period)
        
        if df.empty:
            raise HTTPException(status_code=404, detail=f"{ticker} için veri bulunamadı")
        
        trend = technical_analyzer.detect_trend(df)
        trend["ticker"] = ticker.upper()
        
        return trend
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Trend hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/features/{ticker}")
async def get_features(
    ticker: str,
    period: str = Query("1y"),
):
    """ML feature'larını hesapla"""
    try:
        df = data_engine.get_stock_data(ticker.upper(), period=period)
        
        if df.empty:
            raise HTTPException(status_code=404, detail=f"{ticker} için veri bulunamadı")
        
        featured_df = feature_engineer.build_features(df, for_ml=False)
        
        # Son 5 günlük feature'lar
        recent = featured_df.tail(5)
        
        return {
            "ticker": ticker.upper(),
            "dates": recent.index.strftime("%Y-%m-%d").tolist(),
            "features": {
                col: [round(x, 4) if x == x else None for x in recent[col].tolist()]
                for col in recent.columns
                if col not in ["ticker"]
            },
        }
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Feature hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/scan")
async def scan_stocks(
    group: str = Query("bist30", description="bist30 veya bist100"),
    min_score: int = Query(60, description="Minimum teknik skor"),
):
    """Tüm hisseleri tara ve teknik skorlarını döndür"""
    from utils.constants import BIST_30_TICKERS, BIST_100_TICKERS
    
    tickers = BIST_30_TICKERS if group == "bist30" else BIST_100_TICKERS
    results = []
    
    for ticker in tickers:
        try:
            df = data_engine.get_stock_data(ticker, period="6mo")
            if df.empty or len(df) < 30:
                continue
            
            analysis = technical_analyzer.analyze(df)
            score = analysis.get("technical_score", 50)
            
            if score >= min_score:
                results.append({
                    "ticker": ticker,
                    "price": analysis["current_price"],
                    "change_pct": analysis["price_change_pct"],
                    "technical_score": score,
                    "rsi": analysis["indicators"].get("rsi_14"),
                    "trend": analysis["trend"]["trend"],
                    "adx": analysis["trend"]["adx"],
                })
        except Exception as e:
            logger.warning(f"Tarama hatası ({ticker}): {e}")
            continue
    
    results.sort(key=lambda x: x["technical_score"], reverse=True)
    
    return {
        "group": group,
        "min_score": min_score,
        "count": len(results),
        "results": results,
    }
