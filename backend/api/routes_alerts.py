"""
Alarm API Endpoint'leri
"""
from fastapi import APIRouter, HTTPException, Body
from typing import Optional, List, Dict
import logging

from core.alert_manager import alert_manager

logger = logging.getLogger(__name__)
router = APIRouter()

@router.post("/create")
async def create_alert(
    ticker: str = Body(...),
    type: str = Body(..., description="PRICE, RSI, SIGNAL etc."),
    condition: str = Body(..., description=">, <, =="),
    target_value: float = Body(...),
    notes: str = Body("")
):
    """Yeni alarm oluştur"""
    try:
         alert = alert_manager.create_alert(
             ticker=ticker.upper(),
             alert_type=type.upper(),
             condition=condition,
             target_value=target_value,
             notes=notes
         )
         return {"status": "success", "alert": alert}
    except Exception as e:
         logger.error(f"Alarm oluşturma hatası: {e}")
         raise HTTPException(status_code=500, detail=str(e))

@router.get("/list")
async def list_alerts(status: Optional[str] = None, ticker: Optional[str] = None):
    """Alarmları listele"""
    alerts = alert_manager.get_alerts(status=status, ticker=ticker)
    return {"alerts": alerts, "total": len(alerts)}

@router.delete("/{alert_id}")
async def delete_alert(alert_id: str):
    """Alarm sil"""
    success = alert_manager.delete_alert(alert_id)
    if not success:
         raise HTTPException(status_code=404, detail="Alarm bulunamadı")
    return {"status": "success", "message": "Alarm silindi"}

@router.post("/{alert_id}/disable")
async def disable_alert(alert_id: str):
    """"Alarmı devre dışı bırak"""
    success = alert_manager.disable_alert(alert_id)
    if not success:
         raise HTTPException(status_code=404, detail="Alarm bulunamadı")
    return {"status": "success", "message": "Alarm devre dışı"}

@router.post("/test-trigger")
async def test_trigger(data: Dict[str, Dict[str, float]] = Body(..., example={"THYAO": {"PRICE": 310.0}})):
     """Simüle edilmiş piyasa verisiyle alarmları test et. Development ve Test amaçlı."""
     triggered = alert_manager.check_alerts(data)
     return {"status": "success", "triggered": triggered, "count": len(triggered)}
