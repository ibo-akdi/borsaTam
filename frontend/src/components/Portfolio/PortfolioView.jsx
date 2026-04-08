import { useState, useEffect } from 'react';
import { Wallet, TrendingUp, TrendingDown, PieChart, RefreshCw, Plus, BarChart3 } from 'lucide-react';
import api from '../../utils/api';
import useStore from '../../store/useStore';
import { formatNumber, formatPercent, getChangeClass } from '../../utils/formatters';
import HoldingsTable from './HoldingsTable';
import './Portfolio.css';

export default function PortfolioView() {
  const { tickers, fetchTickers } = useStore();
  const [summary, setSummary] = useState(null);
  const [holdings, setHoldings] = useState([]);
  const [trades, setTrades] = useState([]);
  const [optimResult, setOptimResult] = useState(null);
  const [isLoading, setIsLoading] = useState(false);
  const [tab, setTab] = useState('holdings');

  // Optimizasyon
  const [optimStrategy, setOptimStrategy] = useState('max_sharpe');
  const [optimTickers, setOptimTickers] = useState('THYAO,AKBNK,EREGL,ASELS,BIMAS');
  const [isOptimizing, setIsOptimizing] = useState(false);

  useEffect(() => {
    fetchTickers('bist30');
    loadPortfolio();
  }, []);

  const loadPortfolio = async () => {
    setIsLoading(true);
    try {
      const data = await api.getPortfolioSummary();
      setSummary(data.summary);
      setHoldings(data.holdings || []);
      setTrades(data.recent_trades || []);
    } catch (err) {
      console.error(err);
    }
    setIsLoading(false);
  };

  const handleOptimize = async () => {
    setIsOptimizing(true);
    try {
      const tickerList = optimTickers.split(',').map(t => t.trim()).filter(Boolean);
      const data = await api.optimizePortfolio(tickerList, optimStrategy);
      setOptimResult(data);
    } catch (err) {
      console.error(err);
    }
    setIsOptimizing(false);
  };

  const totalPnl = summary?.total_pnl || 0;
  const pnlClass = totalPnl >= 0 ? 'positive' : 'negative';

  return (
    <div className="portfolio-view">
      <div className="portfolio-header">
        <h2 className="portfolio-title">
          <Wallet size={24} className="text-blue" />
          Portföy Yönetimi
        </h2>
        <button className="btn btn-primary" onClick={loadPortfolio}>
          <RefreshCw size={14} />
          Yenile
        </button>
      </div>

      {/* Summary Cards */}
      <div className="grid-4">
        <div className="stat-card blue">
          <div className="stat-label"><Wallet size={14} /> Toplam Değer</div>
          <div className="stat-value">₺{formatNumber(summary?.total_value || 100000)}</div>
          <div className={`stat-change ${pnlClass}`}>
            {totalPnl >= 0 ? <TrendingUp size={12}/> : <TrendingDown size={12}/>}
            {formatPercent(summary?.total_return_pct || 0)}
          </div>
        </div>
        <div className="stat-card green">
          <div className="stat-label"><TrendingUp size={14} /> Yatırım</div>
          <div className="stat-value">₺{formatNumber(summary?.invested || 0)}</div>
        </div>
        <div className="stat-card purple">
          <div className="stat-label">Nakit</div>
          <div className="stat-value">₺{formatNumber(summary?.cash || 100000)}</div>
          <div className="stat-change" style={{ color: 'var(--text-muted)' }}>
            %{summary?.cash_weight?.toFixed(1) || 100}
          </div>
        </div>
        <div className={`stat-card ${totalPnl >= 0 ? 'green' : 'red'}`}>
          <div className="stat-label">P&L</div>
          <div className="stat-value" style={{ color: totalPnl >= 0 ? 'var(--green-bright)' : 'var(--red-bright)' }}>
            ₺{formatNumber(totalPnl)}
          </div>
          <div className={`stat-change ${pnlClass}`}>
            {formatPercent(summary?.total_pnl_pct || 0)}
          </div>
        </div>
      </div>

      {/* Tabs */}
      <div className="portfolio-tabs">
        <button className={`tab-btn ${tab === 'holdings' ? 'active' : ''}`} onClick={() => setTab('holdings')}>
          <Wallet size={14} /> Pozisyonlar
        </button>
        <button className={`tab-btn ${tab === 'optimize' ? 'active' : ''}`} onClick={() => setTab('optimize')}>
          <PieChart size={14} /> Optimizasyon
        </button>
        <button className={`tab-btn ${tab === 'trades' ? 'active' : ''}`} onClick={() => setTab('trades')}>
          <BarChart3 size={14} /> İşlem Geçmişi
        </button>
      </div>

      {/* Tab Content */}
      {tab === 'holdings' && (
        <HoldingsTable holdings={holdings} isLoading={isLoading} />
      )}

      {tab === 'optimize' && (
        <div className="glass-card" style={{ padding: 24 }}>
          <div className="section-title mb-4">
            <span className="icon"><PieChart size={16} /></span>
            Portföy Optimizasyonu
          </div>

          <div className="optim-form">
            <div className="form-group">
              <label className="form-label">Hisseler (virgülle ayır)</label>
              <input
                className="input"
                value={optimTickers}
                onChange={(e) => setOptimTickers(e.target.value)}
                placeholder="THYAO,AKBNK,EREGL..."
              />
            </div>
            <div className="form-group">
              <label className="form-label">Strateji</label>
              <select className="input" value={optimStrategy} onChange={(e) => setOptimStrategy(e.target.value)}>
                <option value="max_sharpe">Maximum Sharpe</option>
                <option value="min_variance">Minimum Variance</option>
                <option value="risk_parity">Risk Parity</option>
                <option value="equal_weight">Equal Weight</option>
              </select>
            </div>
            <button className="btn btn-primary" onClick={handleOptimize} disabled={isOptimizing}>
              {isOptimizing ? 'Hesaplanıyor...' : 'Optimize Et'}
            </button>
          </div>

          {optimResult && (
            <div className="optim-results mt-6">
              <div className="optim-header">
                <h4 style={{ fontWeight: 700 }}>{optimResult.strategy}</h4>
                <div className="optim-stats">
                  <span className="badge badge-green">Getiri: %{optimResult.annual_return}</span>
                  <span className="badge badge-red">Risk: %{optimResult.annual_risk}</span>
                  <span className="badge badge-blue">Sharpe: {optimResult.sharpe_ratio}</span>
                </div>
              </div>

              <div className="allocation-grid mt-4">
                {optimResult.allocation?.map((item) => (
                  <div key={item.ticker} className="allocation-item">
                    <div className="alloc-ticker">{item.ticker}</div>
                    <div className="alloc-bar-container">
                      <div className="alloc-bar" style={{ width: `${Math.min(item.weight, 100)}%` }} />
                    </div>
                    <div className="alloc-weight font-mono">%{item.weight.toFixed(1)}</div>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}

      {tab === 'trades' && (
        <div className="glass-card">
          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Tarih</th>
                  <th>Tip</th>
                  <th>Hisse</th>
                  <th>Adet</th>
                  <th>Fiyat</th>
                  <th>Tutar</th>
                  <th>P&L</th>
                </tr>
              </thead>
              <tbody>
                {trades.length === 0 ? (
                  <tr><td colSpan={7} style={{ textAlign: 'center', padding: 40, color: 'var(--text-muted)' }}>
                    Henüz işlem yok
                  </td></tr>
                ) : (
                  trades.map((trade, i) => (
                    <tr key={i}>
                      <td className="font-mono" style={{ fontSize: '0.75rem' }}>{trade.date}</td>
                      <td>
                        <span className={`badge ${trade.type === 'BUY' ? 'badge-green' : 'badge-red'}`}>
                          {trade.type}
                        </span>
                      </td>
                      <td className="ticker-name">{trade.ticker}</td>
                      <td className="font-mono">{trade.quantity}</td>
                      <td className="font-mono">₺{formatNumber(trade.price)}</td>
                      <td className="font-mono">₺{formatNumber(trade.total || trade.value)}</td>
                      <td className="font-mono" style={{
                        color: (trade.pnl || 0) >= 0 ? 'var(--green)' : 'var(--red)'
                      }}>
                        {trade.pnl ? `₺${formatNumber(trade.pnl)}` : '—'}
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
