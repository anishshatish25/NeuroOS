import psutil
from typing import Dict, Any, List

class DiskMonitor:
    @staticmethod
    def get_disk_info() -> Dict[str, Any]:
        """Collects real storage disk metrics across all mount points and partitions."""
        partitions = psutil.disk_partitions(all=False)
        disks: List[Dict[str, Any]] = []
        
        total_storage = 0
        used_storage = 0
        free_storage = 0
        
        for part in partitions:
            try:
                usage = psutil.disk_usage(part.mountpoint)
                total_storage += usage.total
                used_storage += usage.used
                free_storage += usage.free
                
                disks.append({
                    "device": part.device,
                    "mountpoint": part.mountpoint,
                    "fstype": part.fstype,
                    "total_gb": round(usage.total / (1024 ** 3), 2),
                    "used_gb": round(usage.used / (1024 ** 3), 2),
                    "free_gb": round(usage.free / (1024 ** 3), 2),
                    "percent": round(usage.percent, 1)
                })
            except (PermissionError, FileNotFoundError):
                continue
                
        try:
            io_counters = psutil.disk_io_counters()
        except Exception:
            io_counters = None

        io_stats = {
            "read_mb": round(io_counters.read_bytes / (1024 ** 2), 2) if io_counters else 0,
            "write_mb": round(io_counters.write_bytes / (1024 ** 2), 2) if io_counters else 0,
            "read_count": io_counters.read_count if io_counters else 0,
            "write_count": io_counters.write_count if io_counters else 0
        }
        
        overall_percent = round((used_storage / total_storage * 100), 1) if total_storage > 0 else 0.0
        
        return {
            "disks": disks,
            "summary": {
                "total_gb": round(total_storage / (1024 ** 3), 2),
                "used_gb": round(used_storage / (1024 ** 3), 2),
                "free_gb": round(free_storage / (1024 ** 3), 2),
                "percent": overall_percent
            },
            "io": io_stats
        }
