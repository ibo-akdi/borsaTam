/**
 * Biçimlendirme yardımcıları
 */

export function formatNumber(value, decimals = 2) {
  if (value === null || value === undefined) return '—';
  
  const absVal = Math.abs(value);
  if (absVal >= 1_000_000_000) return `${(value / 1_000_000_000).toFixed(decimals)}B`;
  if (absVal >= 1_000_000) return `${(value / 1_000_000).toFixed(decimals)}M`;
  if (absVal >= 1_000) return `${(value / 1_000).toFixed(decimals)}K`;
  return value.toFixed(decimals);
}

export function formatCurrency(value, currency = '₺') {
  if (value === null || value === undefined) return '—';
  return `${currency}${formatNumber(value)}`;
}

export function formatPercent(value, decimals = 2) {
  if (value === null || value === undefined) return '—';
  const sign = value > 0 ? '+' : '';
  return `${sign}${value.toFixed(decimals)}%`;
}

export function formatVolume(value) {
  if (!value) return '—';
  if (value >= 1_000_000_000) return `${(value / 1_000_000_000).toFixed(1)}B`;
  if (value >= 1_000_000) return `${(value / 1_000_000).toFixed(1)}M`;
  if (value >= 1_000) return `${(value / 1_000).toFixed(1)}K`;
  return value.toString();
}

export function formatDate(dateStr) {
  const date = new Date(dateStr);
  return date.toLocaleDateString('tr-TR', {
    day: '2-digit',
    month: '2-digit',
    year: 'numeric',
  });
}

export function formatTime(dateStr) {
  const date = new Date(dateStr);
  return date.toLocaleTimeString('tr-TR', {
    hour: '2-digit',
    minute: '2-digit',
  });
}

export function getChangeClass(value) {
  if (value > 0) return 'positive';
  if (value < 0) return 'negative';
  return '';
}

export function getChangeColor(value) {
  if (value > 0) return 'var(--green-bright)';
  if (value < 0) return 'var(--red-bright)';
  return 'var(--text-secondary)';
}

export function getTrendBadgeClass(trend) {
  if (!trend) return 'badge-yellow';
  if (trend.includes('up')) return 'badge-green';
  if (trend.includes('down')) return 'badge-red';
  return 'badge-yellow';
}

export function getTrendLabel(trend) {
  const labels = {
    strong_uptrend: 'Güçlü Yükseliş',
    uptrend: 'Yükseliş',
    weak_uptrend: 'Zayıf Yükseliş',
    sideways: 'Yatay',
    weak_downtrend: 'Zayıf Düşüş',
    downtrend: 'Düşüş',
    strong_downtrend: 'Güçlü Düşüş',
  };
  return labels[trend] || trend || 'Belirsiz';
}

export function getScoreColor(score) {
  if (score >= 70) return 'var(--green)';
  if (score >= 40) return 'var(--yellow)';
  return 'var(--red)';
}

export function getRSIStatus(rsi) {
  if (rsi >= 70) return { label: 'Aşırı Alım', class: 'badge-red' };
  if (rsi >= 60) return { label: 'Güçlü', class: 'badge-green' };
  if (rsi >= 40) return { label: 'Nötr', class: 'badge-yellow' };
  if (rsi >= 30) return { label: 'Zayıf', class: 'badge-yellow' };
  return { label: 'Aşırı Satım', class: 'badge-green' };
}
