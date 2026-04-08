"""
Alarm Yönetim Motoru — Fiyat, indikatör ve sinyal bazlı alarmlar
"""
import logging
from datetime import datetime
from typing import Dict, List, Optional
import uuid

logger = logging.getLogger(__name__)

class AlertManager:
    def __init__(self):
        # In-memory alert storage (id -> alert)
        self.alerts: Dict[str, Dict] = {}
        # Gelecekte eklenebilecek event emitter (websocket için vs)
        self.trigger_callbacks = []

    def create_alert(self, ticker: str, alert_type: str, condition: str, target_value: float, notes: str = "") -> dict:
        """
        Yeni bir alarm oluştur.
        alert_type: "PRICE", "RSI", "MACD", "SIGNAL"
        condition: ">", "<", "==", "CROSS_UP", "CROSS_DOWN"
        """
        alert_id = str(uuid.uuid4())
        alert = {
            "id": alert_id,
            "ticker": ticker.upper(),
            "type": alert_type.upper(),
            "condition": condition,
            "target_value": float(target_value),
            "notes": notes,
            "status": "ACTIVE", # ACTIVE, TRIGGERED, DISABLED
            "created_at": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "triggered_at": None
        }
        self.alerts[alert_id] = alert
        logger.info(f"Alarm Yaratıldı: {alert['ticker']} {alert['type']} {alert['condition']} {alert['target_value']}")
        return alert

    def get_alerts(self, status: Optional[str] = None, ticker: Optional[str] = None) -> List[Dict]:
        """Alarmları filtrele"""
        filtered = list(self.alerts.values())
        if status:
            filtered = [a for a in filtered if a["status"] == status.upper()]
        if ticker:
            filtered = [a for a in filtered if a["ticker"] == ticker.upper()]
        return sorted(filtered, key=lambda x: x["created_at"], reverse=True)

    def trigger_alert(self, alert_id: str, current_value: float) -> Optional[dict]:
        """Alarmı tetikle ve durumunu güncelle"""
        if alert_id in self.alerts and self.alerts[alert_id]["status"] == "ACTIVE":
            self.alerts[alert_id]["status"] = "TRIGGERED"
            self.alerts[alert_id]["triggered_at"] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            self.alerts[alert_id]["trigger_value"] = current_value
            
            # Callback'leri çalıştır (Örn: websocket veya e-posta atma)
            alert = self.alerts[alert_id]
            logger.info(f"🚨 ALARM TETİKLENDİ: {alert['ticker']} {alert['type']} (Hedef: {alert['target_value']}, Güncel: {current_value})")
            
            for callback in self.trigger_callbacks:
                try:
                    callback(alert)
                except Exception as e:
                    logger.error(f"Callback error: {e}")
            
            return alert
        return None

    def delete_alert(self, alert_id: str) -> bool:
        if alert_id in self.alerts:
            del self.alerts[alert_id]
            return True
        return False
        
    def disable_alert(self, alert_id: str) -> bool:
        if alert_id in self.alerts:
             self.alerts[alert_id]["status"] = "DISABLED"
             return True
        return False
        
    def check_alerts(self, current_data: Dict[str, Dict]):
        """
        Sisteme akan verileri (current_data) kontrol eder ve şartı sağlayanları tetikler.
        current_data formatı: {"THYAO": {"PRICE": 300, "RSI": 45}}
        Not: Gerçek zamanlı bir sistemde bu bir background worker tarafından çağrılır.
        Şimdilik endpoint'ten veri geldiğinde test için çağrılacak şekilde tasarlandı.
        """
        triggered_list = []
        for alert_id, alert in self.alerts.items():
            if alert["status"] != "ACTIVE":
                continue
                
            ticker = alert["ticker"]
            if ticker in current_data:
                data = current_data[ticker]
                a_type = alert["type"]
                
                if a_type in data:
                    current_val = float(data[a_type])
                    target_val = alert["target_value"]
                    condition = alert["condition"]
                    
                    is_triggered = False
                    if condition == ">" and current_val > target_val:
                        is_triggered = True
                    elif condition == "<" and current_val < target_val:
                        is_triggered = True
                    elif condition == "==" and current_val == target_val:
                        is_triggered = True
                    # Cross-up / down mantığı için historical data gerekir, şimdilik sadece > / < kontrolü
                    
                    if is_triggered:
                        trig = self.trigger_alert(alert_id, current_val)
                        if trig:
                            triggered_list.append(trig)
                            
        return triggered_list

# Singleton
alert_manager = AlertManager()
