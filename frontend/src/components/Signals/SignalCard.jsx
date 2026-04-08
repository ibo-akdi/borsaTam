import { TrendingUp, TrendingDown, Minus, BarChart3, BookOpen, Brain, Shield, Target } from 'lucide-react';
import { formatNumber, formatPercent, getScoreColor } from '../../utils/formatters';

export default function SignalCard({ signal }) {
  if (!signal) return null;

  const combined = signal.combined || {};
  const sources = signal.sources || {};
  const risk = signal.risk || {};

  const signalType = combined.signal || 'TUT';
  const signalClass = signalType === 'AL' ? 'buy' : signalType === 'SAT' ? 'sell' : 'hold';

  return (
    <div className="glass-card signal-detail-card">
      {/* Header */}
      <div className="detail-header">
        <div>
          <div className="detail-ticker">{signal.ticker}</div>
          <div className="signal-stars">{combined.stars || '★★★☆☆'}</div>
        </div>
        <div className={`detail-signal-badge ${signalClass}`}>
          {signalType === 'AL' ? <TrendingUp size={18} /> : signalType === 'SAT' ? <TrendingDown size={18} /> : <Minus size={18} />}
          {signalType}
        </div>
      </div>

      {/* Combined Score */}
      <div style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <span className="text-muted" style={{ fontSize: '0.8rem' }}>Birleşik Skor</span>
        <span className="font-mono font-bold" style={{ fontSize: '1.4rem', color: getScoreColor(combined.score || 50) }}>
          {combined.score || 50}/100
        </span>
      </div>

      {/* Score Bar */}
      <div className="score-bar" style={{ height: 8 }}>
        <div className="score-fill" style={{
          width: `${combined.score || 50}%`,
          background: (combined.score || 50) >= 60
            ? 'var(--gradient-green)'
            : (combined.score || 50) >= 40
            ? 'linear-gradient(90deg, var(--yellow), #fbbf24)'
            : 'var(--gradient-red)',
          transition: 'width 1s ease-out',
        }} />
      </div>

      {/* Kaynak Sinyalleri */}
      <div>
        <div className="text-muted" style={{ fontSize: '0.7rem', fontWeight: 600, marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
          Sinyal Kaynakları
        </div>
        <div className="source-grid">
          {/* Teknik */}
          {sources.technical && (
            <div className="source-card">
              <div className="source-info">
                <div className="source-icon" style={{ background: 'var(--indigo-bg)', color: 'var(--indigo)' }}>
                  <BarChart3 size={14} />
                </div>
                <div>
                  <div className="source-name">Teknik Analiz</div>
                  <div className="source-detail">RSI, MACD, Trend, S/R</div>
                </div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <span className={`badge ${sources.technical.signal === 'AL' ? 'badge-green' : sources.technical.signal === 'SAT' ? 'badge-red' : 'badge-yellow'}`}>
                  {sources.technical.signal}
                </span>
                <div className="font-mono" style={{ fontSize: '0.7rem', marginTop: 2, color: 'var(--text-muted)' }}>
                  {sources.technical.score}/100
                </div>
              </div>
            </div>
          )}

          {/* Temel */}
          {sources.fundamental && (
            <div className="source-card">
              <div className="source-info">
                <div className="source-icon" style={{ background: 'var(--blue-bg)', color: 'var(--blue)' }}>
                  <BookOpen size={14} />
                </div>
                <div>
                  <div className="source-name">Temel Analiz</div>
                  <div className="source-detail">F/K, PD/DD, ROE</div>
                </div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <span className={`badge ${sources.fundamental.signal === 'AL' ? 'badge-green' : sources.fundamental.signal === 'SAT' ? 'badge-red' : 'badge-yellow'}`}>
                  {sources.fundamental.signal}
                </span>
                <div className="font-mono" style={{ fontSize: '0.7rem', marginTop: 2, color: 'var(--text-muted)' }}>
                  {sources.fundamental.score}/100
                </div>
              </div>
            </div>
          )}

          {/* ML */}
          {sources.ml && (
            <div className="source-card">
              <div className="source-info">
                <div className="source-icon" style={{ background: 'var(--purple-bg)', color: 'var(--purple)' }}>
                  <Brain size={14} />
                </div>
                <div>
                  <div className="source-name">ML Tahmini</div>
                  <div className="source-detail">
                    {sources.ml.model_type || 'XGBoost'} — Güven: {sources.ml.confidence?.toFixed(0) || '?'}%
                  </div>
                </div>
              </div>
              <div style={{ textAlign: 'right' }}>
                <span className={`badge ${sources.ml.signal === 'AL' ? 'badge-green' : sources.ml.signal === 'SAT' ? 'badge-red' : 'badge-yellow'}`}>
                  {sources.ml.signal}
                </span>
                <div className="font-mono" style={{ fontSize: '0.7rem', marginTop: 2, color: 'var(--text-muted)' }}>
                  {sources.ml.score}/100
                </div>
              </div>
            </div>
          )}
        </div>
      </div>

      {/* Gerekçeler */}
      {combined.reasons && combined.reasons.length > 0 && (
        <div>
          <div className="text-muted" style={{ fontSize: '0.7rem', fontWeight: 600, marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            Sinyal Gerekçeleri
          </div>
          <div className="reason-list">
            {combined.reasons.map((reason, i) => (
              <div key={i} className="reason-item">
                <div className="reason-bullet" />
                <span>{reason}</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Risk Bilgileri */}
      {risk.recommended_stop && (
        <div>
          <div className="text-muted" style={{ fontSize: '0.7rem', fontWeight: 600, marginBottom: 8, textTransform: 'uppercase', letterSpacing: '0.05em' }}>
            <Shield size={12} style={{ marginRight: 4, verticalAlign: 'middle' }} />
            Risk Yönetimi
          </div>
          <div className="risk-levels">
            <div className="risk-level">
              <span className="text-muted">Fiyat</span>
              <span className="font-mono font-bold">₺{formatNumber(risk.current_price)}</span>
            </div>
            <div className="risk-level">
              <span style={{ color: 'var(--red)' }}>Stop-Loss</span>
              <span className="font-mono" style={{ color: 'var(--red)' }}>₺{formatNumber(risk.recommended_stop)}</span>
            </div>
            {risk.take_profit_targets?.map((tp, i) => (
              <div key={i} className="risk-level">
                <span style={{ color: 'var(--green)' }}>Hedef {tp.rr_ratio}R</span>
                <span className="font-mono" style={{ color: 'var(--green)' }}>
                  ₺{formatNumber(tp.target_price)} ({formatPercent(tp.potential_pct)})
                </span>
              </div>
            ))}
            {risk.position_sizing && (
              <>
                <div className="risk-level" style={{ marginTop: 6 }}>
                  <span className="text-muted">Pozisyon</span>
                  <span className="font-mono">{risk.position_sizing.shares} lot — ₺{formatNumber(risk.position_sizing.position_value)}</span>
                </div>
                <div className="risk-level">
                  <span className="text-muted">Risk</span>
                  <span className="font-mono">₺{formatNumber(risk.position_sizing.risk_amount)} (%{risk.position_sizing.weight})</span>
                </div>
              </>
            )}
          </div>
        </div>
      )}
    </div>
  );
}
