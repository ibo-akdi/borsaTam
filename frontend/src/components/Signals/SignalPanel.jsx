import { useState, useEffect } from 'react';
import { Signal, TrendingUp, TrendingDown, Minus, RefreshCw, Zap, Shield, Brain } from 'lucide-react';
import useStore from '../../store/useStore';
import api from '../../utils/api';
import { formatNumber, formatPercent, getScoreColor, getTrendLabel, getTrendBadgeClass } from '../../utils/formatters';
import SignalCard from './SignalCard';
import './SignalPanel.css';

export default function SignalPanel() {
  const { tickers, fetchTickers } = useStore();
  const [scanResults, setScanResults] = useState([]);
  const [selectedSignal, setSelectedSignal] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [isDetailLoading, setIsDetailLoading] = useState(false);
  const [scanGroup, setScanGroup] = useState('bist30');
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchTickers('bist30');
    handleScan();
  }, []);

  const handleScan = async () => {
    setIsLoading(true);
    setError(null);
    try {
      const data = await api.scanSignals(scanGroup, true, 0);
      setScanResults(data.results || []);
    } catch (err) {
      setError(err.message);
    }
    setIsLoading(false);
  };

  const handleDetailSignal = async (ticker) => {
    setIsDetailLoading(true);
    try {
      const data = await api.generateSignal(ticker);
      setSelectedSignal(data);
    } catch (err) {
      setError(`Sinyal detay hatası: ${err.message}`);
    }
    setIsDetailLoading(false);
  };

  const getSignalIcon = (signal) => {
    if (signal === 'AL') return <TrendingUp size={14} />;
    if (signal === 'SAT') return <TrendingDown size={14} />;
    return <Minus size={14} />;
  };

  const getSignalBadge = (signal) => {
    if (signal === 'AL') return 'badge-green';
    if (signal === 'SAT') return 'badge-red';
    return 'badge-yellow';
  };

  // Summary stats
  const buyCount = scanResults.filter(r => r.signal === 'AL').length;
  const sellCount = scanResults.filter(r => r.signal === 'SAT').length;
  const holdCount = scanResults.filter(r => r.signal === 'TUT').length;

  return (
    <div className="signal-panel">
      {/* Header */}
      <div className="signal-header">
        <div>
          <h2 className="signal-title">
            <Signal size={24} className="text-purple" />
            Sinyal Paneli
          </h2>
          <p className="text-muted" style={{ fontSize: '0.85rem', marginTop: 4 }}>
            Teknik, temel ve ML sinyallerini birleştiren akıllı analiz motoru
          </p>
        </div>
        <div className="signal-controls">
          <select
            className="input"
            value={scanGroup}
            onChange={(e) => setScanGroup(e.target.value)}
            style={{ width: 130 }}
          >
            <option value="bist30">BIST-30</option>
            <option value="bist100">BIST-100</option>
          </select>
          <button className="btn btn-primary" onClick={handleScan} disabled={isLoading}>
            <RefreshCw size={14} className={isLoading ? 'spin' : ''} />
            {isLoading ? 'Taranıyor...' : 'Tara'}
          </button>
        </div>
      </div>

      {/* Summary Cards */}
      <div className="signal-summary-grid">
        <div className="signal-summary-card buy">
          <div className="summary-icon"><TrendingUp size={20} /></div>
          <div>
            <div className="summary-count">{buyCount}</div>
            <div className="summary-label">AL Sinyali</div>
          </div>
        </div>
        <div className="signal-summary-card hold">
          <div className="summary-icon"><Minus size={20} /></div>
          <div>
            <div className="summary-count">{holdCount}</div>
            <div className="summary-label">TUT</div>
          </div>
        </div>
        <div className="signal-summary-card sell">
          <div className="summary-icon"><TrendingDown size={20} /></div>
          <div>
            <div className="summary-count">{sellCount}</div>
            <div className="summary-label">SAT Sinyali</div>
          </div>
        </div>
      </div>

      {/* Main Layout: Table + Detail */}
      <div className="signal-layout">
        {/* Signal Table */}
        <div className="signal-table-section">
          <div className="glass-card">
            <div className="section-header" style={{ marginBottom: 12 }}>
              <h3 className="section-title">
                <span className="icon"><Zap size={16} /></span>
                Tarama Sonuçları
              </h3>
              <span className="badge badge-blue">{scanResults.length} hisse</span>
            </div>

            {error && (
              <div style={{ padding: '12px 16px', background: 'var(--red-bg)', borderRadius: 'var(--radius-md)', color: 'var(--red)', fontSize: '0.8rem', marginBottom: 12 }}>
                {error}
              </div>
            )}

            {isLoading ? (
              <div className="loader"><div className="spinner" /></div>
            ) : (
              <div className="table-container" style={{ maxHeight: 500, overflowY: 'auto' }}>
                <table>
                  <thead>
                    <tr>
                      <th>Hisse</th>
                      <th>Sinyal</th>
                      <th>Skor</th>
                      <th>Fiyat</th>
                      <th>Değişim</th>
                      <th>RSI</th>
                      <th>Trend</th>
                      <th></th>
                    </tr>
                  </thead>
                  <tbody>
                    {scanResults.map((item) => (
                      <tr
                        key={item.ticker}
                        className={`signal-row ${selectedSignal?.ticker === item.ticker ? 'active' : ''}`}
                        onClick={() => handleDetailSignal(item.ticker)}
                      >
                        <td><span className="ticker-name">{item.ticker}</span></td>
                        <td>
                          <span className={`badge ${getSignalBadge(item.signal)}`}>
                            {getSignalIcon(item.signal)} {item.signal}
                          </span>
                        </td>
                        <td>
                          <div className="score-gauge" style={{ maxWidth: 80 }}>
                            <div className="score-bar">
                              <div className="score-fill" style={{
                                width: `${item.score}%`,
                                background: item.score >= 60 ? 'var(--gradient-green)' : item.score >= 40 ? 'linear-gradient(90deg, var(--yellow), #fbbf24)' : 'var(--gradient-red)',
                              }} />
                            </div>
                            <span className="font-mono" style={{ fontSize: '0.75rem' }}>{item.score}</span>
                          </div>
                        </td>
                        <td className="font-mono">₺{formatNumber(item.price)}</td>
                        <td>
                          <span className={`stat-change ${item.change_pct >= 0 ? 'positive' : 'negative'}`}>
                            {formatPercent(item.change_pct || 0)}
                          </span>
                        </td>
                        <td className="font-mono">{item.rsi?.toFixed(1) || '—'}</td>
                        <td>
                          <span className={`badge ${getTrendBadgeClass(item.trend)}`} style={{ fontSize: '0.6rem' }}>
                            {item.trend?.includes('up') ? '▲' : item.trend?.includes('down') ? '▼' : '●'}
                          </span>
                        </td>
                        <td>
                          <button className="btn btn-ghost" style={{ padding: '4px 8px', fontSize: '0.7rem' }}>
                            Detay
                          </button>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>
              </div>
            )}
          </div>
        </div>

        {/* Signal Detail */}
        <div className="signal-detail-section">
          {isDetailLoading ? (
            <div className="glass-card" style={{ minHeight: 400 }}>
              <div className="loader"><div className="spinner" /></div>
            </div>
          ) : selectedSignal ? (
            <SignalCard signal={selectedSignal} />
          ) : (
            <div className="glass-card signal-empty">
              <Signal size={48} style={{ color: 'var(--text-muted)', opacity: 0.3 }} />
              <p>Detaylı sinyal görmek için<br />bir hisse seçin</p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
