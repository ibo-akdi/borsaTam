import { useState, useEffect } from 'react';
import { Play, BarChart3, TrendingUp, TrendingDown, RefreshCw, Layers } from 'lucide-react';
import api from '../../utils/api';
import useStore from '../../store/useStore';
import { formatNumber, formatPercent } from '../../utils/formatters';
import BacktestResults from './BacktestResults';
import './Backtest.css';

export default function BacktestView() {
  const { tickers, fetchTickers } = useStore();
  const [strategies, setStrategies] = useState([]);
  const [result, setResult] = useState(null);
  const [wfResult, setWfResult] = useState(null);
  const [isRunning, setIsRunning] = useState(false);
  const [error, setError] = useState(null);

  // Form
  const [selectedStrategy, setSelectedStrategy] = useState('sma_crossover');
  const [selectedTicker, setSelectedTicker] = useState('THYAO');
  const [startDate, setStartDate] = useState('2024-01-01');
  const [endDate, setEndDate] = useState('2026-04-01');
  const [capital, setCapital] = useState(100000);
  const [tab, setTab] = useState('single');

  // Strategy params
  const [params, setParams] = useState({});

  useEffect(() => {
    fetchTickers('bist30');
    loadStrategies();
  }, []);

  useEffect(() => {
    const strat = strategies.find(s => s.id === selectedStrategy);
    if (strat) {
      setParams(strat.parameters || {});
    }
  }, [selectedStrategy, strategies]);

  const loadStrategies = async () => {
    try {
      const data = await api.getBacktestStrategies();
      setStrategies(data.strategies || []);
    } catch (err) {
      console.error(err);
    }
  };

  const handleRun = async () => {
    setIsRunning(true);
    setError(null);
    setResult(null);
    try {
      const data = await api.runBacktest(
        selectedStrategy, selectedTicker,
        startDate, endDate, capital, params
      );
      setResult(data);
    } catch (err) {
      setError(err.message);
    }
    setIsRunning(false);
  };

  const handleWalkForward = async () => {
    setIsRunning(true);
    setError(null);
    setWfResult(null);
    try {
      const data = await api.runWalkForward(
        selectedStrategy, selectedTicker,
        startDate, endDate, capital, params, 4
      );
      setWfResult(data);
    } catch (err) {
      setError(err.message);
    }
    setIsRunning(false);
  };

  const currentStrategy = strategies.find(s => s.id === selectedStrategy);

  return (
    <div className="backtest-view">
      {/* Header */}
      <div className="backtest-header">
        <h2 className="backtest-title">
          <BarChart3 size={24} className="text-indigo" />
          Backtesting
        </h2>
      </div>

      {/* Config Panel */}
      <div className="glass-card backtest-config">
        <div className="config-grid">
          <div className="form-group">
            <label className="form-label">Strateji</label>
            <select className="input" value={selectedStrategy} onChange={(e) => setSelectedStrategy(e.target.value)}>
              {strategies.map(s => (
                <option key={s.id} value={s.id}>{s.name}</option>
              ))}
            </select>
            {currentStrategy && (
              <span className="strategy-desc">{currentStrategy.description}</span>
            )}
          </div>

          <div className="form-group">
            <label className="form-label">Hisse</label>
            <select className="input" value={selectedTicker} onChange={(e) => setSelectedTicker(e.target.value)}>
              {tickers.map(t => (
                <option key={t} value={t}>{t}</option>
              ))}
            </select>
          </div>

          <div className="form-group">
            <label className="form-label">Başlangıç</label>
            <input className="input" type="date" value={startDate} onChange={(e) => setStartDate(e.target.value)} />
          </div>

          <div className="form-group">
            <label className="form-label">Bitiş</label>
            <input className="input" type="date" value={endDate} onChange={(e) => setEndDate(e.target.value)} />
          </div>

          <div className="form-group">
            <label className="form-label">Sermaye (₺)</label>
            <input className="input" type="number" value={capital} onChange={(e) => setCapital(Number(e.target.value))} />
          </div>
        </div>

        {/* Strategy Parameters */}
        {currentStrategy && Object.keys(currentStrategy.parameters || {}).length > 0 && (
          <div className="params-section">
            <div className="form-label" style={{ marginBottom: 8 }}>Strateji Parametreleri</div>
            <div className="params-grid">
              {Object.entries(currentStrategy.parameters).map(([key, defaultVal]) => (
                <div key={key} className="form-group" style={{ flex: 'none', width: 140 }}>
                  <label className="form-label" style={{ textTransform: 'none' }}>{key}</label>
                  <input
                    className="input"
                    type="number"
                    value={params[key] ?? defaultVal}
                    onChange={(e) => setParams(p => ({ ...p, [key]: Number(e.target.value) }))}
                    step={key.includes('std') ? 0.1 : 1}
                  />
                </div>
              ))}
            </div>
          </div>
        )}

        <div className="config-actions">
          <button className="btn btn-primary" onClick={handleRun} disabled={isRunning}>
            <Play size={14} />
            {isRunning ? 'Çalışıyor...' : 'Backtest Başlat'}
          </button>
          <button className="btn btn-ghost" onClick={handleWalkForward} disabled={isRunning}>
            <Layers size={14} />
            Walk-Forward
          </button>
        </div>

        {error && (
          <div style={{ padding: '10px 14px', background: 'var(--red-bg)', borderRadius: 'var(--radius-md)', color: 'var(--red)', fontSize: '0.8rem', marginTop: 12 }}>
            {error}
          </div>
        )}
      </div>

      {/* Results */}
      {result && <BacktestResults result={result} />}

      {/* Walk-Forward Results */}
      {wfResult && (
        <div className="glass-card" style={{ padding: 24 }}>
          <div className="section-title mb-4">
            <span className="icon"><Layers size={16} /></span>
            Walk-Forward Validation — {wfResult.strategy}
          </div>

          <div className="grid-4 mb-4">
            <div className="stat-card blue">
              <div className="stat-label">Ort. Getiri</div>
              <div className="stat-value">{wfResult.avg_return}%</div>
            </div>
            <div className="stat-card purple">
              <div className="stat-label">Ort. Sharpe</div>
              <div className="stat-value">{wfResult.avg_sharpe}</div>
            </div>
            <div className="stat-card red">
              <div className="stat-label">Ort. Max DD</div>
              <div className="stat-value">{wfResult.avg_max_drawdown}%</div>
            </div>
            <div className="stat-card green">
              <div className="stat-label">Tutarlılık</div>
              <div className="stat-value">{wfResult.consistency}%</div>
            </div>
          </div>

          <div className="table-container">
            <table>
              <thead>
                <tr>
                  <th>Fold</th>
                  <th>Test Dönemi</th>
                  <th>Getiri</th>
                  <th>Sharpe</th>
                  <th>Max DD</th>
                  <th>Win Rate</th>
                  <th>İşlem</th>
                </tr>
              </thead>
              <tbody>
                {wfResult.folds?.map((fold) => (
                  <tr key={fold.fold}>
                    <td className="font-mono">#{fold.fold}</td>
                    <td className="font-mono" style={{ fontSize: '0.7rem' }}>
                      {fold.test_start} → {fold.test_end}
                    </td>
                    <td>
                      <span className={`stat-change ${fold.total_return >= 0 ? 'positive' : 'negative'}`}>
                        {fold.total_return >= 0 ? '+' : ''}{fold.total_return}%
                      </span>
                    </td>
                    <td className="font-mono">{fold.sharpe_ratio}</td>
                    <td className="font-mono" style={{ color: 'var(--red)' }}>{fold.max_drawdown}%</td>
                    <td className="font-mono">{fold.win_rate}%</td>
                    <td className="font-mono">{fold.total_trades}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </div>
      )}
    </div>
  );
}
