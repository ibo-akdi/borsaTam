"""
Pydantic Şemaları — API Request/Response modelleri
"""
from pydantic import BaseModel, Field
from typing import Optional
from datetime import datetime


# ---- Veri Şemaları ----

class StockPriceResponse(BaseModel):
    ticker: str
    date: datetime
    open: float
    high: float
    low: float
    close: float
    adj_close: float
    volume: int

    class Config:
        from_attributes = True


class OHLCVData(BaseModel):
    dates: list[str]
    opens: list[float]
    highs: list[float]
    lows: list[float]
    closes: list[float]
    volumes: list[int]


class StockInfoResponse(BaseModel):
    ticker: str
    name: str = ""
    sector: str = ""
    market_cap: float = 0.0
    pe_ratio: Optional[float] = None
    pb_ratio: Optional[float] = None
    dividend_yield: Optional[float] = None
    current_price: float = 0.0
    day_change: float = 0.0
    day_change_pct: float = 0.0
    volume: int = 0
    avg_volume: int = 0
    high_52w: Optional[float] = None
    low_52w: Optional[float] = None


# ---- Analiz Şemaları ----

class TechnicalIndicators(BaseModel):
    ticker: str
    date: str
    sma_20: Optional[float] = None
    sma_50: Optional[float] = None
    sma_200: Optional[float] = None
    ema_12: Optional[float] = None
    ema_26: Optional[float] = None
    rsi_14: Optional[float] = None
    macd: Optional[float] = None
    macd_signal: Optional[float] = None
    macd_histogram: Optional[float] = None
    bb_upper: Optional[float] = None
    bb_middle: Optional[float] = None
    bb_lower: Optional[float] = None
    atr: Optional[float] = None
    adx: Optional[float] = None
    stoch_k: Optional[float] = None
    stoch_d: Optional[float] = None
    obv: Optional[float] = None
    vwap: Optional[float] = None
    trend: str = "sideways"


class SupportResistance(BaseModel):
    support_levels: list[float]
    resistance_levels: list[float]


class AnalysisResult(BaseModel):
    ticker: str
    technical: TechnicalIndicators
    support_resistance: SupportResistance
    trend: str
    trend_strength: float
    summary: str


# ---- Sinyal Şemaları ----

class SignalResponse(BaseModel):
    id: int
    ticker: str
    signal_type: str
    strength: int
    confidence: float
    price_at_signal: float
    target_price: Optional[float] = None
    stop_loss: Optional[float] = None
    reasoning: Optional[str] = None
    source: str
    created_at: datetime
    is_active: bool

    class Config:
        from_attributes = True


class SignalRequest(BaseModel):
    ticker: str
    timeframe: str = "1d"


# ---- Portföy Şemaları ----

class HoldingResponse(BaseModel):
    ticker: str
    quantity: int
    avg_cost: float
    current_price: float
    unrealized_pnl: float
    weight: float
    pnl_pct: float

    class Config:
        from_attributes = True


class TradeRequest(BaseModel):
    ticker: str
    trade_type: str  # BUY, SELL
    quantity: int
    price: float
    notes: Optional[str] = None


class TradeResponse(BaseModel):
    id: int
    ticker: str
    trade_type: str
    quantity: int
    price: float
    commission: float
    total_cost: float
    executed_at: datetime

    class Config:
        from_attributes = True


class PortfolioSummary(BaseModel):
    total_value: float
    total_cost: float
    total_pnl: float
    total_pnl_pct: float
    holdings_count: int
    cash: float = 0.0


# ---- Backtest Şemaları ----

class BacktestRequest(BaseModel):
    strategy: str
    ticker: Optional[str] = None
    tickers: Optional[list[str]] = None
    start_date: str
    end_date: str
    initial_capital: float = 100000.0
    parameters: Optional[dict] = None


class BacktestResponse(BaseModel):
    strategy_name: str
    ticker: Optional[str] = None
    total_return: float
    sharpe_ratio: float
    max_drawdown: float
    win_rate: float
    total_trades: int
    profit_factor: float
    equity_curve: list[float]
    dates: list[str]
    trades: list[dict]

    class Config:
        from_attributes = True


# ---- Alert Şemaları ----

class AlertRequest(BaseModel):
    ticker: str
    alert_type: str
    condition_value: float
    message: Optional[str] = None


class AlertResponse(BaseModel):
    id: int
    ticker: str
    alert_type: str
    condition_value: float
    is_active: bool
    is_triggered: bool
    triggered_at: Optional[datetime] = None
    created_at: datetime
    message: Optional[str] = None

    class Config:
        from_attributes = True


# ---- Genel Şemalar ----

class APIResponse(BaseModel):
    success: bool = True
    data: Optional[dict] = None
    message: str = ""
    error: Optional[str] = None


class MarketOverview(BaseModel):
    xu100_value: float = 0.0
    xu100_change: float = 0.0
    xu100_change_pct: float = 0.0
    xu030_value: float = 0.0
    xu030_change: float = 0.0
    top_gainers: list[dict] = []
    top_losers: list[dict] = []
    most_active: list[dict] = []
    total_volume: float = 0.0
    market_sentiment: str = "neutral"
