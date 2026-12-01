from fastapi import APIRouter
from pydantic import BaseModel
from backend.monitoring.process_monitor import ProcessMonitor

router = APIRouter(prefix="/api/processes", tags=["Processes"])


class TerminateRequest(BaseModel):
    pid: int
    force: bool = False


@router.get("/list")
def list_processes(limit: int = 50):
    # Single iteration — get_top_resource_hogs re-uses the same list
    procs = ProcessMonitor.get_processes(limit=limit)
    top_cpu = sorted(procs, key=lambda x: x['cpu_percent'], reverse=True)[:5]
    top_mem = sorted(procs, key=lambda x: x['memory_mb'], reverse=True)[:5]
    return {
        "success": True,
        "total_returned": len(procs),
        "processes": procs,
        "resource_hogs": {"top_cpu": top_cpu, "top_memory": top_mem}
    }


@router.post("/terminate")
def terminate_process(req: TerminateRequest):
    return ProcessMonitor.terminate_process(pid=req.pid, force=req.force)
