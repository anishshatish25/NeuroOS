"""
Analytics API – aggregates historical telemetry, prediction logs, and
automation task records for the NeuroOS Analytics dashboard view.
"""
import datetime
from fastapi import APIRouter
from backend.database import SessionLocal, SystemMetricHistory, MLPredictionLog, AutomationTask, SecurityAlert

router = APIRouter(prefix="/api/analytics", tags=["Analytics & Reports"])


@router.get("/overview")
def get_analytics_overview():
    """Return aggregated historical data for all analytics charts."""
    db = SessionLocal()
    try:
        # Last 100 telemetry samples (10-second cadence ≈ last 16 minutes)
        metrics = (
            db.query(SystemMetricHistory)
            .order_by(SystemMetricHistory.timestamp.desc())
            .limit(100)
            .all()
        )
        metrics.reverse()  # chronological order

        cpu_history = [{"t": m.timestamp.strftime("%H:%M:%S"), "v": m.cpu_percent} for m in metrics]
        ram_history = [{"t": m.timestamp.strftime("%H:%M:%S"), "v": m.memory_percent} for m in metrics]
        disk_history = [{"t": m.timestamp.strftime("%H:%M:%S"), "v": m.disk_percent} for m in metrics]
        net_sent = [{"t": m.timestamp.strftime("%H:%M:%S"), "v": m.net_sent_mb} for m in metrics]
        net_recv = [{"t": m.timestamp.strftime("%H:%M:%S"), "v": m.net_recv_mb} for m in metrics]

        # Averages
        avg_cpu = round(sum(m.cpu_percent for m in metrics) / len(metrics), 1) if metrics else 0
        avg_ram = round(sum(m.memory_percent for m in metrics) / len(metrics), 1) if metrics else 0
        max_cpu = round(max((m.cpu_percent for m in metrics), default=0), 1)
        max_ram = round(max((m.memory_percent for m in metrics), default=0), 1)

        # Recent prediction log
        preds = (
            db.query(MLPredictionLog)
            .order_by(MLPredictionLog.timestamp.desc())
            .limit(50)
            .all()
        )

        # Automation task summary
        total_tasks = db.query(AutomationTask).count()
        completed_tasks = db.query(AutomationTask).filter(AutomationTask.status == "completed").count()
        failed_tasks = db.query(AutomationTask).filter(AutomationTask.status == "failed").count()

        # Security alert summary
        total_alerts = db.query(SecurityAlert).count()
        unacked_alerts = db.query(SecurityAlert).filter(SecurityAlert.acknowledged == False).count()

        # Recent tasks for the table
        recent_tasks = (
            db.query(AutomationTask)
            .order_by(AutomationTask.created_at.desc())
            .limit(10)
            .all()
        )

        return {
            "success": True,
            "telemetry": {
                "cpu_history": cpu_history,
                "ram_history": ram_history,
                "disk_history": disk_history,
                "net_sent": net_sent,
                "net_recv": net_recv,
                "sample_count": len(metrics),
                "avg_cpu": avg_cpu,
                "avg_ram": avg_ram,
                "max_cpu": max_cpu,
                "max_ram": max_ram,
            },
            "predictions": [
                {
                    "timestamp": p.timestamp.strftime("%H:%M:%S"),
                    "metric": p.target_metric,
                    "model": p.model_name,
                    "value": p.predicted_value,
                    "label": p.predicted_label,
                }
                for p in preds
            ],
            "automation": {
                "total": total_tasks,
                "completed": completed_tasks,
                "failed": failed_tasks,
                "recent": [
                    {
                        "id": t.id,
                        "goal": t.goal,
                        "status": t.status,
                        "steps": t.total_steps,
                        "created_at": t.created_at.strftime("%Y-%m-%d %H:%M") if t.created_at else "",
                    }
                    for t in recent_tasks
                ],
            },
            "security": {
                "total_alerts": total_alerts,
                "unacknowledged": unacked_alerts,
            },
        }
    finally:
        db.close()
