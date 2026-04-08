import { useEffect } from 'react';
import { RefreshCw, Moon, Bell } from 'lucide-react';
import useStore from '../../store/useStore';
import './Header.css';

export default function Header() {
  const { activeView, selectedTicker, setSelectedTicker, tickers, alerts, fetchAlerts } = useStore();

  useEffect(() => {
    fetchAlerts();
  }, []);

  const viewTitles = {
    dashboard: 'Dashboard',
    analysis: 'Hisse Analizi',
    signals: 'Sinyal Paneli',
    portfolio: 'Portföy Yönetimi',
    backtest: 'Backtesting',
    alerts: 'Alert Yönetimi',
  };

  return (
    <header className="app-header">
      <div className="header-left">
        <h1 className="header-title">{viewTitles[activeView] || 'Dashboard'}</h1>
        <span className="header-breadcrumb">
          Ana Sayfa / {viewTitles[activeView]}
        </span>
      </div>

      <div className="header-right">
        {/* Ticker Selector */}
        {(activeView === 'analysis' || activeView === 'signals') && (
          <div className="ticker-selector">
            <select
              className="input"
              value={selectedTicker}
              onChange={(e) => setSelectedTicker(e.target.value)}
            >
              {tickers.map((t) => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
          </div>
        )}

        {/* Time indicator */}
        <div className="header-time">
          <div className="pulse-dot" />
          <span>Piyasa Açık</span>
        </div>

        {/* Alerts */}
        <button 
            className="btn btn-ghost header-btn" 
            title="Alarmlar" 
            style={{ position: 'relative' }}
            onClick={() => useStore.getState().setActiveView('alerts')}
        >
          <Bell size={16} />
          {alerts.length > 0 && (
            <span className="bell-badge">{alerts.length}</span>
          )}
        </button>

        {/* Refresh */}
        <button className="btn btn-ghost header-btn" title="Yenile">
          <RefreshCw size={16} />
        </button>
      </div>
    </header>
  );
}
