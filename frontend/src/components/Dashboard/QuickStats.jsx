import { TrendingUp, TrendingDown, BarChart3 } from 'lucide-react';
import { formatNumber, formatPercent, getChangeColor } from '../../utils/formatters';

export default function QuickStats({ data, isLoading }) {
  if (isLoading || !data) {
    return (
      <div className="grid-4">
        {[1, 2, 3, 4].map((i) => (
          <div key={i} className="stat-card" style={{ minHeight: '100px' }}>
            <div className="loader"><div className="spinner" /></div>
          </div>
        ))}
      </div>
    );
  }

  const xu100 = data.xu100 || {};
  const xu030 = data.xu030 || {};
  const gainersCount = data.top_gainers?.length || 0;
  const losersCount = data.top_losers?.length || 0;

  const stats = [
    {
      label: 'BIST-100',
      value: formatNumber(xu100.value || 0, 0),
      change: xu100.change_pct || 0,
      color: 'blue',
      icon: BarChart3,
    },
    {
      label: 'BIST-30',
      value: formatNumber(xu030.value || 0, 0),
      change: xu030.change_pct || 0,
      color: 'purple',
      icon: BarChart3,
    },
    {
      label: 'Yükselenler',
      value: gainersCount,
      change: null,
      color: 'green',
      icon: TrendingUp,
    },
    {
      label: 'Düşenler',
      value: losersCount,
      change: null,
      color: 'red',
      icon: TrendingDown,
    },
  ];

  return (
    <div className="grid-4">
      {stats.map((stat, i) => (
        <div key={i} className={`stat-card ${stat.color}`}>
          <div className="stat-label">
            <stat.icon size={14} style={{ marginRight: 6, verticalAlign: 'middle' }} />
            {stat.label}
          </div>
          <div
            className="stat-value"
            style={{ color: stat.color === 'green' ? 'var(--green-bright)' : 
                           stat.color === 'red' ? 'var(--red-bright)' : 'var(--text-primary)' }}
          >
            {stat.value}
          </div>
          {stat.change !== null && (
            <div className={`stat-change ${stat.change >= 0 ? 'positive' : 'negative'}`}>
              {stat.change >= 0 ? <TrendingUp size={12} /> : <TrendingDown size={12} />}
              {formatPercent(stat.change)}
            </div>
          )}
        </div>
      ))}
    </div>
  );
}
