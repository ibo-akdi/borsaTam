import { useEffect } from 'react';
import { TrendingUp, TrendingDown, BarChart3, Activity, Zap, Target } from 'lucide-react';
import useStore from '../../store/useStore';
import { formatNumber, formatPercent, getChangeClass, getChangeColor } from '../../utils/formatters';
import MarketOverview from './MarketOverview';
import QuickStats from './QuickStats';
import './Dashboard.css';

export default function DashboardView() {
  const { 
    marketOverview, fetchMarketOverview, 
    scanResults, fetchScanResults,
    isLoading, error 
  } = useStore();

  useEffect(() => {
    fetchMarketOverview();
    fetchScanResults('bist30', 40);
  }, []);

  return (
    <div className="dashboard">
      {/* Page Title */}
      <div className="dashboard-hero">
        <div className="hero-content">
          <h2 className="hero-title">
            <Activity size={28} className="hero-icon" />
            Borsa İstanbul — Genel Bakış
          </h2>
          <p className="hero-subtitle">
            Piyasa durumu, trend analizi ve aktif sinyaller
          </p>
        </div>
      </div>

      {/* Market Summary Stats */}
      <QuickStats data={marketOverview} isLoading={isLoading} />

      {/* Market Overview Cards */}
      <MarketOverview data={marketOverview} isLoading={isLoading} />

      {/* Scanner Results */}
      <div className="dashboard-section">
        <div className="section-header">
          <h3 className="section-title">
            <span className="icon"><Target size={16} /></span>
            Teknik Tarama Sonuçları
          </h3>
          <span className="badge badge-blue">{scanResults.length} hisse</span>
        </div>

        {isLoading ? (
          <div className="loader"><div className="spinner" /></div>
        ) : (
          <div className="glass-card">
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Hisse</th>
                    <th>Fiyat</th>
                    <th>Değişim</th>
                    <th>Teknik Skor</th>
                    <th>RSI</th>
                    <th>Trend</th>
                    <th>ADX</th>
                  </tr>
                </thead>
                <tbody>
                  {scanResults.length === 0 ? (
                    <tr>
                      <td colSpan={7} style={{ textAlign: 'center', padding: '40px', color: 'var(--text-muted)' }}>
                        {error ? `Hata: ${error}` : 'Tarama sonuçları yükleniyor...'}
                      </td>
                    </tr>
                  ) : (
                    scanResults.map((stock) => (
                      <tr key={stock.ticker} className="scanner-row">
                        <td>
                          <span className="ticker-name">{stock.ticker}</span>
                        </td>
                        <td className="font-mono">₺{formatNumber(stock.price)}</td>
                        <td>
                          <span className={`stat-change ${getChangeClass(stock.change_pct)}`}>
                            {stock.change_pct > 0 ? <TrendingUp size={12} /> : <TrendingDown size={12} />}
                            {formatPercent(stock.change_pct)}
                          </span>
                        </td>
                        <td>
                          <div className="score-gauge">
                            <div className="score-bar">
                              <div
                                className="score-fill"
                                style={{
                                  width: `${stock.technical_score}%`,
                                  background: stock.technical_score >= 60
                                    ? 'var(--gradient-green)'
                                    : stock.technical_score >= 40
                                    ? 'linear-gradient(90deg, var(--yellow), #fbbf24)'
                                    : 'var(--gradient-red)',
                                }}
                              />
                            </div>
                            <span className="font-mono" style={{ fontSize: '0.8rem', minWidth: '28px' }}>
                              {stock.technical_score}
                            </span>
                          </div>
                        </td>
                        <td className="font-mono">{stock.rsi?.toFixed(1) || '—'}</td>
                        <td>
                          <span className={`badge ${
                            stock.trend?.includes('up') ? 'badge-green' :
                            stock.trend?.includes('down') ? 'badge-red' : 'badge-yellow'
                          }`}>
                            {stock.trend?.includes('up') ? '▲ Yükseliş' :
                             stock.trend?.includes('down') ? '▼ Düşüş' : '● Yatay'}
                          </span>
                        </td>
                        <td className="font-mono">{stock.adx?.toFixed(1) || '—'}</td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}
