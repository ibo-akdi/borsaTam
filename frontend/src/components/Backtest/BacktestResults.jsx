import { useEffect, useRef } from 'react';
import { TrendingUp, TrendingDown, Target, Award, Zap } from 'lucide-react';
import { createChart, ColorType } from 'lightweight-charts';
import { formatNumber, formatPercent } from '../../utils/formatters';

export default function BacktestResults({ result }) {
  const chartRef = useRef(null);
  const chartInstance = useRef(null);

  useEffect(() => {
    if (!result?.equity_curve || !chartRef.current) return;

    if (chartInstance.current) {
      chartInstance.current.remove();
    }

    const chart = createChart(chartRef.current, {
      width: chartRef.current.clientWidth,
      height: 300,
      layout: {
        background: { type: ColorType.Solid, color: 'transparent' },
        textColor: '#94a3b8',
        fontFamily: 'Inter, sans-serif',
        fontSize: 11,
      },
      grid: {
        vertLines: { color: 'rgba(255,255,255,0.03)' },
        horzLines: { color: 'rgba(255,255,255,0.03)' },
      },
      rightPriceScale: { borderColor: 'rgba(255,255,255,0.06)' },
      timeScale: { borderColor: 'rgba(255,255,255,0.06)' },
    });

    chartInstance.current = chart;

    const areaSeries = chart.addAreaSeries({
      lineColor: result.total_return >= 0 ? '#10b981' : '#ef4444',
      topColor: result.total_return >= 0 ? 'rgba(16,185,129,0.2)' : 'rgba(239,68,68,0.2)',
      bottomColor: 'rgba(0,0,0,0)',
      lineWidth: 2,
    });

    const data = result.dates.map((date, i) => ({
      time: date,
      value: result.equity_curve[i],
    }));
    areaSeries.setData(data);
    chart.timeScale().fitContent();

    const handleResize = () => {
      if (chartInstance.current && chartRef.current) {
        chartInstance.current.applyOptions({ width: chartRef.current.clientWidth });
      }
    };
    window.addEventListener('resize', handleResize);

    return () => {
      window.removeEventListener('resize', handleResize);
      if (chartInstance.current) {
        chartInstance.current.remove();
        chartInstance.current = null;
      }
    };
  }, [result]);

  if (!result) return null;

  const isPositive = result.total_return >= 0;

  return (
    <div className="backtest-results">
      {/* Equity Curve */}
      <div className="glass-card" style={{ padding: 16 }}>
        <div className="section-title mb-4">
          <span className="icon"><TrendingUp size={16} /></span>
          Equity Curve — {result.ticker} ({result.strategy})
        </div>
        <div ref={chartRef} style={{ width: '100%', minHeight: 300 }} />
      </div>

      {/* Performance Stats */}
      <div className="grid-4">
        <div className={`stat-card ${isPositive ? 'green' : 'red'}`}>
          <div className="stat-label"><TrendingUp size={14} /> Toplam Getiri</div>
          <div className="stat-value" style={{ color: isPositive ? 'var(--green-bright)' : 'var(--red-bright)' }}>
            {result.total_return}%
          </div>
          <div className="stat-change" style={{ color: 'var(--text-muted)', fontSize: '0.75rem' }}>
            ₺{formatNumber(result.initial_capital)} → ₺{formatNumber(result.final_equity)}
          </div>
        </div>
        <div className="stat-card blue">
          <div className="stat-label"><Award size={14} /> Sharpe Ratio</div>
          <div className="stat-value">{result.sharpe_ratio}</div>
        </div>
        <div className="stat-card red">
          <div className="stat-label"><TrendingDown size={14} /> Max Drawdown</div>
          <div className="stat-value">{result.max_drawdown}%</div>
        </div>
        <div className="stat-card purple">
          <div className="stat-label"><Zap size={14} /> Win Rate</div>
          <div className="stat-value">{result.win_rate}%</div>
        </div>
      </div>

      {/* Detailed Metrics */}
      <div className="grid-3">
        <div className="glass-card">
          <div className="section-title mb-4">Performans</div>
          <div className="metric-list">
            <div className="metric-row"><span>Volatilite</span><span className="font-mono">{result.volatility}%</span></div>
            <div className="metric-row"><span>Profit Factor</span><span className="font-mono">{result.profit_factor}</span></div>
            <div className="metric-row"><span>Ort. İşlem P&L</span><span className="font-mono">₺{formatNumber(result.avg_trade_pnl)}</span></div>
            <div className="metric-row"><span>Toplam Komisyon</span><span className="font-mono">₺{formatNumber(result.total_commission)}</span></div>
          </div>
        </div>

        <div className="glass-card">
          <div className="section-title mb-4">İşlem İstatistikleri</div>
          <div className="metric-list">
            <div className="metric-row"><span>Toplam İşlem</span><span className="font-mono">{result.total_trades}</span></div>
            <div className="metric-row"><span>Kazanan</span><span className="font-mono text-green">{result.winning_trades}</span></div>
            <div className="metric-row"><span>Kaybeden</span><span className="font-mono text-red">{result.losing_trades}</span></div>
            <div className="metric-row"><span>En İyi İşlem</span><span className="font-mono text-green">₺{formatNumber(result.best_trade)}</span></div>
            <div className="metric-row"><span>En Kötü İşlem</span><span className="font-mono text-red">₺{formatNumber(result.worst_trade)}</span></div>
          </div>
        </div>

        <div className="glass-card">
          <div className="section-title mb-4">İşlem Geçmişi</div>
          <div style={{ maxHeight: 250, overflowY: 'auto' }}>
            {result.trades?.slice(0, 20).map((t, i) => (
              <div key={i} className="trade-mini">
                <div>
                  <span className={`badge ${t.type.includes('BUY') ? 'badge-green' : 'badge-red'}`} style={{ fontSize: '0.55rem' }}>
                    {t.type.includes('BUY') ? 'AL' : 'SAT'}
                  </span>
                  <span className="font-mono" style={{ fontSize: '0.7rem', marginLeft: 6 }}>₺{t.price}</span>
                </div>
                <span className="font-mono" style={{ fontSize: '0.7rem', color: t.pnl ? (t.pnl >= 0 ? 'var(--green)' : 'var(--red)') : 'var(--text-muted)' }}>
                  {t.pnl ? `${t.pnl >= 0 ? '+' : ''}₺${formatNumber(t.pnl)}` : t.date}
                </span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </div>
  );
}
