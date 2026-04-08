"""
BIST Algoritmik Trading Platform - Konfigürasyon
"""
from pydantic_settings import BaseSettings
from pathlib import Path
import os


class Settings(BaseSettings):
    # App
    APP_NAME: str = "BIST Algo Trading Platform"
    APP_VERSION: str = "1.0.0"
    DEBUG: bool = True

    # Server
    HOST: str = "0.0.0.0"
    PORT: int = 8000

    # Database
    DATABASE_URL: str = f"sqlite+aiosqlite:///{Path(__file__).parent / 'data' / 'trading.db'}"

    # CORS
    CORS_ORIGINS: list[str] = ["http://localhost:5173", "http://localhost:3000"]

    # yfinance
    YFINANCE_SUFFIX: str = ".IS"
    DEFAULT_PERIOD: str = "1y"
    DEFAULT_INTERVAL: str = "1d"

    # Risk Management
    DEFAULT_RISK_PER_TRADE: float = 0.02  # %2
    MAX_PORTFOLIO_RISK: float = 0.06  # %6
    MAX_POSITION_WEIGHT: float = 0.20  # %20

    # ML
    ML_CONFIDENCE_THRESHOLD: float = 0.6
    LOOKBACK_PERIOD: int = 252  # İş günü

    # Cache
    CACHE_TTL_SECONDS: int = 300  # 5 dakika

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"


settings = Settings()
