/**
 * Zustand Store — Global state management
 */
import { create } from 'zustand';
import api from '../utils/api';

const useStore = create((set, get) => ({
  // ── State ──
  selectedTicker: 'THYAO',
  selectedPeriod: '1y',
  selectedInterval: '1d',
  tickerGroup: 'bist30',
  
  // Data
  tickers: [],
  stockData: null,
  stockInfo: null,
  technicalAnalysis: null,
  marketOverview: null,
  scanResults: [],
  alerts: [],

  // UI
  sidebarOpen: true,
  activeView: 'dashboard',
  isLoading: false,
  error: null,

  // ── Actions ──
  setSelectedTicker: (ticker) => set({ selectedTicker: ticker }),
  setSelectedPeriod: (period) => set({ selectedPeriod: period }),
  setSelectedInterval: (interval) => set({ selectedInterval: interval }),
  setTickerGroup: (group) => set({ tickerGroup: group }),
  setActiveView: (view) => set({ activeView: view }),
  toggleSidebar: () => set((s) => ({ sidebarOpen: !s.sidebarOpen })),
  setError: (error) => set({ error }),
  clearError: () => set({ error: null }),

  // ── Data fetching ──
  fetchTickers: async (group) => {
    try {
      const data = await api.getTickers(group || get().tickerGroup);
      set({ tickers: data.tickers });
    } catch (err) {
      set({ error: err.message });
    }
  },

  fetchStockData: async (ticker) => {
    const t = ticker || get().selectedTicker;
    set({ isLoading: true, error: null });
    try {
      const data = await api.getStockData(t, get().selectedPeriod, get().selectedInterval);
      set({ stockData: data, isLoading: false });
      return data;
    } catch (err) {
      set({ error: err.message, isLoading: false });
      return null;
    }
  },

  fetchStockInfo: async (ticker) => {
    const t = ticker || get().selectedTicker;
    try {
      const data = await api.getStockInfo(t);
      set({ stockInfo: data });
      return data;
    } catch (err) {
      set({ error: err.message });
      return null;
    }
  },

  fetchTechnicalAnalysis: async (ticker) => {
    const t = ticker || get().selectedTicker;
    set({ isLoading: true, error: null });
    try {
      const data = await api.getTechnicalAnalysis(t, get().selectedPeriod);
      set({ technicalAnalysis: data, isLoading: false });
      return data;
    } catch (err) {
      set({ error: err.message, isLoading: false });
      return null;
    }
  },

  fetchMarketOverview: async () => {
    set({ isLoading: true, error: null });
    try {
      const data = await api.getMarketOverview();
      set({ marketOverview: data, isLoading: false });
      return data;
    } catch (err) {
      set({ error: err.message, isLoading: false });
      return null;
    }
  },

  fetchScanResults: async (group, minScore) => {
    set({ isLoading: true, error: null });
    try {
      const data = await api.scanStocks(
        group || get().tickerGroup,
        minScore || 50
      );
      set({ scanResults: data.results || [], isLoading: false });
      return data;
    } catch (err) {
      set({ error: err.message, isLoading: false });
      return null;
    }
  },

  fetchAlerts: async (status = null, ticker = null) => {
    try {
        const data = await api.getAlerts(status, ticker);
        set({ alerts: data.alerts || [] });
        return data;
    } catch (err) {
        set({ error: err.message });
        return null;
    }
  },
}));

export default useStore;
