import { TrendingUp, TrendingDown } from 'lucide-react';
import { formatNumber, formatPercent } from '../../utils/formatters';

export default function HoldingsTable({ holdings, isLoading }) {
  if (isLoading) {
    return <div className="glass-card"><div className="loader"><div className="spinner" /></div></div>;
  }

  return (
    <div className="glass-card">
      <div className="table-container">
        <table>
          <thead>
            <tr>
              <th>Hisse</th>
              <th>Adet</th>
              <th>Maliyet</th>
              <th>Güncel Fiyat</th>
              <th>Piyasa Değeri</th>
              <th>P&L</th>
              <th>P&L %</th>
              <th>Ağırlık</th>
            </tr>
          </thead>
          <tbody>
            {holdings.length === 0 ? (
              <tr><td colSpan={8} style={{ textAlign: 'center', padding: 60, color: 'var(--text-muted)' }}>
                Portföyde henüz pozisyon yok — Sinyal panelinden hisse ekleyin
              </td></tr>
            ) : (
              holdings.map((h) => (
                <tr key={h.ticker}>
                  <td><span className="ticker-name">{h.ticker}</span></td>
                  <td className="font-mono">{h.quantity}</td>
                  <td className="font-mono">₺{formatNumber(h.avg_cost)}</td>
                  <td className="font-mono">₺{formatNumber(h.current_price)}</td>
                  <td className="font-mono">₺{formatNumber(h.market_value)}</td>
                  <td>
                    <span className={`stat-change ${h.pnl >= 0 ? 'positive' : 'negative'}`}>
                      {h.pnl >= 0 ? <TrendingUp size={12}/> : <TrendingDown size={12}/>}
                      ₺{formatNumber(Math.abs(h.pnl))}
                    </span>
                  </td>
                  <td>
                    <span className={`stat-change ${h.pnl_pct >= 0 ? 'positive' : 'negative'}`}>
                      {formatPercent(h.pnl_pct)}
                    </span>
                  </td>
                  <td>
                    <div className="score-gauge" style={{ maxWidth: 70 }}>
                      <div className="score-bar">
                        <div className="score-fill" style={{
                          width: `${Math.min(h.weight, 100)}%`,
                          background: 'var(--gradient-blue)',
                        }} />
                      </div>
                      <span className="font-mono" style={{ fontSize: '0.7rem' }}>
                        %{h.weight?.toFixed(1)}
                      </span>
                    </div>
                  </td>
                </tr>
              ))
            )}
          </tbody>
        </table>
      </div>
    </div>
  );
}
