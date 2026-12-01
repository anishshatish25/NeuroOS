import datetime
from typing import List, Dict, Any, Optional
from backend.database import SessionLocal, SecurityAlert
from backend.security.audit_logger import AuditLogger

class AnomalyMonitor:
    _recent_cpu_history: List[float] = []
    _recent_mem_history: List[float] = []
    _last_process_count: int = 0

    @classmethod
    def check_system_metrics(cls, cpu_percent: float, mem_percent: float, disk_percent: float, process_count: int) -> List[Dict[str, Any]]:
        """
        Rule-based and threshold checks to detect anomalous operating states.
        Maintains moving baseline for sudden jumps.
        """
        alerts = []
        now = datetime.datetime.utcnow()

        cls._recent_cpu_history.append(cpu_percent)
        if len(cls._recent_cpu_history) > 10:
            cls._recent_cpu_history.pop(0)

        cls._recent_mem_history.append(mem_percent)
        if len(cls._recent_mem_history) > 10:
            cls._recent_mem_history.pop(0)

        # 1. Critical CPU saturation
        if cpu_percent >= 92.0:
            msg = f"Critical CPU load detected: {cpu_percent}%. System responsiveness may be impaired."
            alert_id = AuditLogger.log_security_alert(
                severity="high",
                alert_type="CPU_SATURATION",
                message=msg,
                details={"cpu_percent": cpu_percent}
            )
            alerts.append({"id": alert_id, "severity": "high", "type": "CPU_SATURATION", "message": msg, "time": now.isoformat()})
            
        # 2. Sudden CPU Surge (jump > 50% from rolling average)
        if len(cls._recent_cpu_history) >= 5:
            avg_cpu = sum(cls._recent_cpu_history[:-1]) / (len(cls._recent_cpu_history) - 1)
            if cpu_percent - avg_cpu > 45.0 and cpu_percent > 70.0:
                msg = f"Abnormal CPU surge detected: Jumped from {round(avg_cpu, 1)}% to {cpu_percent}%."
                alert_id = AuditLogger.log_security_alert(
                    severity="medium",
                    alert_type="CPU_SURGE",
                    message=msg,
                    details={"jump": round(cpu_percent - avg_cpu, 1), "current": cpu_percent}
                )
                alerts.append({"id": alert_id, "severity": "medium", "type": "CPU_SURGE", "message": msg, "time": now.isoformat()})

        # 3. High Memory Pressure
        if mem_percent >= 90.0:
            msg = f"Severe RAM consumption: {mem_percent}% used. Potential out-of-memory hazard."
            alert_id = AuditLogger.log_security_alert(
                severity="high",
                alert_type="MEMORY_PRESSURE",
                message=msg,
                details={"mem_percent": mem_percent}
            )
            alerts.append({"id": alert_id, "severity": "high", "type": "MEMORY_PRESSURE", "message": msg, "time": now.isoformat()})

        # 4. Storage Space Depletion
        if disk_percent >= 95.0:
            msg = f"Storage capacity critical: {disk_percent}% disk usage. File write failures imminent."
            alert_id = AuditLogger.log_security_alert(
                severity="critical",
                alert_type="DISK_DEPLETION",
                message=msg,
                details={"disk_percent": disk_percent}
            )
            alerts.append({"id": alert_id, "severity": "critical", "type": "DISK_DEPLETION", "message": msg, "time": now.isoformat()})

        # 5. Process Fork Surge / Process Flood
        if cls._last_process_count > 0:
            proc_diff = process_count - cls._last_process_count
            if proc_diff >= 40:
                msg = f"Unusual process expansion: {proc_diff} new processes spawned rapidly (Total: {process_count})."
                alert_id = AuditLogger.log_security_alert(
                    severity="medium",
                    alert_type="PROCESS_SURGE",
                    message=msg,
                    details={"spawned": proc_diff, "total": process_count}
                )
                alerts.append({"id": alert_id, "severity": "medium", "type": "PROCESS_SURGE", "message": msg, "time": now.isoformat()})
                
        cls._last_process_count = process_count
        return alerts

    @staticmethod
    def get_all_alerts(limit: int = 50, unread_only: bool = False) -> List[Dict[str, Any]]:
        """Retrieves stored security and anomaly alerts."""
        db = SessionLocal()
        try:
            query = db.query(SecurityAlert)
            if unread_only:
                query = query.filter(SecurityAlert.acknowledged == False)
            alerts = query.order_by(SecurityAlert.timestamp.desc()).limit(limit).all()
            return [
                {
                    "id": a.id,
                    "timestamp": a.timestamp.isoformat(),
                    "severity": a.severity,
                    "alert_type": a.alert_type,
                    "message": a.message,
                    "details": a.details,
                    "acknowledged": a.acknowledged
                }
                for a in alerts
            ]
        finally:
            db.close()

    @staticmethod
    def acknowledge_alert(alert_id: int) -> bool:
        """Marks an alert as acknowledged by the user."""
        db = SessionLocal()
        try:
            alert = db.query(SecurityAlert).filter(SecurityAlert.id == alert_id).first()
            if alert:
                alert.acknowledged = True
                db.commit()
                return True
            return False
        finally:
            db.close()

