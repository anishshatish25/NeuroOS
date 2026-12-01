import asyncio
import os
import datetime
from pathlib import Path
from contextlib import asynccontextmanager
from fastapi import FastAPI, WebSocket, WebSocketDisconnect, Response
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse, HTMLResponse

from backend.config import settings
from backend.database import init_db, SessionLocal, SystemMetricHistory
from backend.monitoring.cpu_monitor import CPUMonitor
from backend.monitoring.memory_monitor import MemoryMonitor
from backend.monitoring.disk_monitor import DiskMonitor
from backend.monitoring.network_monitor import NetworkMonitor
from backend.monitoring.process_monitor import ProcessMonitor
from backend.security.anomaly_monitor import AnomalyMonitor

# Import API Routers
from backend.api.system_routes import router as system_router
from backend.api.process_routes import router as process_router
from backend.api.assistant_routes import router as assistant_router
from backend.api.voice_routes import router as voice_router
from backend.api.application_routes import router as application_router
from backend.api.file_routes import router as file_router
from backend.api.automation_routes import router as automation_router
from backend.api.prediction_routes import router as prediction_router
from backend.api.security_routes import router as security_router
from backend.api.document_routes import router as document_router
from backend.api.reminder_routes import router as reminder_router
from backend.api.settings_routes import router as settings_router
from backend.api.analytics_routes import router as analytics_router

# Background telemetry recorder task
_collector_running = True

async def background_metric_collector():
    """Background task to record historical telemetry to SQLite every 10s and check anomalies."""
    while _collector_running:
        try:
            cpu = CPUMonitor.get_cpu_info()
            mem = MemoryMonitor.get_memory_info()
            disk = DiskMonitor.get_disk_info()
            net = NetworkMonitor.get_network_info()
            procs = ProcessMonitor.get_processes(limit=100)

            cpu_val = cpu["overall_percent"]
            mem_val = mem["ram"]["percent"]
            disk_val = disk["summary"]["percent"]
            proc_count = len(procs)

            # Record to database
            db = SessionLocal()
            try:
                entry = SystemMetricHistory(
                    timestamp=datetime.datetime.utcnow(),
                    cpu_percent=cpu_val,
                    memory_percent=mem_val,
                    disk_percent=disk_val,
                    net_sent_mb=net["total_sent_mb"],
                    net_recv_mb=net["total_recv_mb"],
                    process_count=proc_count
                )
                db.add(entry)
                db.commit()
            finally:
                db.close()

            # Run real-time anomaly rules
            AnomalyMonitor.check_system_metrics(cpu_val, mem_val, disk_val, proc_count)

        except Exception as e:
            print(f"Error in metric collector: {e}")

        await asyncio.sleep(10)

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    init_db()
    collector_task = None
    if os.environ.get("TESTING") != "true":
        collector_task = asyncio.create_task(background_metric_collector())
    yield
    # Shutdown
    global _collector_running
    _collector_running = False
    if collector_task:
        collector_task.cancel()

app = FastAPI(
    title=settings.APP_NAME,
    version=settings.APP_VERSION,
    description="Futuristic AI-Powered Operating Environment",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include Routers
app.include_router(system_router)
app.include_router(process_router)
app.include_router(assistant_router)
app.include_router(voice_router)
app.include_router(application_router)
app.include_router(file_router)
app.include_router(automation_router)
app.include_router(prediction_router)
app.include_router(security_router)
app.include_router(document_router)
app.include_router(reminder_router)
app.include_router(settings_router)
app.include_router(analytics_router)

@app.get("/api/health")
def health_check():
    return {
        "status": "healthy",
        "app": settings.APP_NAME,
        "version": settings.APP_VERSION,
        "timestamp": datetime.datetime.utcnow().isoformat()
    }

# WebSocket for live hardware monitoring
@app.websocket("/ws/telemetry")
async def websocket_telemetry(websocket: WebSocket):
    await websocket.accept()
    try:
        while True:
            cpu = CPUMonitor.get_cpu_info()
            mem = MemoryMonitor.get_memory_info()
            disk = DiskMonitor.get_disk_info()
            net = NetworkMonitor.get_network_info()
            procs = ProcessMonitor.get_processes(limit=10)

            payload = {
                "type": "telemetry",
                "timestamp": datetime.datetime.now().strftime("%H:%M:%S"),
                "cpu": cpu,
                "memory": mem,
                "disk": disk,
                "network": net,
                "top_processes": procs
            }
            await websocket.send_json(payload)
            await asyncio.sleep(1.0)
    except (WebSocketDisconnect, asyncio.CancelledError):
        pass

# Mount Frontend static files
frontend_dir = Path(__file__).resolve().parent.parent / "frontend"
if frontend_dir.exists():
    app.mount("/static", StaticFiles(directory=str(frontend_dir)), name="static")

    @app.get("/")
    def serve_index():
        resp = FileResponse(str(frontend_dir / "index.html"))
        resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        resp.headers["Pragma"] = "no-cache"
        return resp

    @app.get("/{page}.html")
    def serve_html_pages(page: str):
        page_file = frontend_dir / f"{page}.html"
        resp = FileResponse(str(page_file) if page_file.exists() else str(frontend_dir / "index.html"))
        resp.headers["Cache-Control"] = "no-store, no-cache, must-revalidate, max-age=0"
        return resp
