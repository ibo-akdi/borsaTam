import { useEffect } from 'react';
import Layout from './components/Layout/Layout';
import DashboardView from './components/Dashboard/DashboardView';
import StockAnalysis from './components/Analysis/StockAnalysis';
import SignalPanel from './components/Signals/SignalPanel';
import PortfolioView from './components/Portfolio/PortfolioView';
import BacktestView from './components/Backtest/BacktestView';
import AlertsView from './components/Alerts/AlertsView';
import useStore from './store/useStore';

function PlaceholderView({ title, description }) {
  return (
    <div className="glass-card" style={{ textAlign: 'center', padding: '80px 40px' }}>
      <h2 style={{ fontSize: '1.5rem', fontWeight: 700, marginBottom: 8 }}>{title}</h2>
      <p style={{ color: 'var(--text-muted)', maxWidth: 400, margin: '0 auto' }}>{description}</p>
      <div className="badge badge-purple" style={{ marginTop: 16 }}>Yakında</div>
    </div>
  );
}

function App() {
  const { activeView, fetchTickers } = useStore();

  useEffect(() => {
    fetchTickers('bist30');
  }, []);

  const renderView = () => {
    switch (activeView) {
      case 'dashboard':
        return <DashboardView />;
      case 'analysis':
        return <StockAnalysis />;
      case 'signals':
        return <SignalPanel />;
      case 'portfolio':
        return <PortfolioView />;
      case 'backtest':
        return <BacktestView />;
      case 'alerts':
        return <AlertsView />;
      default:
        return <DashboardView />;
    }
  };

  return (
    <Layout>
      {renderView()}
    </Layout>
  );
}

export default App;
