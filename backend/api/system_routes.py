from fastapi import APIRouter
from backend.monitoring.cpu_monitor import CPUMonitor
from backend.monitoring.memory_monitor import MemoryMonitor
from backend.monitoring.disk_monitor import DiskMonitor
from backend.monitoring.network_monitor import NetworkMonitor
from backend.monitoring.optimization_assistant import OptimizationAssistant
from backend.computer.platform_service import PlatformService
from backend.database import SessionLocal, SystemMetricHistory

router = APIRouter(prefix="/api/system", tags=["System Monitoring"])


@router.get("/overview")
def get_system_overview():
    """Fast overview — skips per-process optimization scan to stay responsive."""
    cpu = CPUMonitor.get_cpu_info()
    mem = MemoryMonitor.get_memory_info()
    disk = DiskMonitor.get_disk_info()
    net = NetworkMonitor.get_network_info()
    platform_info = PlatformService.get_system_summary()
    return {
        "success": True,
        "cpu": cpu,
        "memory": mem,
        "disk": disk,
        "network": net,
        "platform": platform_info,
    }


@router.get("/cpu")
def get_cpu():
    return {"success": True, "cpu": CPUMonitor.get_cpu_info()}


@router.get("/memory")
def get_memory():
    return {"success": True, "memory": MemoryMonitor.get_memory_info()}


@router.get("/disk")
def get_disk():
    return {"success": True, "disk": DiskMonitor.get_disk_info()}


@router.get("/network")
def get_network():
    return {"success": True, "network": NetworkMonitor.get_network_info()}


@router.get("/optimization")
def get_optimization():
    """Optimization analysis (may take a few seconds — iterates processes)."""
    return {"success": True, "optimization": OptimizationAssistant.analyze_system_optimization()}


@router.get("/history")
def get_system_history(limit: int = 50):
    db = SessionLocal()
    try:
        records = (
            db.query(SystemMetricHistory)
            .order_by(SystemMetricHistory.timestamp.desc())
            .limit(limit)
            .all()
        )
        records.reverse()
        return {
            "success": True,
            "count": len(records),
            "history": [
                {
                    "timestamp": r.timestamp.strftime("%H:%M:%S"),
                    "cpu_percent": r.cpu_percent,
                    "memory_percent": r.memory_percent,
                    "disk_percent": r.disk_percent,
                    "process_count": r.process_count,
                    "net_sent_mb": r.net_sent_mb,
                    "net_recv_mb": r.net_recv_mb,
                }
                for r in records
            ],
        }
    finally:
        db.close()
