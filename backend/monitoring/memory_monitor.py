import psutil
from typing import Dict, Any

class MemoryMonitor:
    @staticmethod
    def get_memory_info() -> Dict[str, Any]:
        """Collects real-time RAM and Swap memory metrics with safe fallbacks."""
        vm = psutil.virtual_memory()

        swap_total = 0.0
        swap_used = 0.0
        swap_free = 0.0
        swap_percent = 0.0

        try:
            swap = psutil.swap_memory()
            swap_total = round(swap.total / (1024 ** 3), 2)
            swap_used = round(swap.used / (1024 ** 3), 2)
            swap_free = round(swap.free / (1024 ** 3), 2)
            swap_percent = round(swap.percent, 1)
        except Exception:
            # Fallback if Windows Paging File PDH counter is restricted
            swap_total = round(vm.total / (1024 ** 3), 2)
            swap_used = 0.0
            swap_free = swap_total
            swap_percent = 0.0
        
        return {
            "ram": {
                "total_gb": round(vm.total / (1024 ** 3), 2),
                "available_gb": round(vm.available / (1024 ** 3), 2),
                "used_gb": round(vm.used / (1024 ** 3), 2),
                "percent": round(vm.percent, 1),
                "free_gb": round(vm.free / (1024 ** 3), 2)
            },
            "swap": {
                "total_gb": swap_total,
                "used_gb": swap_used,
                "free_gb": swap_free,
                "percent": swap_percent
            }
        }
