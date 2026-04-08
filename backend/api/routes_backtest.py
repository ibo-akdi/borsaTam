"""
Backtest API Endpoint'leri
"""
from fastapi import APIRouter, Query, HTTPException, Body
from typing import Optional
import logging

from core.backtester import backtester

logger = logging.getLogger(__name__)
router = APIRouter()


@router.get("/strategies")
async def list_strategies():
    """Mevcut stratejileri listele"""
    return {"strategies": backtester.get_strategies()}


@router.post("/run")
async def run_backtest(
    strategy: str = Body(...),
    ticker: str = Body(...),
    start_date: str = Body(...),
    end_date: str = Body(...),
    initial_capital: float = Body(100_000),
    params: Optional[dict] = Body(None),
):
    """Backtest çalıştır"""
    try:
        result = backtester.run(
            strategy=strategy,
            ticker=ticker.upper(),
            start_date=start_date,
            end_date=end_date,
            initial_capital=initial_capital,
            params=params or {},
        )
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Backtest hatası: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/walk-forward")
async def walk_forward(
    strategy: str = Body(...),
    ticker: str = Body(...),
    start_date: str = Body(...),
    end_date: str = Body(...),
    initial_capital: float = Body(100_000),
    params: Optional[dict] = Body(None),
    n_splits: int = Body(4),
):
    """Walk-forward validation"""
    try:
        result = backtester.walk_forward(
            strategy=strategy,
            ticker=ticker.upper(),
            start_date=start_date,
            end_date=end_date,
            initial_capital=initial_capital,
            params=params or {},
            n_splits=n_splits,
        )
        if "error" in result:
            raise HTTPException(status_code=400, detail=result["error"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Walk-forward hatası: {e}")
        raise HTTPException(status_code=500, detail=str(e))
