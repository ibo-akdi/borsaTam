"""
Veri API Endpoint'leri
"""
from fastapi import APIRouter, Query, HTTPException
from typing import Optional
import logging

from core.data_engine import data_engine
from utils.constants import BIST_100_TICKERS, BIST_30_TICKERS, SECTOR_MAP

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/tickers")
async def get_tickers(group: str = Query("bist100", description="bist30 veya bist100")):
    """BIST ticker listesini döndür"""
    if group == "bist30":
        return {"tickers": BIST_30_TICKERS, "count": len(BIST_30_TICKERS)}
    return {"tickers": BIST_100_TICKERS, "count": len(BIST_100_TICKERS)}


@router.get("/sectors")
async def get_sectors():
    """Sektör mapping'ini döndür"""
    return {"sectors": SECTOR_MAP}


@router.get("/stock/{ticker}")
async def get_stock_data(
    ticker: str,
    period: str = Query("1y", description="1mo, 3mo, 6mo, 1y, 2y, 5y, max"),
    interval: str = Query("1d", description="1d, 1wk, 1mo"),
):
    """Hisse OHLCV verilerini çek"""
    try:
        df = data_engine.get_stock_data(ticker.upper(), period=period, interval=interval)
        
        if df.empty:
            raise HTTPException(status_code=404, detail=f"{ticker} için veri bulunamadı")
        
        # DataFrame'i JSON'a çevir
        data = {
            "ticker": ticker.upper(),
            "dates": df.index.strftime("%Y-%m-%d").tolist(),
            "opens": [round(x, 2) for x in df["open"].tolist()],
            "highs": [round(x, 2) for x in df["high"].tolist()],
            "lows": [round(x, 2) for x in df["low"].tolist()],
            "closes": [round(x, 2) for x in df["close"].tolist()],
            "volumes": [int(x) for x in df["volume"].tolist()],
            "count": len(df),
        }
        
        return data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Veri çekme hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stock/{ticker}/info")
async def get_stock_info(ticker: str):
    """Hisse detay bilgilerini çek"""
    try:
        info = data_engine.get_stock_info(ticker.upper())
        if "error" in info:
            raise HTTPException(status_code=404, detail=info["error"])
        return info
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Bilgi hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/market/overview")
async def get_market_overview():
    """Piyasa genel görünümü"""
    try:
        overview = data_engine.get_market_overview()
        return overview
    except Exception as e:
        logger.error(f"Market overview hatası: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/stock/{ticker}/history")
async def get_stock_history(
    ticker: str,
    start: str = Query(..., description="Başlangıç tarihi (YYYY-MM-DD)"),
    end: str = Query(..., description="Bitiş tarihi (YYYY-MM-DD)"),
    interval: str = Query("1d"),
):
    """Tarihsel hisse verilerini çek"""
    try:
        df = data_engine.get_stock_data(
            ticker.upper(), start=start, end=end, interval=interval
        )
        
        if df.empty:
            raise HTTPException(status_code=404, detail=f"{ticker} için veri bulunamadı")
        
        data = {
            "ticker": ticker.upper(),
            "dates": df.index.strftime("%Y-%m-%d").tolist(),
            "opens": [round(x, 2) for x in df["open"].tolist()],
            "highs": [round(x, 2) for x in df["high"].tolist()],
            "lows": [round(x, 2) for x in df["low"].tolist()],
            "closes": [round(x, 2) for x in df["close"].tolist()],
            "volumes": [int(x) for x in df["volume"].tolist()],
        }
        
        return data
        
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"History hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))
