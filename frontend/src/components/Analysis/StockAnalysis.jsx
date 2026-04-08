import { useEffect, useRef } from 'react';
import { BarChart3, TrendingUp, TrendingDown, Activity, Target, Layers } from 'lucide-react';
import useStore from '../../store/useStore';
import { formatNumber, formatPercent, getRSIStatus, getTrendLabel, getTrendBadgeClass, getScoreColor } from '../../utils/formatters';
import TechnicalChart from './TechnicalChart';
import './StockAnalysis.css';

export default function StockAnalysis() {
  const {
    selectedTicker, setSelectedTicker,
    technicalAnalysis, fetchTechnicalAnalysis,
    stockData, fetchStockData,
    stockInfo, fetchStockInfo,
    tickers, fetchTickers,
    isLoading
  } = useStore();

  useEffect(() => {
    fetchTickers('bist30');
  }, []);

  useEffect(() => {
    if (selectedTicker) {
      fetchTechnicalAnalysis(selectedTicker);
      fetchStockData(selectedTicker);
      fetchStockInfo(selectedTicker);
    }
  }, [selectedTicker]);

  const ta = technicalAnalysis;
  const indicators = ta?.indicators || {};
  const trend = ta?.trend || {};
  const sr = ta?.support_resistance || {};
  const fib = ta?.fibonacci || {};

  return (
    <div className="stock-analysis">
      {/* Top Bar */}
      <div className="analysis-topbar">
        <div className="ticker-big">
          <select
            className="input ticker-select"
            value={selectedTicker}
            onChange={(e) => setSelectedTicker(e.target.value)}
          >
            {tickers.map(t => (
              <option key={t} value={t}>{t}</option>
            ))}
          </select>
          {ta && (
            <div className="ticker-price-info">
              <span className="analysis-price font-mono">₺{formatNumber(ta.current_price)}</span>
              <span className={`stat-change ${ta.price_change_pct >= 0 ? 'positive' : 'negative'}`}>
                {ta.price_change_pct >= 0 ? <TrendingUp size={12}/> : <TrendingDown size={12}/>}
                {formatPercent(ta.price_change_pct)}
              </span>
            </div>
          )}
        </div>
        {ta && (
          <div className="analysis-score-badge">
            <span style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>Teknik Skor</span>
            <span className="score-number" style={{ color: getScoreColor(ta.technical_score) }}>
              {ta.technical_score}/100
            </span>
          </div>
        )}
      </div>

      {isLoading ? (
        <div className="loader" style={{ minHeight: 300 }}><div className="spinner" /></div>
      ) : ta ? (
        <>
          {/* Price Chart */}
          <div className="glass-card" style={{ padding: 16 }}>
            <TechnicalChart ticker={selectedTicker} period={selectedPeriod} />
          </div>

          {/* Indicator Cards Grid */}
          <div className="grid-4">
            {/* RSI */}
            <div className="glass-card indicator-card">
              <div className="ind-header">
                <Activity size={16} className="ind-icon" />
                <span className="ind-title">RSI (14)</span>
              </div>
              <div className="ind-value font-mono">{indicators.rsi_14?.toFixed(1) || '—'}</div>
              {indicators.rsi_14 && (
                <span className={`badge ${getRSIStatus(indicators.rsi_14).class}`}>
                  {getRSIStatus(indicators.rsi_14).label}
                </span>
              )}
              <div className="rsi-bar">
                <div className="rsi-fill" style={{ left: `${Math.min(100, indicators.rsi_14 || 50)}%` }} />
                <div className="rsi-zone rsi-oversold" />
                <div className="rsi-zone rsi-overbought" />
              </div>
            </div>

            {/* MACD */}
            <div className="glass-card indicator-card">
              <div className="ind-header">
                <BarChart3 size={16} className="ind-icon" />
                <span className="ind-title">MACD</span>
              </div>
              <div className="ind-value font-mono">{indicators.macd?.toFixed(4) || '—'}</div>
              <div className="ind-sub">
                <span>Signal: {indicators.macd_signal?.toFixed(4) || '—'}</span>
                <span style={{ color: (indicators.macd_histogram || 0) >= 0 ? 'var(--green)' : 'var(--red)' }}>
                  Hist: {indicators.macd_histogram?.toFixed(4) || '—'}
                </span>
              </div>
            </div>

            {/* Bollinger Bands */}
            <div className="glass-card indicator-card">
              <div className="ind-header">
                <Layers size={16} className="ind-icon" />
                <span className="ind-title">Bollinger Bands</span>
              </div>
              <div className="bb-levels">
                <div className="bb-level"><span className="text-muted">Üst:</span> <span className="font-mono">{indicators.bb_upper?.toFixed(2)}</span></div>
                <div className="bb-level"><span className="text-muted">Orta:</span> <span className="font-mono">{indicators.bb_middle?.toFixed(2)}</span></div>
                <div className="bb-level"><span className="text-muted">Alt:</span> <span className="font-mono">{indicators.bb_lower?.toFixed(2)}</span></div>
              </div>
            </div>

            {/* ATR */}
            <div className="glass-card indicator-card">
              <div className="ind-header">
                <Target size={16} className="ind-icon" />
                <span className="ind-title">ATR / Volatilite</span>
              </div>
              <div className="ind-value font-mono">{indicators.atr?.toFixed(2) || '—'}</div>
              <div className="ind-sub">
                <span>Stoch K: {indicators.stoch_k?.toFixed(1)}</span>
                <span>Stoch D: {indicators.stoch_d?.toFixed(1)}</span>
              </div>
            </div>
          </div>

          {/* Trend + SMA + S/R Grid */}
          <div className="grid-3 mt-6">
            {/* Trend */}
            <div className="glass-card">
              <div className="section-title mb-4">
                <span className="icon"><TrendingUp size={16} /></span>
                Trend Analizi
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 12 }}>
                <div className="trend-item">
                  <span className="text-muted">Trend:</span>
                  <span className={`badge ${getTrendBadgeClass(trend.trend)}`}>
                    {getTrendLabel(trend.trend)}
                  </span>
                </div>
                <div className="trend-item">
                  <span className="text-muted">ADX:</span>
                  <span className="font-mono font-bold">{trend.adx}</span>
                </div>
                <div className="trend-item">
                  <span className="text-muted">EMA Eğim:</span>
                  <span className="font-mono" style={{ color: (trend.ema_slope || 0) >= 0 ? 'var(--green)' : 'var(--red)' }}>
                    {trend.ema_slope}%
                  </span>
                </div>
                <div className="trend-item">
                  <span className="text-muted">Higher Highs:</span>
                  <span>{trend.higher_highs ? '✅' : '❌'}</span>
                </div>
                <div className="trend-item">
                  <span className="text-muted">Higher Lows:</span>
                  <span>{trend.higher_lows ? '✅' : '❌'}</span>
                </div>
              </div>
            </div>

            {/* Moving Averages */}
            <div className="glass-card">
              <div className="section-title mb-4">
                <span className="icon"><BarChart3 size={16} /></span>
                Hareketli Ortalamalar
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
                {[
                  { label: 'EMA 12', val: indicators.ema_12 },
                  { label: 'EMA 26', val: indicators.ema_26 },
                  { label: 'SMA 20', val: indicators.sma_20 },
                  { label: 'SMA 50', val: indicators.sma_50 },
                  { label: 'SMA 200', val: indicators.sma_200 },
                ].map((ma, i) => (
                  <div key={i} className="ma-item">
                    <span className="text-muted">{ma.label}</span>
                    <span className="font-mono" style={{
                      color: ma.val && ta.current_price > ma.val ? 'var(--green)' : 'var(--red)'
                    }}>
                      {ma.val ? `₺${ma.val.toFixed(2)}` : '—'}
                    </span>
                  </div>
                ))}
              </div>
            </div>

            {/* Support/Resistance */}
            <div className="glass-card">
              <div className="section-title mb-4">
                <span className="icon"><Target size={16} /></span>
                Destek / Direnç
              </div>
              <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
                <div className="sr-label text-muted" style={{ fontSize: '0.7rem', marginBottom: 4 }}>DİRENÇ SEVİYELERİ</div>
                {(sr.resistance_levels || []).map((level, i) => (
                  <div key={`r-${i}`} className="sr-level resistance">
                    <span>R{i + 1}</span>
                    <span className="font-mono">₺{level.toFixed(2)}</span>
                  </div>
                ))}
                
                <div className="sr-current">
                  <span>Fiyat</span>
                  <span className="font-mono font-bold">₺{ta.current_price?.toFixed(2)}</span>
                </div>

                <div className="sr-label text-muted" style={{ fontSize: '0.7rem', marginTop: 4 }}>DESTEK SEVİYELERİ</div>
                {(sr.support_levels || []).reverse().map((level, i) => (
                  <div key={`s-${i}`} className="sr-level support">
                    <span>S{i + 1}</span>
                    <span className="font-mono">₺{level.toFixed(2)}</span>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Fibonacci */}
          {fib && Object.keys(fib).length > 0 && (
            <div className="glass-card mt-6">
              <div className="section-title mb-4">
                <span className="icon"><Layers size={16} /></span>
                Fibonacci Retracement Seviyeleri
              </div>
              <div className="fib-grid">
                {Object.entries(fib).map(([level, price]) => (
                  <div key={level} className="fib-item">
                    <span className="fib-level badge badge-purple">{level}</span>
                    <span className="font-mono">₺{price.toFixed(2)}</span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </>
      ) : (
        <div className="glass-card" style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>
          Hisse seçin ve analiz başlasın
        </div>
      )}
    </div>
  );
}
