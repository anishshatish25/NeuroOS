import pytest
from backend.monitoring.cpu_monitor import CPUMonitor
from backend.monitoring.memory_monitor import MemoryMonitor
from backend.monitoring.disk_monitor import DiskMonitor
from backend.monitoring.network_monitor import NetworkMonitor
from backend.monitoring.process_monitor import ProcessMonitor

def test_cpu_monitor():
    cpu = CPUMonitor.get_cpu_info()
    assert "overall_percent" in cpu
    assert isinstance(cpu["overall_percent"], float)
    assert 0.0 <= cpu["overall_percent"] <= 100.0
    assert "per_core_percent" in cpu
    assert len(cpu["per_core_percent"]) >= 1

def test_memory_monitor():
    mem = MemoryMonitor.get_memory_info()
    assert "ram" in mem
    assert "total_gb" in mem["ram"]
    assert "percent" in mem["ram"]
    assert 0.0 <= mem["ram"]["percent"] <= 100.0

def test_disk_monitor():
    disk = DiskMonitor.get_disk_info()
    assert "disks" in disk
    assert "summary" in disk
    assert disk["summary"]["total_gb"] > 0

def test_network_monitor():
    net = NetworkMonitor.get_network_info()
    assert "total_sent_mb" in net
    assert "total_recv_mb" in net
    assert "download_rate_kbps" in net

def test_process_monitor():
    procs = ProcessMonitor.get_processes(limit=10)
    assert len(procs) > 0
    first = procs[0]
    assert "pid" in first
    assert "name" in first
    assert "cpu_percent" in first

