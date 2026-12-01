import psutil
import time
from typing import Dict, Any

class NetworkMonitor:
    _last_io = None
    _last_time = None

    @classmethod
    def get_network_info(cls) -> Dict[str, Any]:
        """Collects real network throughput (upload/download rate) and interface details."""
        try:
            net_io = psutil.net_io_counters()
        except Exception:
            net_io = None

        now = time.time()
        
        sent_rate_kbps = 0.0
        recv_rate_kbps = 0.0
        
        if cls._last_io and cls._last_time and net_io:
            dt = max(now - cls._last_time, 0.001)
            sent_diff = net_io.bytes_sent - cls._last_io.bytes_sent
            recv_diff = net_io.bytes_recv - cls._last_io.bytes_recv
            sent_rate_kbps = round((sent_diff / 1024) / dt, 2)
            recv_rate_kbps = round((recv_diff / 1024) / dt, 2)
            
        cls._last_io = net_io
        cls._last_time = now
        
        interfaces = {}
        try:
            for iface_name, addrs in psutil.net_if_addrs().items():
                ip_list = [addr.address for addr in addrs if addr.family.name in ('AF_INET', 'AF_INET6')]
                if ip_list:
                    interfaces[iface_name] = ip_list
        except Exception:
            pass
                
        return {
            "total_sent_mb": round(net_io.bytes_sent / (1024 ** 2), 2) if net_io else 0.0,
            "total_recv_mb": round(net_io.bytes_recv / (1024 ** 2), 2) if net_io else 0.0,
            "upload_rate_kbps": max(sent_rate_kbps, 0.0),
            "download_rate_kbps": max(recv_rate_kbps, 0.0),
            "packets_sent": net_io.packets_sent if net_io else 0,
            "packets_recv": net_io.packets_recv if net_io else 0,
            "interfaces": interfaces
        }
