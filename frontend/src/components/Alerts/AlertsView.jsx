import { useState, useEffect } from 'react';
import { Bell, BellRing, Plus, Trash2, Power, RefreshCw, Activity, Target } from 'lucide-react';
import api from '../../utils/api';
import useStore from '../../store/useStore';
import { formatNumber } from '../../utils/formatters';
import './Alerts.css';

export default function AlertsView() {
  const { tickers, fetchTickers, alerts, fetchAlerts } = useStore();
  const [isLoading, setIsLoading] = useState(false);
  const [isSubmitting, setIsSubmitting] = useState(false);
  const [error, setError] = useState(null);

  // Form State
  const [newAlert, setNewAlert] = useState({
    ticker: 'THYAO',
    type: 'PRICE',
    condition: '>',
    target_value: '',
    notes: ''
  });

  useEffect(() => {
    fetchTickers('bist30');
    loadAlerts();
    
    // Basit bir polling simülasyonu
    const interval = setInterval(() => {
       loadAlerts();
    }, 10000);
    return () => clearInterval(interval);
  }, []);

  const loadAlerts = async () => {
    setIsLoading(true);
    await fetchAlerts();
    setIsLoading(false);
  };

  const handleCreate = async (e) => {
    e.preventDefault();
    setIsSubmitting(true);
    setError(null);
    try {
      await api.createAlert(
        newAlert.ticker,
        newAlert.type,
        newAlert.condition,
        parseFloat(newAlert.target_value),
        newAlert.notes
      );
      setNewAlert(prev => ({ ...prev, target_value: '', notes: '' })); // Reset form
      await loadAlerts();
    } catch (err) {
      setError(err.message);
    }
    setIsSubmitting(false);
  };

  const handleDelete = async (id) => {
    try {
      await api.deleteAlert(id);
      await loadAlerts();
    } catch (err) {
      console.error(err);
    }
  };

  const handleDisable = async (id) => {
    try {
        await api.disableAlert(id);
        await loadAlerts();
    } catch(err) {
        console.error(err);
    }
  };
  
  const handleTestTrigger = async () => {
     try {
         // THYAO için mock trigger datası
         const mockData = {
              "THYAO": {
                  "PRICE": 350.0,
                  "RSI": 75.0,
                  "MACD": 1.5,
                  "SIGNAL": 80.0
              },
              "AKBNK": {
                  "PRICE": 40.0
              }
         }
         await api.testTriggerAlerts(mockData);
         await loadAlerts();
     } catch (err) {
         console.error(err);
     }
  }

  // Stats
  const activeAlerts = alerts.filter(a => a.status === 'ACTIVE').length;
  const triggeredAlerts = alerts.filter(a => a.status === 'TRIGGERED').length;

  return (
    <div className="alerts-view">
      <div className="alerts-header">
        <h2 className="alerts-title">
          <BellRing size={24} className="text-red" />
          Alarm Yönetimi
        </h2>
        <div className="flex gap-2">
           <button className="btn btn-ghost" onClick={handleTestTrigger} title="Alarm Test">
             <Activity size={14} /> Dev Test
           </button>
           <button className="btn btn-primary" onClick={loadAlerts} disabled={isLoading}>
             <RefreshCw size={14} className={isLoading ? 'spin' : ''} /> Yenile
           </button>
        </div>
      </div>

      <div className="grid-3 mb-4">
          <div className="stat-card blue">
              <div className="stat-label">Toplam Alarm</div>
              <div className="stat-value">{alerts.length}</div>
          </div>
          <div className="stat-card green">
              <div className="stat-label">Aktif</div>
              <div className="stat-value">{activeAlerts}</div>
          </div>
          <div className="stat-card red">
              <div className="stat-label">Tetiklenen</div>
              <div className="stat-value">{triggeredAlerts}</div>
          </div>
      </div>

      <div className="alerts-layout">
        <div className="alerts-list-section">
          <div className="glass-card">
            <div className="section-title mb-4">Mevcut Alarmlar</div>
            <div className="table-container">
              <table>
                <thead>
                  <tr>
                    <th>Durum</th>
                    <th>Hisse</th>
                    <th>Koşul</th>
                    <th>Not</th>
                    <th>Tarih</th>
                    <th>İşlem</th>
                  </tr>
                </thead>
                <tbody>
                  {alerts.length === 0 ? (
                    <tr>
                      <td colSpan={6} className="text-center py-8 text-muted">
                        Henüz alarm oluşturulmamış.
                      </td>
                    </tr>
                  ) : (
                    alerts.map(a => (
                      <tr key={a.id} className={a.status === 'TRIGGERED' ? 'bg-red-50' : ''}>
                        <td>
                          <span className={`badge ${
                            a.status === 'ACTIVE' ? 'badge-green' : 
                            a.status === 'TRIGGERED' ? 'badge-red' : 'badge-yellow'
                          }`}>
                            {a.status}
                          </span>
                        </td>
                        <td className="font-bold">{a.ticker}</td>
                        <td className="font-mono text-sm">
                          {a.type} {a.condition} {a.target_value}
                          {a.status === 'TRIGGERED' && (
                              <div className="text-red text-xs mt-1">Tetiklendi: {a.trigger_value}</div>
                          )}
                        </td>
                        <td className="text-sm text-muted max-w-[150px] truncate" title={a.notes}>
                            {a.notes || '—'}
                        </td>
                        <td className="text-xs text-muted">
                           {a.status === 'TRIGGERED' ? a.triggered_at : a.created_at}
                        </td>
                        <td>
                          <div className="flex gap-1">
                              {a.status === 'ACTIVE' && (
                                  <button className="btn btn-icon text-muted" onClick={() => handleDisable(a.id)} title="Devre Dışı Bırak">
                                    <Power size={14} />
                                  </button>
                              )}
                              <button className="btn btn-icon text-red" onClick={() => handleDelete(a.id)} title="Sil">
                                <Trash2 size={14} />
                              </button>
                          </div>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          </div>
        </div>

        <div className="alerts-form-section">
          <div className="glass-card p-6">
            <div className="section-title mb-4 flex items-center gap-2">
                <Target size={18} className="text-blue" /> Yeni Alarm Ekle
            </div>
            
            {error && <div className="text-red text-sm mb-4 bg-red-900/30 p-2 rounded">{error}</div>}

            <form onSubmit={handleCreate} className="flex flex-col gap-4">
              <div className="form-group flex flex-col gap-1">
                <label className="text-xs font-bold text-muted uppercase">Hisse</label>
                <select 
                  className="input" 
                  value={newAlert.ticker} 
                  onChange={e => setNewAlert({...newAlert, ticker: e.target.value})}
                >
                  {tickers.map(t => <option key={t} value={t}>{t}</option>)}
                </select>
              </div>

              <div className="grid grid-cols-2 gap-4">
                <div className="form-group flex flex-col gap-1">
                  <label className="text-xs font-bold text-muted uppercase">Tip</label>
                  <select 
                    className="input" 
                    value={newAlert.type}
                    onChange={e => setNewAlert({...newAlert, type: e.target.value})}
                  >
                    <option value="PRICE">Fiyat</option>
                    <option value="RSI">RSI</option>
                    <option value="MACD">MACD Histogram</option>
                    <option value="SIGNAL">Birleşik Skor</option>
                  </select>
                </div>
                <div className="form-group flex flex-col gap-1">
                  <label className="text-xs font-bold text-muted uppercase">Koşul</label>
                  <select 
                    className="input font-mono" 
                    value={newAlert.condition}
                    onChange={e => setNewAlert({...newAlert, condition: e.target.value})}
                  >
                    <option value=">">&gt; Büyük</option>
                    <option value="<">&lt; Küçük</option>
                    <option value="==">== Eşit</option>
                  </select>
                </div>
              </div>

              <div className="form-group flex flex-col gap-1">
                <label className="text-xs font-bold text-muted uppercase">Hedef Değer</label>
                <input 
                  type="number" 
                  step="0.01"
                  required
                  className="input font-mono" 
                  value={newAlert.target_value}
                  onChange={e => setNewAlert({...newAlert, target_value: e.target.value})}
                  placeholder="Örn: 320.5"
                />
              </div>

              <div className="form-group flex flex-col gap-1">
                <label className="text-xs font-bold text-muted uppercase">Notlar (Opsiyonel)</label>
                <input 
                  type="text" 
                  className="input" 
                  value={newAlert.notes}
                  onChange={e => setNewAlert({...newAlert, notes: e.target.value})}
                  placeholder="Kâr satışı yapılacak"
                />
              </div>

              <button type="submit" className="btn btn-primary mt-2" disabled={isSubmitting}>
                <Plus size={16} /> {isSubmitting ? 'Ekleniyor...' : 'Alarm Oluştur'}
              </button>
            </form>
          </div>
        </div>
      </div>
    </div>
  );
}
