"""
Portföy API Endpoint'leri
"""
from fastapi import APIRouter, Query, HTTPException, Body
from typing import Optional
import logging

from core.portfolio_manager import portfolio_manager
from core.portfolio_optimizer import portfolio_optimizer
from core.data_engine import data_engine
from utils.constants import BIST_30_TICKERS

logger = logging.getLogger(__name__)
router = APIRouter()


# ── Portföy İşlemleri ──

@router.post("/buy")
async def buy_stock(
    ticker: str = Body(...),
    quantity: int = Body(...),
    price: float = Body(...),
    notes: str = Body(""),
):
    """Hisse al"""
    result = portfolio_manager.buy(ticker.upper(), quantity, price, notes=notes)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.post("/sell")
async def sell_stock(
    ticker: str = Body(...),
    quantity: int = Body(...),
    price: float = Body(...),
    notes: str = Body(""),
):
    """Hisse sat"""
    result = portfolio_manager.sell(ticker.upper(), quantity, price, notes=notes)
    if "error" in result:
        raise HTTPException(status_code=400, detail=result["error"])
    return result


@router.get("/holdings")
async def get_holdings():
    """Mevcut pozisyonlar"""
    # Güncel fiyatları çek
    tickers = list(portfolio_manager.holdings.keys())
    current_prices = {}

    for ticker in tickers:
        try:
            df = data_engine.get_stock_data(ticker, period="5d")
            if not df.empty:
                current_prices[ticker] = float(df["close"].iloc[-1])
        except Exception:
            pass

    holdings = portfolio_manager.get_holdings(current_prices)
    return {"holdings": holdings}


@router.get("/summary")
async def get_portfolio_summary():
    """Portföy özet"""
    tickers = list(portfolio_manager.holdings.keys())
    current_prices = {}

    for ticker in tickers:
        try:
            df = data_engine.get_stock_data(ticker, period="5d")
            if not df.empty:
                current_prices[ticker] = float(df["close"].iloc[-1])
        except Exception:
            pass

    summary = portfolio_manager.get_summary(current_prices)
    holdings = portfolio_manager.get_holdings(current_prices)
    trades = portfolio_manager.get_trade_history()

    return {
        "summary": summary,
        "holdings": holdings,
        "recent_trades": trades[-10:],  # Son 10 işlem
    }


@router.get("/trades")
async def get_trades(ticker: Optional[str] = None):
    """İşlem geçmişi"""
    trades = portfolio_manager.get_trade_history(ticker)
    return {"trades": trades, "total": len(trades)}


@router.post("/reset")
async def reset_portfolio(capital: float = Body(100_000)):
    """Portföyü sıfırla"""
    portfolio_manager.reset(capital)
    return {"status": "success", "initial_capital": capital}


# ── Portföy Optimizasyonu ──

@router.post("/optimize")
async def optimize_portfolio(
    tickers: list[str] = Body(...),
    strategy: str = Body("max_sharpe"),
    period: str = Body("1y"),
    max_weight: float = Body(0.30),
):
    """Portföy optimizasyonu"""
    try:
        ticker_list = [t.upper() for t in tickers]

        if strategy == "max_sharpe":
            result = portfolio_optimizer.optimize_max_sharpe(ticker_list, period, max_weight)
        elif strategy == "min_variance":
            result = portfolio_optimizer.optimize_min_variance(ticker_list, period, max_weight)
        elif strategy == "risk_parity":
            result = portfolio_optimizer.optimize_risk_parity(ticker_list, period)
        elif strategy == "equal_weight":
            result = portfolio_optimizer.equal_weight(ticker_list, period)
        else:
            raise HTTPException(status_code=400, detail=f"Bilinmeyen strateji: {strategy}")

        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        return result

    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Optimizasyon hatası: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/compare")
async def compare_strategies(
    tickers: list[str] = Body(...),
    period: str = Body("1y"),
):
    """Tüm stratejileri karşılaştır"""
    try:
        ticker_list = [t.upper() for t in tickers]
        result = portfolio_optimizer.compare_strategies(ticker_list, period)
        return result
    except Exception as e:
        logger.error(f"Karşılaştırma hatası: {e}")
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/frontier")
async def efficient_frontier(
    tickers: list[str] = Body(...),
    period: str = Body("1y"),
    n_points: int = Body(30),
):
    """Efficient frontier hesapla"""
    try:
        ticker_list = [t.upper() for t in tickers]
        result = portfolio_optimizer.efficient_frontier(ticker_list, period, n_points)
        if "error" in result:
            raise HTTPException(status_code=500, detail=result["error"])
        return result
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Frontier hatası: {e}")
        raise HTTPException(status_code=500, detail=str(e))
