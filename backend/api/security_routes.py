from fastapi import APIRouter
from pydantic import BaseModel
from backend.security.anomaly_monitor import AnomalyMonitor

router = APIRouter(prefix="/api/security", tags=["Security & Anomaly Center"])

class AckRequest(BaseModel):
    alert_id: int

@router.get("/alerts")
def get_alerts(limit: int = 50, unread_only: bool = False):
    alerts = AnomalyMonitor.get_all_alerts(limit=limit, unread_only=unread_only)
    return {
        "success": True,
        "count": len(alerts),
        "alerts": alerts
    }

@router.post("/acknowledge")
def acknowledge_alert(req: AckRequest):
    success = AnomalyMonitor.acknowledge_alert(req.alert_id)
    return {"success": success, "alert_id": req.alert_id}

