import { TrendingUp, TrendingDown, Zap } from 'lucide-react';
import { formatNumber, formatPercent, getChangeColor } from '../../utils/formatters';

export default function MarketOverview({ data, isLoading }) {
  if (isLoading || !data) {
    return (
      <div className="movers-grid">
        {[1, 2, 3].map((i) => (
          <div key={i} className="glass-card">
            <div className="loader"><div className="spinner" /></div>
          </div>
        ))}
      </div>
    );
  }

  const sections = [
    {
      title: 'En Çok Yükselenler',
      icon: <TrendingUp size={14} />,
      items: data.top_gainers || [],
      colorClass: 'text-green',
    },
    {
      title: 'En Çok Düşenler',
      icon: <TrendingDown size={14} />,
      items: data.top_losers || [],
      colorClass: 'text-red',
    },
    {
      title: 'En Aktif İşlem',
      icon: <Zap size={14} />,
      items: data.most_active || [],
      colorClass: 'text-yellow',
    },
  ];

  return (
    <div className="movers-grid">
      {sections.map((section, idx) => (
        <div key={idx} className="glass-card mover-card">
          <div className="section-title" style={{ marginBottom: 12 }}>
            <span className="icon" style={{ width: 24, height: 24 }}>{section.icon}</span>
            {section.title}
          </div>
          <div style={{ display: 'flex', flexDirection: 'column', gap: 6 }}>
            {section.items.length === 0 ? (
              <div style={{ color: 'var(--text-muted)', fontSize: '0.8rem', padding: 12 }}>
                Veri yükleniyor...
              </div>
            ) : (
              section.items.map((item, i) => (
                <div key={i} className="mover-item">
                  <div>
                    <div className="mover-ticker">{item.ticker}</div>
                    <div className="mover-price">₺{formatNumber(item.price)}</div>
                  </div>
                  <div
                    className="mover-change"
                    style={{ color: getChangeColor(item.change_pct) }}
                  >
                    {item.change_pct > 0 ? '+' : ''}{item.change_pct?.toFixed(2)}%
                  </div>
                </div>
              ))
            )}
          </div>
        </div>
      ))}
    </div>
  );
}
