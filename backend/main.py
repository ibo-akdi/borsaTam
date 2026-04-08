"""
BIST Algoritmik Trading Platform — FastAPI Entry Point
"""
import sys
import os

# Backend klasörünü path'e ekle
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from contextlib import asynccontextmanager
import logging

from config import settings
from models.database import init_db
from api.routes_data import router as data_router
from api.routes_analysis import router as analysis_router
from api.routes_signals import router as signals_router
from api.routes_portfolio import router as portfolio_router
from api.routes_backtest import router as backtest_router
from api.routes_alerts import router as alerts_router

# Logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(name)s: %(message)s",
)
logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Uygulama başlangıç/bitiş işlemleri"""
    logger.info("🚀 BIST Trading Platform başlatılıyor...")
    await init_db()
    logger.info("✅ Veritabanı hazır")
    yield
    logger.info("👋 Uygulama kapatılıyor...")


# FastAPI App
app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="BIST hisseleri için algoritmik al-sat ve portföy yönetim platformu",
    lifespan=lifespan,
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Routes
app.include_router(data_router, prefix="/api/data", tags=["Veri"])
app.include_router(analysis_router, prefix="/api/analysis", tags=["Analiz"])
app.include_router(signals_router, prefix="/api/signals", tags=["Sinyaller"])
app.include_router(portfolio_router, prefix="/api/portfolio", tags=["Portföy"])
app.include_router(backtest_router, prefix="/api/backtest", tags=["Backtest"])
app.include_router(alerts_router, prefix="/api/alerts", tags=["Alarms"])


@app.get("/")
async def root():
    return {
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "status": "running",
        "docs": "/docs",
    }


@app.get("/api/health")
async def health_check():
    return {"status": "healthy"}


if __name__ == "__main__":
    import uvicorn
    uvicorn.run("main:app", host=settings.HOST, port=settings.PORT, reload=True)
