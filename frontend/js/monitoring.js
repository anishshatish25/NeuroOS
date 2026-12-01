// Live System Monitoring and WebSocket Stream Handler

class MonitoringManager {
    constructor() {
        this.socket = null;
        this.cpuHistory = [];
        this.ramHistory = [];
        this.labels = [];
        this.chart = null;
        this.initCharts();
        this.initWebSocket();
    }

    initWebSocket() {
        const protocol = window.location.protocol === "https:" ? "wss:" : "ws:";
        const wsUrl = `${protocol}//${window.location.host}/ws/telemetry`;

        try {
            this.socket = new WebSocket(wsUrl);

            this.socket.onopen = () => {
                console.log("Telemetry WebSocket connected.");
            };

            this.socket.onmessage = (event) => {
                const data = JSON.parse(event.data);
                if (data.type === "telemetry") {
                    this.updateUI(data);
                }
            };

            this.socket.onclose = () => {
                console.warn("WebSocket closed. Reconnecting in 3s...");
                setTimeout(() => this.initWebSocket(), 3000);
            };

            this.socket.onerror = () => {
                // Fallback to polling
                this.pollOverview();
            };
        } catch (e) {
            this.pollOverview();
        }
    }

    async pollOverview() {
        try {
            const resp = await fetch("/api/system/overview");
            const data = await resp.json();
            if (data.success) {
                this.updateUI({
                    cpu: data.cpu,
                    memory: data.memory,
                    disk: data.disk,
                    network: data.network,
                    timestamp: new Date().toLocaleTimeString()
                });
            }
        } catch (e) {}
        setTimeout(() => this.pollOverview(), 2000);
    }

    updateUI(data) {
        // 1. Top bar pills
        const cpuPill = document.getElementById("pillCpuVal");
        const ramPill = document.getElementById("pillRamVal");
        const netPill = document.getElementById("pillNetVal");

        if (cpuPill && data.cpu) cpuPill.textContent = `${data.cpu.overall_percent}%`;
        if (ramPill && data.memory) ramPill.textContent = `${data.memory.ram.percent}%`;
        if (netPill && data.network) netPill.textContent = `↓${data.network.download_rate_kbps} KB/s`;

        // 2. Dashboard cards
        const dashCpu = document.getElementById("dashCpuVal");
        const dashCpuBar = document.getElementById("dashCpuBar");
        if (dashCpu && data.cpu) {
            dashCpu.textContent = `${data.cpu.overall_percent}%`;
            if (dashCpuBar) dashCpuBar.style.width = `${data.cpu.overall_percent}%`;
        }

        const dashRam = document.getElementById("dashRamVal");
        const dashRamBar = document.getElementById("dashRamBar");
        if (dashRam && data.memory) {
            dashRam.textContent = `${data.memory.ram.used_gb} / ${data.memory.ram.total_gb} GB (${data.memory.ram.percent}%)`;
            if (dashRamBar) dashRamBar.style.width = `${data.memory.ram.percent}%`;
        }

        const dashDisk = document.getElementById("dashDiskVal");
        const dashDiskBar = document.getElementById("dashDiskBar");
        if (dashDisk && data.disk) {
            dashDisk.textContent = `${data.disk.summary.used_gb} / ${data.disk.summary.total_gb} GB (${data.disk.summary.percent}%)`;
            if (dashDiskBar) dashDiskBar.style.width = `${data.disk.summary.percent}%`;
        }

        const dashNet = document.getElementById("dashNetVal");
        if (dashNet && data.network) {
            dashNet.textContent = `↑ ${data.network.upload_rate_kbps} KB/s | ↓ ${data.network.download_rate_kbps} KB/s`;
        }

        // 3. Update Chart
        if (this.chart && data.cpu && data.memory) {
            const timeStr = data.timestamp || new Date().toLocaleTimeString();
            this.labels.push(timeStr);
            this.cpuHistory.push(data.cpu.overall_percent);
            this.ramHistory.push(data.memory.ram.percent);

            if (this.labels.length > 20) {
                this.labels.shift();
                this.cpuHistory.shift();
                this.ramHistory.shift();
            }

            this.chart.update("none");
        }

        // 4. Update top processes table if on monitoring view
        if (data.top_processes) {
            this.renderProcesses(data.top_processes);
        }
    }

    renderProcesses(procs) {
        const tbody = document.getElementById("processesTableBody");
        if (!tbody) return;

        tbody.innerHTML = procs.map(p => `
            <tr>
                <td style="font-family: var(--font-mono);">${p.pid}</td>
                <td style="font-weight: 500;">${p.name}</td>
                <td><span style="color: var(--cyan);">${p.cpu_percent}%</span></td>
                <td>${p.memory_percent}% (${p.memory_mb || 0} MB)</td>
                <td>
                    <button class="btn btn-secondary" style="padding: 2px 8px; font-size: 11px;" 
                        onclick="window.Monitoring.terminateProcess(${p.pid}, '${p.name}')">
                        End
                    </button>
                </td>
            </tr>
        `).join("");
    }

    async terminateProcess(pid, name) {
        if (!confirm(`Are you sure you want to terminate process '${name}' (PID: ${pid})?`)) return;
        try {
            const resp = await fetch("/api/processes/terminate", {
                method: "POST",
                headers: {"Content-Type": "application/json"},
                body: JSON.stringify({pid: pid, force: false})
            });
            const data = await resp.json();
            alert(data.message);
        } catch (e) {
            alert("Error terminating process: " + e);
        }
    }

    initCharts() {
        const canvas = document.getElementById("systemMetricsChart");
        if (!canvas || typeof Chart === "undefined") return;

        this.chart = new Chart(canvas, {
            type: "line",
            data: {
                labels: this.labels,
                datasets: [
                    {
                        label: "CPU Usage %",
                        borderColor: "#00f3ff",
                        backgroundColor: "rgba(0, 243, 255, 0.1)",
                        borderWidth: 2,
                        tension: 0.3,
                        fill: true,
                        data: this.cpuHistory
                    },
                    {
                        label: "RAM Usage %",
                        borderColor: "#0a84ff",
                        backgroundColor: "rgba(10, 132, 255, 0.05)",
                        borderWidth: 2,
                        tension: 0.3,
                        fill: true,
                        data: this.ramHistory
                    }
                ]
            },
            options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                    y: {
                        min: 0,
                        max: 100,
                        grid: { color: "rgba(0, 243, 255, 0.08)" },
                        ticks: { color: "#8b9bb4" }
                    },
                    x: {
                        grid: { display: false },
                        ticks: { color: "#8b9bb4" }
                    }
                },
                plugins: {
                    legend: {
                        labels: { color: "#f0f6fc", font: { family: "Rajdhani" } }
                    }
                }
            }
        });
    }
}

window.Monitoring = new MonitoringManager();

