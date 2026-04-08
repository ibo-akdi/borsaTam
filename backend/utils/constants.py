"""
BIST Ticker Listesi ve Sabitler
"""

# BIST-100 Ticker Listesi (en aktif hisseler)
BIST_100_TICKERS = [
    "AEFES", "AFYON", "AGESA", "AGHOL", "AHGAZ", "AKBNK", "AKCNS", "AKFGY",
    "AKFYE", "AKSA", "AKSEN", "ALARK", "ALBRK", "ALFAS", "ALGYO", "ALKIM",
    "ALTNY", "ANSGR", "ARCLK", "ARDYZ", "ASELS", "ASUZU", "AYDEM", "AYEN",
    "BAGFS", "BASGZ", "BERA", "BFREN", "BIMAS", "BIOEN", "BRISA", "BRSAN",
    "BRYAT", "BTCIM", "BUCIM", "CCOLA", "CIMSA", "CWENE", "DOAS", "DOHOL",
    "ECILC", "EGEEN", "EKGYO", "ENJSA", "ENKAI", "EREGL", "EUPWR", "FROTO",
    "GARAN", "GENIL", "GESAN", "GLYHO", "GOLTS", "GUBRF", "HALKB", "HEKTS",
    "HLGYO", "ISCTR", "ISGYO", "ISKUR", "ISMEN", "IZMDC", "KARSN", "KAYSE",
    "KCHOL", "KLRHO", "KMPUR", "KONTR", "KONYA", "KOZAA", "KOZAL", "KRDMD",
    "KZBGY", "LOGO", "MAVI", "MGROS", "MIATK", "ODAS", "OTKAR", "OYAKC",
    "PEKGY", "PETKM", "PGSUS", "QUAGR", "SAHOL", "SASA", "SELEC", "SISE",
    "SKBNK", "SOKM", "SUNTK", "TATGD", "TAVHL", "TCELL", "THYAO", "TKFEN",
    "TKNSA", "TMSN", "TOASO", "TRGYO", "TTKOM", "TTRAK", "TUKAS", "TUPRS",
    "TURSG", "ULKER", "VAKBN", "VESBE", "VESTL", "YKBNK", "YUNSA", "ZOREN",
]

# BIST-30 (en likit)
BIST_30_TICKERS = [
    "AKBNK", "ARCLK", "ASELS", "BIMAS", "DOHOL", "EKGYO", "ENJSA", "ENKAI",
    "EREGL", "FROTO", "GARAN", "GUBRF", "HALKB", "ISCTR", "KCHOL", "KOZAA",
    "KOZAL", "KRDMD", "MGROS", "PGSUS", "SAHOL", "SASA", "SISE", "TCELL",
    "THYAO", "TKFEN", "TOASO", "TTKOM", "TUPRS", "YKBNK",
]

# Sektör Mapping
SECTOR_MAP = {
    "Bankacılık": ["AKBNK", "GARAN", "HALKB", "ISCTR", "VAKBN", "YKBNK", "ALBRK", "SKBNK"],
    "Havacılık": ["THYAO", "PGSUS", "TAVHL"],
    "Otomotiv": ["FROTO", "TOASO", "DOAS", "OTKAR", "ASUZU"],
    "Enerji": ["AKSEN", "AYDEM", "ENJSA", "ENKAI", "AYEN", "CWENE", "EUPWR", "ZOREN"],
    "Holding": ["KCHOL", "SAHOL", "DOHOL", "AGHOL", "GLYHO"],
    "Demir-Çelik": ["EREGL", "KRDMD", "BRSAN"],
    "Perakende": ["BIMAS", "MGROS", "SOKM", "MAVI"],
    "Petrokimya": ["TUPRS", "PETKM", "SASA"],
    "Telekomünikasyon": ["TCELL", "TTKOM"],
    "Teknoloji": ["ASELS", "LOGO", "ARDYZ"],
    "Madencilik": ["KOZAA", "KOZAL", "IZMDC"],
    "Cam-Seramik": ["SISE", "TRKCM"],
    "Çimento": ["AKCNS", "BTCIM", "BUCIM", "CIMSA"],
    "GYO": ["EKGYO", "HLGYO", "ISGYO", "TRGYO", "ALGYO", "KZBGY", "PEKGY"],
    "Gıda": ["CCOLA", "ULKER", "TATGD", "TUKAS", "SUNTK"],
    "Savunma": ["ASELS"],
    "Sigorta": ["AGESA", "ANSGR", "TURSG"],
    "Gübre-Kimya": ["GUBRF", "HEKTS", "BAGFS", "ALKIM"],
}

# Teknik Analiz Parametreleri
SMA_PERIODS = [5, 10, 20, 50, 100, 200]
EMA_PERIODS = [12, 26, 50, 200]
RSI_PERIOD = 14
MACD_FAST = 12
MACD_SLOW = 26
MACD_SIGNAL = 9
BB_PERIOD = 20
BB_STD = 2
ATR_PERIOD = 14
ADX_PERIOD = 14
STOCH_K = 14
STOCH_D = 3

# Sinyal Ağırlıkları
SIGNAL_WEIGHTS = {
    "technical": 0.40,
    "fundamental": 0.25,
    "ml_prediction": 0.25,
    "sentiment": 0.10,
}

# Risk Parametreleri
RISK_FREE_RATE = 0.45  # Türkiye risksiz faiz oranı (yaklaşık)
TRADING_DAYS_PER_YEAR = 252
COMMISSION_RATE = 0.002  # %0.2

# Timeframes
TIMEFRAMES = {
    "1d": "Günlük",
    "1wk": "Haftalık",
    "1mo": "Aylık",
    "1h": "Saatlik",
    "4h": "4 Saatlik",
}

# Trend Eşikleri
TREND_THRESHOLDS = {
    "strong_up": 25,      # ADX > 25 ve +DI > -DI
    "strong_down": 25,    # ADX > 25 ve -DI > +DI
    "sideways": 20,       # ADX < 20
}
