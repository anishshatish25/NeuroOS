"""
ProcessMonitor with background-refresh cache.

psutil.process_iter() on Windows can take 4-10 seconds when many processes exist
(antivirus, OneDrive hooks, etc.). We solve this by running enumeration in a
background daemon thread every 8 seconds and serving the cached result instantly.
"""
import threading
import time
import psutil
from typing import List, Dict, Any

CRITICAL_SYSTEM_PROCESSES = {
    "system", "system idle process", "registry", "smss.exe", "csrss.exe",
    "wininit.exe", "services.exe", "lsass.exe", "svchost.exe", "fontdrvhost.exe",
    "winlogon.exe", "explorer.exe", "dwmp.exe", "dwm.exe", "spoolsv.exe",
    "init", "systemd", "kthreadd", "launchd",
}

_cache_lock = threading.Lock()
_process_cache: List[Dict[str, Any]] = []
_cache_ts: float = 0.0
_REFRESH_INTERVAL = 8.0   # seconds between background refreshes


def _build_process_list() -> List[Dict[str, Any]]:
    """Enumerate processes — may be slow; called only from background thread."""
    result = []
    for p in psutil.process_iter(['pid', 'name', 'status', 'num_threads']):
        try:
            info = p.info
            try:
                mi = p.memory_info()
                mem_mb = round(mi.rss / (1024 * 1024), 1)
            except Exception:
                mem_mb = 0.0
            result.append({
                "pid": info['pid'],
                "name": info.get('name') or "Unknown",
                "cpu_percent": 0.0,
                "memory_percent": round(mem_mb / 163.84, 1),   # approx % of 16 GB
                "memory_mb": mem_mb,
                "status": info.get('status') or "unknown",
                "threads": info.get('num_threads') or 1,
                "is_critical": (info.get('name') or "").lower() in CRITICAL_SYSTEM_PROCESSES,
            })
        except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
            continue
    result.sort(key=lambda x: x['memory_mb'], reverse=True)
    return result


def _refresh_loop():
    global _process_cache, _cache_ts
    while True:
        try:
            fresh = _build_process_list()
            with _cache_lock:
                _process_cache = fresh
                _cache_ts = time.time()
        except Exception:
            pass
        time.sleep(_REFRESH_INTERVAL)


# Start the background refresh thread once at import time
_refresh_thread = threading.Thread(target=_refresh_loop, daemon=True, name="ProcessMonitorRefresh")
_refresh_thread.start()

# Give the first refresh a brief head-start
time.sleep(0.05)


class ProcessMonitor:
    @staticmethod
    def get_processes(limit: int = 50) -> List[Dict[str, Any]]:
        """Returns cached process list — always fast (< 1ms)."""
        with _cache_lock:
            snapshot = list(_process_cache)
        return snapshot[:limit]

    @staticmethod
    def get_top_resource_hogs(count: int = 5) -> Dict[str, List[Dict[str, Any]]]:
        procs = ProcessMonitor.get_processes(limit=200)
        top_cpu = sorted(procs, key=lambda x: x['cpu_percent'], reverse=True)[:count]
        top_memory = sorted(procs, key=lambda x: x['memory_mb'], reverse=True)[:count]
        return {"top_cpu": top_cpu, "top_memory": top_memory}

    @staticmethod
    def terminate_process(pid: int, force: bool = False) -> Dict[str, Any]:
        try:
            proc = psutil.Process(pid)
            name = proc.name().lower()
            if name in CRITICAL_SYSTEM_PROCESSES or pid <= 4:
                return {
                    "success": False,
                    "message": f"Security restriction: Cannot terminate '{proc.name()}' (PID {pid}).",
                }
            proc.kill() if force else proc.terminate()
            return {"success": True, "message": f"Process '{proc.name()}' (PID {pid}) terminated."}
        except psutil.NoSuchProcess:
            return {"success": False, "message": f"PID {pid} not found."}
        except psutil.AccessDenied:
            return {"success": False, "message": f"Access denied for PID {pid}."}
        except Exception as e:
            return {"success": False, "message": str(e)}
