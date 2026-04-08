import { 
  LayoutDashboard, BarChart3, Signal, Briefcase, 
  FlaskConical, Bell, Settings, ChevronLeft, ChevronRight,
  TrendingUp, Search
} from 'lucide-react';
import useStore from '../../store/useStore';
import './Sidebar.css';

const navItems = [
  { id: 'dashboard', label: 'Dashboard', icon: LayoutDashboard },
  { id: 'analysis', label: 'Hisse Analizi', icon: BarChart3 },
  { id: 'signals', label: 'Sinyaller', icon: Signal },
  { id: 'portfolio', label: 'Portföy', icon: Briefcase },
  { id: 'backtest', label: 'Backtest', icon: FlaskConical },
  { id: 'alerts', label: 'Alertler', icon: Bell },
];

export default function Sidebar() {
  const { activeView, setActiveView, sidebarOpen, toggleSidebar } = useStore();

  return (
    <aside className={`sidebar ${sidebarOpen ? 'open' : 'collapsed'}`}>
      {/* Logo */}
      <div className="sidebar-logo">
        <div className="logo-icon">
          <TrendingUp size={22} />
        </div>
        {sidebarOpen && (
          <div className="logo-text">
            <span className="logo-title">BIST Algo</span>
            <span className="logo-subtitle">Trading Platform</span>
          </div>
        )}
        <button className="sidebar-toggle" onClick={toggleSidebar}>
          {sidebarOpen ? <ChevronLeft size={16} /> : <ChevronRight size={16} />}
        </button>
      </div>

      {/* Search */}
      {sidebarOpen && (
        <div className="sidebar-search">
          <Search size={14} />
          <input type="text" placeholder="Hisse ara..." className="search-input" />
        </div>
      )}

      {/* Navigation */}
      <nav className="sidebar-nav">
        <div className="nav-section-label">{sidebarOpen ? 'ANA MENÜ' : ''}</div>
        {navItems.map(({ id, label, icon: Icon }) => (
          <button
            key={id}
            className={`nav-item ${activeView === id ? 'active' : ''}`}
            onClick={() => setActiveView(id)}
            title={!sidebarOpen ? label : undefined}
          >
            <Icon size={18} />
            {sidebarOpen && <span>{label}</span>}
            {activeView === id && <div className="nav-indicator" />}
          </button>
        ))}
      </nav>

      {/* Bottom */}
      {sidebarOpen && (
        <div className="sidebar-footer">
          <div className="server-status">
            <div className="pulse-dot" />
            <span>Sunucu Aktif</span>
          </div>
        </div>
      )}
    </aside>
  );
}
