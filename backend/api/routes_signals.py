"""
Sinyal API Endpoint'leri
"""
from fastapi import APIRouter, Query, HTTPException
from typing import Optional
import logging

from core.signal_generator import signal_generator
from core.ml_models import ml_predictor
from core.fundamental_analysis import fundamental_analyzer
from core.risk_manager import risk_manager
from core.data_engine import data_engine
from core.technical_analysis import technical_analyzer
from utils.constants import BIST_30_TICKERS, BIST_100_TICKERS

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/generate/{ticker}")
async def generate_signal(
    ticker: str,
    period: str = Query("1y"),
):
    """Tek hisse için tam sinyal üret (Teknik + Temel + ML)"""
    try:
        result = signal_generator.generate_signal(ticker.upper(), period=period)
        return result
    except Exception as e:
        logger.error(f"Sinyal üretim hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/quick/{ticker}")
async def quick_signal(ticker: str):
    """Hızlı teknik sinyal (sadece teknik analiz)"""
    try:
        df = data_engine.get_stock_data(ticker.upper(), period="6mo")
        if df.empty or len(df) < 30:
            raise HTTPException(status_code=404, detail=f"{ticker} için yeterli veri yok")

        ta = technical_analyzer.analyze(df)
        score = ta.get("technical_score", 50)

        signal = "AL" if score >= 65 else "SAT" if score <= 35 else "TUT"

        return {
            "ticker": ticker.upper(),
            "signal": signal,
            "score": score,
            "price": ta.get("current_price"),
            "rsi": ta["indicators"].get("rsi_14"),
            "macd_histogram": ta["indicators"].get("macd_histogram"),
            "trend": ta["trend"].get("trend"),
            "adx": ta["trend"].get("adx"),
        }
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Quick signal hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/scan")
async def scan_signals(
    group: str = Query("bist30"),
    quick: bool = Query(True, description="Hızlı tarama (sadece teknik) veya tam tarama"),
    min_score: int = Query(0, description="Minimum skor filtresi"),
):
    """Toplu sinyal taraması"""
    try:
        tickers = BIST_30_TICKERS if group == "bist30" else BIST_100_TICKERS
        results = signal_generator.scan_all(tickers, quick=quick)

        if min_score > 0:
            results = [r for r in results if r.get("score", 0) >= min_score]

        # AL/SAT/TUT sayıları
        buy_count = len([r for r in results if r.get("signal") == "AL"])
        sell_count = len([r for r in results if r.get("signal") == "SAT"])
        hold_count = len([r for r in results if r.get("signal") == "TUT"])

        return {
            "group": group,
            "total": len(results),
            "summary": {
                "buy": buy_count,
                "sell": sell_count,
                "hold": hold_count,
            },
            "results": results,
        }
    except Exception as e:
        logger.error(f"Scan hatası: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/fundamental/{ticker}")
async def get_fundamental(ticker: str):
    """Temel analiz"""
    try:
        result = fundamental_analyzer.analyze(ticker.upper())
        if "error" in result:
            raise HTTPException(status_code=404, detail=result["error"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Fundamental hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/ml/predict/{ticker}")
async def ml_predict(ticker: str):
    """ML tahmin"""
    try:
        result = ml_predictor.predict(ticker.upper())
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ML predict hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/ml/train/{ticker}")
async def ml_train(ticker: str, period: str = Query("2y")):
    """ML model eğitimi"""
    try:
        result = ml_predictor.train(ticker.upper(), period=period)
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"ML train hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/risk/{ticker}")
async def get_risk_analysis(
    ticker: str,
    capital: float = Query(100000),
    risk_per_trade: float = Query(0.02),
):
    """Risk analizi"""
    try:
        df = data_engine.get_stock_data(ticker.upper(), period="6mo")
        if df.empty:
            raise HTTPException(status_code=404, detail=f"{ticker} için veri bulunamadı")

        ta = technical_analyzer.analyze(df)
        current_price = ta.get("current_price", 0)
        atr = ta["indicators"].get("atr", 0)
        supports = ta.get("support_resistance", {}).get("support_levels", [])
        support = supports[-1] if supports else None

        risk = risk_manager.full_risk_analysis(
            current_price=current_price,
            atr=atr,
            support_level=support,
            capital=capital,
            risk_per_trade=risk_per_trade,
        )

        risk["ticker"] = ticker.upper()
        return risk
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Risk hatası ({ticker}): {e}")
        raise HTTPException(status_code=500, detail=str(e))
