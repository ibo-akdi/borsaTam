# BIST Algoritmik Al-Sat ve Portföy Yönetim Sistemi

## Proje Özeti

BIST (Borsa İstanbul) hisselerini analiz eden, sinyal üreten, portföy yöneten ve backtesting yapabilen kurumsal seviye bir platform. Python/FastAPI backend + React frontend + mikroservis-uyumlu modüler mimari.

---

## Sistem Mimarisi

```mermaid
graph TB
    subgraph "Frontend - React + Vite"
        UI[Dashboard UI]
        Charts[TradingView Charts]
        Portfolio[Portföy Ekranı]
        Signals[Sinyal Paneli]
        Alerts[Alert Yönetimi]
    end

    subgraph "API Gateway - FastAPI"
        API[REST API + WebSocket]
        Auth[Authentication]
        RateLimit[Rate Limiter]
    end

    subgraph "Core Services"
        DataEngine[Veri Motoru]
        TechAnalysis[Teknik Analiz]
        FundAnalysis[Temel Analiz]
        MLEngine[ML/DL Tahmin]
        SignalGen[Sinyal Üretici]
        RiskMgr[Risk Yönetimi]
        PortMgr[Portföy Yönetimi]
        Backtest[Backtesting]
        XAI[Açıklanabilir AI]
        AlertSys[Alert Sistemi]
    end

    subgraph "Data Layer"
        YFinance[yfinance API]
        TCMB[TCMB Verileri]
        NewsAPI[Haber API]
        DB[(SQLite/PostgreSQL)]
        Cache[Redis Cache]
    end

    UI --> API
    Charts --> API
    Portfolio --> API
    Signals --> API
    Alerts --> API

    API --> DataEngine
    API --> TechAnalysis
    API --> FundAnalysis
    API --> MLEngine
    API --> SignalGen
    API --> RiskMgr
    API --> PortMgr
    API --> Backtest
    API --> XAI
    API --> AlertSys

    DataEngine --> YFinance
    DataEngine --> TCMB
    FundAnalysis --> NewsAPI
    DataEngine --> DB
    DataEngine --> Cache
```

---

## Teknoloji Kararları

| Katman | Teknoloji | Gerekçe |
|--------|-----------|---------|
| Backend Framework | **FastAPI** | Async desteği, otomatik OpenAPI docs, WebSocket, yüksek performans |
| Frontend | **React 18 + Vite** | Hızlı build, modern DX, geniş ekosistem |
| Chart Kütüphanesi | **Lightweight Charts (TradingView)** | Profesyonel finansal grafikler, hafif |
| Veritabanı | **SQLite** (dev) / **PostgreSQL** (prod) | SQLite sıfır konfigürasyon, PG ölçeklenebilirlik |
| ML/DL | **scikit-learn, XGBoost, PyTorch** | LSTM/Transformer için PyTorch, klasik ML için sklearn |
| Veri Kaynağı | **yfinance** + **TCMB EVDS** | BIST verileri için ücretsiz ve güvenilir |
| Teknik Analiz | **Custom + ta-lib wrappers** | Tam kontrol, özelleştirilmiş indikatörler |
| NLP | **transformers (HuggingFace)** | Türkçe sentiment modelleri |
| XAI | **SHAP** | Model açıklanabilirlik standardı |
| Task Queue | **Celery + Redis** (opsiyonel) | Async görevler, scheduled jobs |
| State Management | **Zustand** | Hafif, React-uyumlu global state |

---

## Klasör Yapısı

```
sistem/
├── backend/                          # Python Backend
│   ├── main.py                       # FastAPI entry point
│   ├── config.py                     # Konfigürasyon
│   ├── requirements.txt              # Python bağımlılıkları
│   ├── api/                          # API Routes
│   │   ├── __init__.py
│   │   ├── routes_data.py            # Veri endpoint'leri
│   │   ├── routes_analysis.py        # Analiz endpoint'leri
│   │   ├── routes_signals.py         # Sinyal endpoint'leri
│   │   ├── routes_portfolio.py       # Portföy endpoint'leri
│   │   ├── routes_backtest.py        # Backtest endpoint'leri
│   │   └── routes_alerts.py          # Alert endpoint'leri
│   ├── core/                         # Core Business Logic
│   │   ├── __init__.py
│   │   ├── data_engine.py            # Veri toplama ve işleme
│   │   ├── feature_engineering.py    # Feature engineering pipeline
│   │   ├── technical_analysis.py     # Teknik analiz indikatörleri
│   │   ├── fundamental_analysis.py   # Temel analiz
│   │   ├── sentiment_analysis.py     # NLP sentiment
│   │   ├── ml_models.py             # ML/DL tahmin modelleri
│   │   ├── signal_generator.py       # Sinyal üretici
│   │   ├── risk_manager.py           # Risk yönetimi
│   │   ├── portfolio_manager.py      # Portföy yönetimi
│   │   ├── portfolio_optimizer.py    # Portföy optimizasyonu (Markowitz vs.)
│   │   ├── backtester.py             # Backtesting motoru
│   │   ├── xai_engine.py            # Açıklanabilir AI
│   │   └── alert_manager.py         # Alert sistemi
│   ├── models/                       # Database Models
│   │   ├── __init__.py
│   │   ├── database.py               # DB bağlantısı
│   │   └── schemas.py                # Pydantic şemaları
│   ├── utils/                        # Yardımcı modüller
│   │   ├── __init__.py
│   │   ├── constants.py              # Sabitler (BIST ticker listesi vs.)
│   │   └── helpers.py                # Yardımcı fonksiyonlar
│   └── data/                         # Lokal veri deposu
│       └── .gitkeep
├── frontend/                         # React Frontend
│   ├── index.html
│   ├── package.json
│   ├── vite.config.js
│   ├── src/
│   │   ├── main.jsx
│   │   ├── App.jsx
│   │   ├── index.css                 # Global stiller
│   │   ├── components/               # UI bileşenleri
│   │   │   ├── Layout/
│   │   │   │   ├── Sidebar.jsx
│   │   │   │   ├── Header.jsx
│   │   │   │   └── Layout.jsx
│   │   │   ├── Dashboard/
│   │   │   │   ├── DashboardView.jsx
│   │   │   │   ├── MarketOverview.jsx
│   │   │   │   └── QuickStats.jsx
│   │   │   ├── Analysis/
│   │   │   │   ├── StockAnalysis.jsx
│   │   │   │   ├── TechnicalChart.jsx
│   │   │   │   └── FundamentalPanel.jsx
│   │   │   ├── Signals/
│   │   │   │   ├── SignalPanel.jsx
│   │   │   │   └── SignalCard.jsx
│   │   │   ├── Portfolio/
│   │   │   │   ├── PortfolioView.jsx
│   │   │   │   ├── HoldingsTable.jsx
│   │   │   │   └── PerformanceChart.jsx
│   │   │   ├── Backtest/
│   │   │   │   ├── BacktestView.jsx
│   │   │   │   └── BacktestResults.jsx
│   │   │   └── Alerts/
│   │   │       ├── AlertsView.jsx
│   │   │       └── AlertForm.jsx
│   │   ├── hooks/                    # Custom React hooks
│   │   │   └── useApi.js
│   │   ├── store/                    # Zustand store
│   │   │   └── useStore.js
│   │   └── utils/                    # Frontend yardımcıları
│   │       ├── api.js
│   │       └── formatters.js
│   └── public/
└── docs/                             # Dokümantasyon
    └── README.md
```

---

## Modül Detayları ve Proposed Changes

### 1. Veri Katmanı (Data Engine)

#### [NEW] [data_engine.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/data_engine.py)
- **yfinance** ile BIST hisse verilerini çekme (`.IS` suffix ile — ör: `THYAO.IS`)
- OHLCV + Adj Close verileri
- Tarihsel veri indirme (1y, 5y, max)
- Günlük/haftalık/aylık/4 saatlik veri desteği
- Otomatik eksik veri tamamlama (forward-fill, interpolation)
- Dağılım kayması (distribution shift) tespiti: rolling istatistik karşılaştırma
- TCMB EVDS API'den makroekonomik veri çekme (faiz, enflasyon, döviz)

#### [NEW] [feature_engineering.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/feature_engineering.py)
- Returns hesaplama (log returns, pct change)
- Volatilite hesaplama (realized, EWMA)
- Lag features, rolling statistics
- Volume profil analizi
- Teknik indikatör features (RSI, MACD vs. → ML için)
- Non-IID aware feature scaling (expanding window normalization)

---

### 2. Teknik Analiz Modülü

#### [NEW] [technical_analysis.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/technical_analysis.py)

**İndikatörler:**
- SMA (5, 10, 20, 50, 100, 200)
- EMA (12, 26, 50, 200)
- RSI (14, ayarlanabilir)
- MACD (12, 26, 9)
- Bollinger Bands (20, 2σ)
- Stochastic Oscillator
- ATR (Average True Range)
- OBV (On Balance Volume)
- VWAP
- ADX (Average Directional Index)
- Ichimoku Cloud
- Fibonacci Retracements

**Gelişmiş Analiz:**
- **Otomatik Destek/Direnç Tespiti:** Pivot noktaları + kümeleme (DBSCAN) ile seviye tespiti
- **Trend Tespiti:** ADX + EMA eğimi + higher highs/higher lows algoritması → uptrend/downtrend/sideways
- **Multi-Timeframe Analiz:** Günlük + 4H + haftalık uyum skoru

---

### 3. Temel Analiz Modülü

#### [NEW] [fundamental_analysis.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/fundamental_analysis.py)
- F/K, PD/DD, EV/EBITDA hesaplama (yfinance info'dan)
- Gelir büyüme oranı
- ROE, ROA
- Sektör bazlı karşılaştırma (sektör ortalamasına göre rank)
- Temel analiz skoru (composite score)

#### [NEW] [sentiment_analysis.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/sentiment_analysis.py)
- HuggingFace Türkçe sentiment modeli (`savasy/bert-base-turkish-sentiment-cased` vb.)
- RSS/haber başlığı analizi
- Hisse bazlı sentiment skoru
- Makroekonomik sentiment

---

### 4. ML/DL Tahmin Modülü

#### [NEW] [ml_models.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/ml_models.py)

**Modeller:**
1. **XGBoost Classifier:** Al/Sat/Tut sınıflandırma (hızlı, güvenilir baseline)
2. **LSTM (PyTorch):** Zaman serisi fiyat tahmini
3. **Transformer (PyTorch):** Uzun vadeli bağımlılıkları yakalama
4. **Ensemble:** Ağırlıklı oylama ile birleştirme

**Çıktılar:**
- Yön tahmini (yukarı / aşağı / yatay)
- Yüzdelik potansiyel ("Bu hisse %X yükselme potansiyeline sahip")
- Güven skoru (0-100)
- Belirsizlik tahmini (MC Dropout / ensemble variance)

---

### 5. Sinyal Üretim Modülü

#### [NEW] [signal_generator.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/signal_generator.py)
- Teknik + Temel + ML sinyallerini birleştiren ağırlıklı skor sistemi
- AL / SAT / TUT sinyali
- Güç (strength): 1-5 yıldız
- Sinyal gerekçesi (hangi indikatörler tetikledi)
- Multi-timeframe uyum kontrolü

---

### 6. Risk Yönetimi

#### [NEW] [risk_manager.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/risk_manager.py)
- Stop-loss hesaplama (ATR tabanlı, yüzdelik, sabit)
- Take-profit seviyeleri (R/R ratio ile)
- Trailing stop mekanizması
- Pozisyon büyüklüğü: Kelly Criterion, sabit yüzde, volatilite tabanlı
- Portföy seviyesi risk metrikleri: VaR, CVaR
- Maximum drawdown takibi ve alarm
- Korelasyon riski: yüksek korelasyonlu pozisyon uyarısı

---

### 7. Portföy Yönetimi

#### [NEW] [portfolio_manager.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/portfolio_manager.py)
- Portföy durumu (holdings, P&L, weight)
- İşlem geçmişi
- Performans metrikleri: Sharpe, Sortino, Calmar, Alpha, Beta, Information Ratio
- Equity curve
- Günlük/haftalık rebalancing önerileri

#### [NEW] [portfolio_optimizer.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/portfolio_optimizer.py)
- **Mean-Variance (Markowitz):** Efficient frontier hesaplama
- **Risk Parity:** Eşit risk katkısı
- **Minimum Variance:** En düşük volatilite
- **Maximum Sharpe:** Optimal Sharpe noktası
- **Black-Litterman:** Yatırımcı görüşlerini dahil etme
- Constraint'ler: max pozisyon %20, sektör limiti, min hisse sayısı

---

### 8. Backtesting Motoru

#### [NEW] [backtester.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/backtester.py)
- Event-driven backtesting engine
- Gerçekçi maliyetler: komisyon (%0.2), slippage, bid-ask spread simülasyonu
- Walk-forward validation: expanding/sliding window
- Overfitting koruması: out-of-sample test, combinatorial purged CV
- Performans raporu: Sharpe, max drawdown, win rate, profit factor
- Trade-by-trade analiz
- Monte Carlo simülasyonu

---

### 9. Açıklanabilir AI (XAI)

#### [NEW] [xai_engine.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/core/xai_engine.py)
- **SHAP:** Feature importance (global + lokal)
- **Permutation Importance:** Model-agnostik önem sıralaması
- Her sinyal için "neden bu karar verildi?" açıklaması
- Model güvenilirlik skoru (calibration curve)
- Dağılım kayması durumunda güven düşüşü uyarısı

---

### 10. Backend API

#### [NEW] [main.py](file:///c:/Users/acer/OneDrive/Masaüstü/sistem/backend/main.py)
- FastAPI app, CORS, middleware
- WebSocket endpoint (gerçek zamanlı veri)

#### [NEW] API Routes (6 dosya)
- `/api/data/*` — Veri endpoint'leri
- `/api/analysis/*` — Teknik + temel analiz
- `/api/signals/*` — Sinyal listesi, detay
- `/api/portfolio/*` — Portföy CRUD, optimizasyon
- `/api/backtest/*` — Backtest çalıştır, sonuçlar
- `/api/alerts/*` — Alert CRUD

---

### 11. Frontend Dashboard

#### [NEW] React + Vite projesi (`frontend/`)

**Sayfalar:**
1. **Dashboard:** Piyasa özeti, top movers, günün sinyalleri
2. **Hisse Analizi:** TradingView chart + indikatörler + temel veriler + ML tahmini
3. **Sinyal Paneli:** Tüm aktif sinyaller, filtreleme, sıralama
4. **Portföy:** Holdings tablosu, equity curve, performans metrikleri
5. **Backtest:** Strategy seçimi, parametre ayarı, sonuç görselleştirme
6. **Alerts:** Alert oluştur, düzenle, geçmiş

**Tasarım:**
- Koyu tema (trading platformlarına uygun)
- Glassmorphism kartlar
- Yeşil/kırmızı renk kodlaması (alış/satış)
- Smooth animasyonlar
- Responsive layout
- Inter/Roboto font

---

## User Review Required

> [!IMPORTANT]
> **Veritabanı Seçimi:** Başlangıçta SQLite kullanıyorum (sıfır konfigürasyon, hemen çalışır). Production'da PostgreSQL'e geçiş kolay olacak. Onaylıyor musunuz?

> [!IMPORTANT]
> **ML Modelleri:** PyTorch bağımlılığı oldukça büyük (~2GB). Başlangıçta sadece XGBoost ile başlayıp, LSTM/Transformer'ı daha sonra eklemek ister misiniz? Yoksa hepsini birden mi kuralım?

> [!WARNING]
> **Gerçek Zamanlı Veri:** yfinance'ın rate limitleri var. Gerçek zamanlı veri için 15 dakika gecikme olabilir. Bunu kabul ediyor musunuz, yoksa ek bir veri sağlayıcı mı entegre edelim?

> [!IMPORTANT]
> **Sentiment Analysis:** Türkçe NLP modeli (~500MB) indirmek gerekecek. Bunu dahil edelim mi?

---

## Open Questions

1. **Trading hesabı entegrasyonu** istiyor musunuz? (Ör: Interactive Brokers, Midas gibi bir broker API'si ile otomatik emir gönderme)
2. **Kullanıcı authentication** gerekli mi? (Tek kullanıcılı mı, çok kullanıcılı mı?)
3. **BIST hisse kapsamı:** Tüm BIST hisseleri mi, yoksa BIST-30/BIST-100 mü?
4. **Dil tercihi:** Arayüz Türkçe mi, İngilizce mi, yoksa ikisi birden mi?

---

## Geliştirme Roadmap'i

### Faz 1 — Temel Altyapı (İlk Implementasyon) ⬅ ŞİMDİ
- [x] Klasör yapısı oluştur
- [ ] Backend: FastAPI app, config, DB setup
- [ ] Veri motoru: yfinance entegrasyonu, BIST ticker listesi
- [ ] Teknik analiz: Tüm indikatörler
- [ ] API routes: Veri ve analiz endpoint'leri
- [ ] Frontend: Proje kurulumu, layout, dashboard

### Faz 2 — Analiz ve Sinyaller
- [ ] Temel analiz modülü
- [ ] Sinyal üretim motoru
- [ ] ML modelleri (XGBoost baseline)
- [ ] Risk yönetimi
- [ ] Frontend: Hisse analiz ekranı, sinyal paneli

### Faz 3 — Portföy ve Backtest
- [ ] Portföy yönetimi + optimizasyon
- [ ] Backtesting motoru
- [ ] Walk-forward validation
- [ ] Frontend: Portföy ve backtest ekranları

### Faz 4 — Gelişmiş Özellikler
- [ ] LSTM/Transformer modelleri
- [ ] Sentiment analysis (NLP)
- [ ] XAI (SHAP)
- [ ] Alert sistemi
- [ ] WebSocket gerçek zamanlı güncelleme

### Faz 5 — Production Hazırlığı
- [ ] Docker containerization
- [ ] CI/CD pipeline
- [ ] Monitoring ve logging
- [ ] Performance optimizasyonu
- [ ] Dokümantasyon

---

## Verification Plan

### Automated Tests
- Backend: `pytest` ile unit test'ler (her core modül için)
- API: FastAPI TestClient ile endpoint testleri
- Frontend: Tarayıcıda UI doğrulama

### Manual Verification
- yfinance'dan veri çekme doğrulama
- İndikatör hesaplama doğruluğu (bilinen değerlerle karşılaştırma)
- Frontend'de grafik ve veri görselleştirme kontrolü
- Backtest sonuçlarının mantıksal tutarlılığı
