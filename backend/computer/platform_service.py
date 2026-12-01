import os
import platform
import psutil
import datetime
from typing import Dict, Any, Optional

class PlatformService:
    @staticmethod
    def get_system_summary() -> Dict[str, Any]:
        """Returns host operating system details, architecture, and uptime."""
        boot_time = datetime.datetime.fromtimestamp(psutil.boot_time())
        uptime_sec = (datetime.datetime.now() - boot_time).total_seconds()
        
        hours = int(uptime_sec // 3600)
        minutes = int((uptime_sec % 3600) // 60)
        
        # Battery status if laptop
        battery = psutil.sensors_battery()
        battery_info = None
        if battery:
            battery_info = {
                "percent": battery.percent,
                "power_plugged": battery.power_plugged,
                "secs_left": battery.secsleft if battery.secsleft != psutil.POWER_TIME_UNLIMITED else None
            }

        return {
            "os_name": platform.system(),
            "os_release": platform.release(),
            "os_version": platform.version(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "hostname": platform.node(),
            "boot_time": boot_time.isoformat(),
            "uptime": f"{hours}h {minutes}m",
            "uptime_seconds": uptime_sec,
            "battery": battery_info,
            "python_version": platform.python_version()
        }

    @staticmethod
    def is_windows() -> bool:
        return platform.system().lower() == "windows"

    @staticmethod
    def is_linux() -> bool:
        return platform.system().lower() == "linux"

