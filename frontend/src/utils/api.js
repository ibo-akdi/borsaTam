/**
 * API Client — Backend ile iletişim
 */
const API_BASE = 'http://localhost:8000/api';

class ApiClient {
  constructor(baseURL = API_BASE) {
    this.baseURL = baseURL;
  }

  async request(endpoint, options = {}) {
    const url = `${this.baseURL}${endpoint}`;
    
    try {
      const response = await fetch(url, {
        headers: {
          'Content-Type': 'application/json',
          ...options.headers,
        },
        ...options,
      });

      if (!response.ok) {
        const error = await response.json().catch(() => ({}));
        throw new Error(error.detail || `HTTP ${response.status}`);
      }

      return await response.json();
    } catch (error) {
      if (error.message === 'Failed to fetch') {
        throw new Error('Backend sunucusuna bağlanılamıyor. Lütfen sunucunun çalıştığından emin olun.');
      }
      throw error;
    }
  }

  // ── Veri ──
  getTickers(group = 'bist100') {
    return this.request(`/data/tickers?group=${group}`);
  }

  getSectors() {
    return this.request('/data/sectors');
  }

  getStockData(ticker, period = '1y', interval = '1d') {
    return this.request(`/data/stock/${ticker}?period=${period}&interval=${interval}`);
  }

  getStockInfo(ticker) {
    return this.request(`/data/stock/${ticker}/info`);
  }

  getMarketOverview() {
    return this.request('/data/market/overview');
  }

  // ── Analiz ──
  getTechnicalAnalysis(ticker, period = '1y') {
    return this.request(`/analysis/technical/${ticker}?period=${period}`);
  }

  getIndicatorSeries(ticker, period = '6mo') {
    return this.request(`/analysis/indicators/${ticker}?period=${period}`);
  }

  getSupportResistance(ticker) {
    return this.request(`/analysis/support-resistance/${ticker}`);
  }

  getTrend(ticker) {
    return this.request(`/analysis/trend/${ticker}`);
  }

  scanStocks(group = 'bist30', minScore = 60) {
    return this.request(`/analysis/scan?group=${group}&min_score=${minScore}`);
  }

  // ── Sinyaller ──
  generateSignal(ticker, period = '1y') {
    return this.request(`/signals/generate/${ticker}?period=${period}`);
  }

  quickSignal(ticker) {
    return this.request(`/signals/quick/${ticker}`);
  }

  scanSignals(group = 'bist30', quick = true, minScore = 0) {
    return this.request(`/signals/scan?group=${group}&quick=${quick}&min_score=${minScore}`);
  }

  getFundamental(ticker) {
    return this.request(`/signals/fundamental/${ticker}`);
  }

  mlPredict(ticker) {
    return this.request(`/signals/ml/predict/${ticker}`);
  }

  mlTrain(ticker, period = '2y') {
    return this.request(`/signals/ml/train/${ticker}?period=${period}`, { method: 'POST' });
  }

  getRiskAnalysis(ticker, capital = 100000, riskPerTrade = 0.02) {
    return this.request(`/signals/risk/${ticker}?capital=${capital}&risk_per_trade=${riskPerTrade}`);
  }

  // ── Portföy ──
  buyStock(ticker, quantity, price, notes = '') {
    return this.request('/portfolio/buy', {
      method: 'POST', body: JSON.stringify({ ticker, quantity, price, notes }),
    });
  }

  sellStock(ticker, quantity, price, notes = '') {
    return this.request('/portfolio/sell', {
      method: 'POST', body: JSON.stringify({ ticker, quantity, price, notes }),
    });
  }

  getPortfolioSummary() {
    return this.request('/portfolio/summary');
  }

  getPortfolioHoldings() {
    return this.request('/portfolio/holdings');
  }

  getPortfolioTrades(ticker = null) {
    return this.request(`/portfolio/trades${ticker ? `?ticker=${ticker}` : ''}`);
  }

  resetPortfolio(capital = 100000) {
    return this.request('/portfolio/reset', {
      method: 'POST', body: JSON.stringify(capital),
    });
  }

  optimizePortfolio(tickers, strategy = 'max_sharpe', period = '1y', maxWeight = 0.30) {
    return this.request('/portfolio/optimize', {
      method: 'POST',
      body: JSON.stringify({ tickers, strategy, period, max_weight: maxWeight }),
    });
  }

  compareStrategies(tickers, period = '1y') {
    return this.request('/portfolio/compare', {
      method: 'POST', body: JSON.stringify({ tickers, period }),
    });
  }

  // ── Backtest ──
  getBacktestStrategies() {
    return this.request('/backtest/strategies');
  }

  runBacktest(strategy, ticker, startDate, endDate, capital = 100000, params = {}) {
    return this.request('/backtest/run', {
      method: 'POST',
      body: JSON.stringify({
        strategy, ticker, start_date: startDate, end_date: endDate,
        initial_capital: capital, params,
      }),
    });
  }

  runWalkForward(strategy, ticker, startDate, endDate, capital = 100000, params = {}, nSplits = 4) {
    return this.request('/backtest/walk-forward', {
      method: 'POST',
      body: JSON.stringify({
        strategy, ticker, start_date: startDate, end_date: endDate,
        initial_capital: capital, params, n_splits: nSplits,
      }),
    });
  }

  // ── Alarmlar ──
  createAlert(ticker, type, condition, targetValue, notes = '') {
    return this.request('/alerts/create', {
      method: 'POST',
      body: JSON.stringify({ ticker, type, condition, target_value: targetValue, notes })
    });
  }

  getAlerts(status = null, ticker = null) {
      let query = '';
      if (status) query += `?status=${status}`;
      if (ticker) query += query ? `&ticker=${ticker}` : `?ticker=${ticker}`;
      return this.request(`/alerts/list${query}`);
  }

  deleteAlert(alertId) {
      return this.request(`/alerts/${alertId}`, { method: 'DELETE' });
  }

  disableAlert(alertId) {
      return this.request(`/alerts/${alertId}/disable`, { method: 'POST' });
  }

  testTriggerAlerts(data) {
      return this.request('/alerts/test-trigger', {
          method: 'POST',
          body: JSON.stringify(data)
      });
  }
}

export const api = new ApiClient();
export default api;
