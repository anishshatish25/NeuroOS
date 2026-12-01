import datetime
from typing import Dict, Any
from backend.monitoring.cpu_monitor import CPUMonitor
from backend.monitoring.memory_monitor import MemoryMonitor
from backend.monitoring.disk_monitor import DiskMonitor
from backend.monitoring.process_monitor import ProcessMonitor


class OptimizationAssistant:
    @staticmethod
    def analyze_system_optimization() -> Dict[str, Any]:
        """
        Analyzes real-time metrics and generates actionable recommendations.
        Uses the cached process list — never blocks the request thread.
        """
        recommendations = []
        cpu = CPUMonitor.get_cpu_info()
        mem = MemoryMonitor.get_memory_info()
        disk = DiskMonitor.get_disk_info()
        hogs = ProcessMonitor.get_top_resource_hogs(count=5)

        ram_percent = mem["ram"]["percent"]
        if ram_percent > 75.0:
            top_ram = hogs["top_memory"][0] if hogs["top_memory"] else None
            proc_desc = (
                f"'{top_ram['name']}' (using {top_ram['memory_mb']} MB)"
                if top_ram else "background tasks"
            )
            recommendations.append({
                "category": "Memory",
                "severity": "high" if ram_percent > 85.0 else "medium",
                "title": f"Elevated Memory Pressure ({ram_percent}%)",
                "message": f"Consider closing heavy consumers such as {proc_desc}.",
                "action": "close_process",
                "pid": top_ram["pid"] if top_ram else None,
                "process_name": top_ram["name"] if top_ram else None,
            })

        cpu_percent = cpu["overall_percent"]
        if cpu_percent > 80.0:
            top_cpu = hogs["top_cpu"][0] if hogs["top_cpu"] else None
            recommendations.append({
                "category": "CPU",
                "severity": "high",
                "title": f"High Processor Load ({cpu_percent}%)",
                "message": f"Process '{top_cpu['name'] if top_cpu else 'active process'}' is saturating the CPU.",
                "action": "inspect_process",
                "pid": top_cpu["pid"] if top_cpu else None,
            })

        disk_percent = disk["summary"]["percent"]
        if disk_percent > 85.0:
            recommendations.append({
                "category": "Storage",
                "severity": "high" if disk_percent > 90.0 else "medium",
                "title": f"Low Storage Capacity ({disk_percent}% used)",
                "message": f"Only {disk['summary']['free_gb']} GB free. Run duplicate detector.",
                "action": "scan_duplicates",
            })

        if not recommendations:
            recommendations.append({
                "category": "General",
                "severity": "low",
                "title": "System Operating Efficiently",
                "message": "All CPU, memory, and storage metrics are within optimal thresholds.",
                "action": "none",
            })

        return {
            "timestamp": datetime.datetime.utcnow().isoformat(),
            "system_health": (
                "Optimal"
                if len(recommendations) == 1 and recommendations[0]["severity"] == "low"
                else "Attention Recommended"
            ),
            "recommendations": recommendations,
            "top_memory_consumers": hogs["top_memory"],
            "top_cpu_consumers": hogs["top_cpu"],
        }
