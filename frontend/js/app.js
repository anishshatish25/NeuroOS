// NeuroOS Master Application Manager

class NeuroApp {
    constructor() {
        this.currentView = "dashboard";
        this.currentDirectory = null;
        this.loadedDocId = null;
        this._analyticsCharts = {};
        this.initEventListeners();
        this.startClock();
        this.loadInitialData();
    }

    initEventListeners() {
        const urlParams = new URLSearchParams(window.location.search);
        const reqView = urlParams.get("view");
        if (reqView) setTimeout(() => this.switchView(reqView), 100);

        document.querySelectorAll(".nav-item").forEach(item => {
            item.addEventListener("click", (e) => {
                e.preventDefault();
                const view = item.getAttribute("data-view");
                if (view) this.switchView(view);
            });
        });

        document.querySelectorAll(".chip").forEach(chip => {
            chip.addEventListener("click", () => {
                const prompt = chip.getAttribute("data-prompt");
                if (prompt) {
                    this.switchView("assistant");
                    window.Assistant.sendMessage(prompt);
                }
            });
        });

        const micBtn = document.getElementById("micToggleBtn");
        if (micBtn) {
            micBtn.addEventListener("click", () => {
                if (window.Voice) window.Voice.toggleListening();
            });
        }
    }

    switchView(viewName) {
        this.currentView = viewName;

        // Update nav + panels (neuroSwitch already did DOM, but sync here too)
        document.querySelectorAll(".nav-item").forEach(item => {
            item.classList.toggle("active", item.getAttribute("data-view") === viewName);
        });
        document.querySelectorAll(".view-panel").forEach(panel => {
            panel.classList.toggle("active", panel.id === `view-${viewName}`);
        });

        // Trigger data loads
        if (viewName === "applications") this.loadApplications();
        if (viewName === "files") this.loadFiles();
        if (viewName === "monitoring") this.loadProcessList();
        if (viewName === "predictions") this.loadPredictions();
        if (viewName === "security") this.loadSecurityAlerts();
        if (viewName === "reminders") this.loadReminders();
        if (viewName === "settings") this.loadSettings();
        if (viewName === "analytics") this.loadAnalytics();
    }

    startClock() {
        const update = () => {
            const now = new Date();
            const timeEl = document.getElementById("clockTime");
            const dateEl = document.getElementById("clockDate");
            if (timeEl) timeEl.textContent = now.toLocaleTimeString();
            if (dateEl) dateEl.textContent = now.toLocaleDateString(undefined, { weekday: 'short', month: 'short', day: 'numeric' });
        };
        update();
        setInterval(update, 1000);
    }

    async loadInitialData() {
        try {
            const resp = await fetch("/api/system/overview");
            const data = await resp.json();
            if (data.success && data.platform) {
                const hostEl = document.getElementById("systemHostName");
                const osEl = document.getElementById("systemOsName");
                if (hostEl) hostEl.textContent = data.platform.hostname;
                if (osEl) osEl.textContent = `${data.platform.os_name} ${data.platform.os_release}`;
            }

            const setResp = await fetch("/api/settings");
            const setData = await setResp.json();
            const statusBadge = document.getElementById("aiEngineStatusBadge");
            const sidebarStatus = document.getElementById("settingsGroqStatus");
            if (statusBadge) {
                if (setData.groq_configured) {
                    statusBadge.textContent = "GROQ LLM ONLINE";
                    statusBadge.style.color = "var(--neon-green)";
                } else {
                    statusBadge.textContent = "CORE READY (OFFLINE)";
                    statusBadge.style.color = "var(--neon-amber)";
                }
            }
            if (sidebarStatus) {
                sidebarStatus.textContent = setData.groq_configured ? "Groq LLM Online" : "Offline Core";
                sidebarStatus.style.color = setData.groq_configured ? "var(--neon-green)" : "var(--neon-amber)";
            }
        } catch (e) {
            console.error("Initial load error:", e);
        }
    }

    // ── APPLICATIONS ─────────────────────────────────────────────────────────
    async loadProcessList() {
        // System Monitor view — load from cached process endpoint
        const tbody = document.getElementById("processesTableBody");
        if (!tbody) return;
        try {
            const resp = await fetch("/api/processes/list?limit=30");
            const data = await resp.json();
            if (data.success && data.processes) {
                tbody.innerHTML = data.processes.map(p => `
                    <tr>
                        <td style="font-family:var(--font-mono);font-size:11px;">${p.pid}</td>
                        <td style="font-weight:500;">${p.name}</td>
                        <td><span style="color:var(--cyan);">${p.cpu_percent}%</span></td>
                        <td>${p.memory_mb} MB</td>
                        <td>
                            ${!p.is_critical
                                ? `<button class="btn btn-secondary" style="padding:2px 8px;font-size:11px;" onclick="window.Monitoring.terminateProcess(${p.pid},'${p.name}')">End</button>`
                                : `<span style="font-size:11px;color:var(--text-muted);">Protected</span>`}
                        </td>
                    </tr>
                `).join("");
            }
        } catch (e) {
            if (tbody) tbody.innerHTML = `<tr><td colspan="5" style="color:var(--neon-red);">Error: ${e.message}</td></tr>`;
        }
    }

    async loadApplications() {
        const grid = document.getElementById("appsGrid");
        if (!grid) return;
        grid.innerHTML = "<div style='color: var(--cyan);'>Scanning installed applications...</div>";
        try {
            const resp = await fetch("/api/applications/list");
            const data = await resp.json();
            if (data.success) {
                grid.innerHTML = data.applications.map(app => `
                    <div class="card" style="display:flex;flex-direction:column;justify-content:space-between;min-height:120px;">
                        <div>
                            <div style="font-weight:600;font-size:15px;color:#fff;">${app.name}</div>
                            <div style="font-size:11px;color:var(--text-muted);margin-top:4px;">Command: ${app.command}</div>
                            <div style="font-size:11px;color:${app.is_installed ? 'var(--neon-green)' : 'var(--text-muted)'};margin-top:2px;">
                                ${app.is_installed ? '● Installed' : '○ Not detected in standard path'}
                            </div>
                        </div>
                        <div style="margin-top:14px;display:flex;gap:8px;">
                            <button class="btn btn-primary" style="padding:4px 12px;font-size:12px;" onclick="window.App.launchApp('${app.id}')">
                                Launch
                            </button>
                        </div>
                    </div>
                `).join("");
            }
        } catch (e) {
            grid.innerHTML = `<div style="color:var(--neon-red);">Error loading apps: ${e.message}</div>`;
        }
    }

    async launchApp(appId) {
        try {
            const resp = await fetch("/api/applications/launch", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ app_name: appId })
            });
            const data = await resp.json();
            alert(data.message);
        } catch (e) {
            alert("Error launching app: " + e.message);
        }
    }

    // ── FILE MANAGER ──────────────────────────────────────────────────────────
    async loadFiles(dirPath = null) {
        const tbody = document.getElementById("filesTableBody");
        const pathEl = document.getElementById("fileCurrentPath");
        if (!tbody) return;
        try {
            const url = dirPath ? `/api/files/list?dir_path=${encodeURIComponent(dirPath)}` : "/api/files/list";
            const resp = await fetch(url);
            const data = await resp.json();
            if (data.success) {
                if (pathEl) pathEl.textContent = data.current_path;
                this.currentDirectory = data.current_path;
                let rowsHtml = "";
                if (data.parent_path) {
                    rowsHtml += `<tr style="cursor:pointer;" onclick="window.App.loadFiles('${data.parent_path.replace(/\\/g, "/")}')">
                        <td colspan="4" style="color:var(--cyan);">📁 .. (Parent Folder)</td></tr>`;
                }
                rowsHtml += data.items.map(item => `
                    <tr>
                        <td style="cursor:pointer;" onclick="${item.is_dir ? `window.App.loadFiles('${item.path.replace(/\\/g, "/")}')` : `window.App.previewFile('${item.path.replace(/\\/g, "/")}')`}">
                            ${item.is_dir ? '📁' : '📄'} <span style="font-weight:500;color:${item.is_dir ? 'var(--cyan)' : '#fff'};">${item.name}</span>
                        </td>
                        <td>${item.size_formatted}</td>
                        <td style="color:var(--text-muted);font-size:12px;">${item.modified_time.split("T")[0]}</td>
                        <td><button class="btn btn-secondary" style="padding:2px 6px;font-size:11px;" onclick="window.App.deleteFile('${item.path.replace(/\\/g, "/")}')">Delete</button></td>
                    </tr>
                `).join("");
                tbody.innerHTML = rowsHtml;
            } else {
                tbody.innerHTML = `<tr><td colspan="4" style="color:var(--neon-red);">${data.message}</td></tr>`;
            }
        } catch (e) {
            tbody.innerHTML = `<tr><td colspan="4" style="color:var(--neon-red);">Error: ${e.message}</td></tr>`;
        }
    }

    async createFolder() {
        const name = prompt("Enter new folder name:");
        if (!name) return;
        try {
            const resp = await fetch("/api/files/create-folder", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ target_dir: this.currentDirectory || "./data", folder_name: name })
            });
            const data = await resp.json();
            alert(data.message);
            this.loadFiles(this.currentDirectory);
        } catch (e) {
            alert("Error: " + e.message);
        }
    }

    async previewFile(path) {
        try {
            const resp = await fetch("/api/files/read", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ file_path: path, max_chars: 5000 })
            });
            const data = await resp.json();
            alert(data.success ? `File Preview:\n\n${data.content.substring(0, 1000)}...` : data.message);
        } catch (e) {
            alert("Error reading file: " + e.message);
        }
    }

    async deleteFile(path) {
        if (!confirm(`Delete '${path}'?`)) return;
        try {
            const resp = await fetch("/api/files/delete", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ target_path: path, confirmed: true })
            });
            const data = await resp.json();
            alert(data.message);
            this.loadFiles(this.currentDirectory);
        } catch (e) {
            alert("Error: " + e.message);
        }
    }

    async findDuplicates() {
        const resBox = document.getElementById("duplicateResultsBox");
        if (resBox) resBox.innerHTML = "<div style='color:var(--cyan);'>Running SHA-256 duplicate analysis...</div>";
        try {
            const resp = await fetch("/api/files/duplicates", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ directory: this.currentDirectory || "./data" })
            });
            const data = await resp.json();
            if (data.success) {
                if (data.duplicate_clusters === 0) {
                    resBox.innerHTML = "<div style='color:var(--neon-green);'>✓ No duplicate files detected.</div>";
                } else {
                    resBox.innerHTML = `
                        <div style="color:var(--neon-amber);margin-bottom:8px;">Found ${data.redundant_files_count} redundant copies across ${data.duplicate_clusters} clusters.</div>
                        ${data.duplicates.map(cluster => `
                            <div style="background:rgba(10,20,50,0.6);padding:8px;border-radius:6px;margin-bottom:6px;">
                                <div style="font-size:11px;color:var(--cyan);">Identical copies (${cluster[0].size_formatted}):</div>
                                ${cluster.map(f => `<div style="font-size:12px;margin-left:10px;">• ${f.path}</div>`).join("")}
                            </div>
                        `).join("")}
                    `;
                }
            }
        } catch (e) {
            if (resBox) resBox.innerHTML = `<div style="color:var(--neon-red);">Error: ${e.message}</div>`;
        }
    }

    // ── ML PREDICTIONS ────────────────────────────────────────────────────────
    async loadPredictions() {
        try {
            const resp = await fetch("/api/predictions/all");
            const data = await resp.json();
            if (data.success) {
                const preds = data.predictions;
                const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
                set("predCpuVal", `${preds.cpu.predicted_cpu}%`);
                set("predRamVal", `${preds.memory.predicted_ram}%`);
                set("predWorkloadVal", preds.workload.workload_class);
                const anomEl = document.getElementById("predAnomalyVal");
                if (anomEl) {
                    anomEl.textContent = preds.anomaly.is_anomaly ? "ANOMALOUS ACTIVITY" : "NORMAL OPERATING STATE";
                    anomEl.style.color = preds.anomaly.is_anomaly ? "var(--neon-red)" : "var(--neon-green)";
                }
                set("predAnomalyReason", preds.anomaly.explanation);
            }
        } catch (e) {
            console.error("Error loading predictions:", e);
        }
    }

    async retrainModels() {
        const btn = document.getElementById("trainModelsBtn");
        if (btn) btn.textContent = "Training in progress...";
        try {
            const resp = await fetch("/api/predictions/train", { method: "POST" });
            const data = await resp.json();
            alert(data.success ? "ML models successfully trained!" : "Training result: " + data.message);
            if (data.success) this.loadPredictions();
        } catch (e) {
            alert("Training error: " + e.message);
        } finally {
            if (btn) btn.textContent = "Retrain All Models";
        }
    }

    // ── SECURITY ──────────────────────────────────────────────────────────────
    async loadSecurityAlerts() {
        const list = document.getElementById("securityAlertsList");
        if (!list) return;
        try {
            const resp = await fetch("/api/security/alerts");
            const data = await resp.json();
            if (data.success) {
                if (data.alerts.length === 0) {
                    list.innerHTML = "<div style='color:var(--neon-green);'>✓ All parameters within safe limits. No unacknowledged alerts.</div>";
                    return;
                }
                list.innerHTML = data.alerts.map(a => `
                    <div class="card" style="margin-bottom:12px;border-left:4px solid ${a.severity === 'critical' ? 'var(--neon-red)' : (a.severity === 'high' ? 'var(--neon-amber)' : 'var(--cyan)')};">
                        <div style="display:flex;justify-content:space-between;">
                            <span style="font-weight:600;color:#fff;">[${a.severity.toUpperCase()}] ${a.alert_type}</span>
                            <span style="font-size:11px;color:var(--text-muted);">${a.timestamp.replace("T"," ").substring(0,19)}</span>
                        </div>
                        <div style="margin:6px 0;color:var(--text-secondary);">${a.message}</div>
                        ${!a.acknowledged
                            ? `<button class="btn btn-secondary" style="padding:2px 10px;font-size:11px;margin-top:6px;" onclick="window.App.acknowledgeAlert(${a.id})">Acknowledge</button>`
                            : '<span style="font-size:11px;color:var(--text-muted);">✓ Acknowledged</span>'}
                    </div>
                `).join("");
            }
        } catch (e) {
            list.innerHTML = `<div style="color:var(--neon-red);">Error: ${e.message}</div>`;
        }
    }

    async acknowledgeAlert(id) {
        try {
            await fetch("/api/security/acknowledge", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ alert_id: id })
            });
            this.loadSecurityAlerts();
        } catch (e) {}
    }

    // ── REMINDERS ─────────────────────────────────────────────────────────────
    async loadReminders() {
        const list = document.getElementById("remindersList");
        if (!list) return;
        try {
            const resp = await fetch("/api/reminders?include_completed=true");
            const data = await resp.json();
            if (data.success) {
                if (data.reminders.length === 0) {
                    list.innerHTML = "<div style='color:var(--text-muted);'>No reminders. Add one below.</div>";
                    return;
                }
                list.innerHTML = data.reminders.map(r => `
                    <div class="card" style="margin-bottom:10px;padding:12px;display:flex;justify-content:space-between;align-items:center;">
                        <div>
                            <div style="font-weight:600;color:${r.is_completed ? 'var(--text-muted)' : '#fff'};text-decoration:${r.is_completed ? 'line-through' : 'none'};">${r.title}</div>
                            <div style="font-size:11px;color:var(--cyan);margin-top:2px;">Due: ${r.due_time.replace("T"," ").substring(0,16)}</div>
                        </div>
                        <div style="display:flex;gap:8px;">
                            ${!r.is_completed ? `<button class="btn btn-primary" style="padding:2px 8px;font-size:11px;" onclick="window.App.completeReminder(${r.id})">Complete</button>` : ''}
                            <button class="btn btn-secondary" style="padding:2px 8px;font-size:11px;" onclick="window.App.deleteReminder(${r.id})">Delete</button>
                        </div>
                    </div>
                `).join("");
            }
        } catch (e) {
            list.innerHTML = `<div style="color:var(--neon-red);">Error: ${e.message}</div>`;
        }
    }

    async createReminder() {
        const title = document.getElementById("newReminderTitle").value;
        const dueTime = document.getElementById("newReminderTime").value;
        if (!title) { alert("Please enter a reminder title."); return; }
        try {
            const resp = await fetch("/api/reminders/create", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    title,
                    due_time: dueTime ? new Date(dueTime).toISOString() : new Date(Date.now() + 3600000).toISOString()
                })
            });
            const data = await resp.json();
            if (data.success) {
                document.getElementById("newReminderTitle").value = "";
                this.loadReminders();
            }
        } catch (e) {
            alert("Error: " + e.message);
        }
    }

    async completeReminder(id) {
        await fetch("/api/reminders/complete", {
            method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ reminder_id: id })
        });
        this.loadReminders();
    }

    async deleteReminder(id) {
        await fetch("/api/reminders/delete", {
            method: "POST", headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ reminder_id: id })
        });
        this.loadReminders();
    }

    // ── SETTINGS ──────────────────────────────────────────────────────────────
    async loadSettings() {
        try {
            const resp = await fetch("/api/settings");
            const data = await resp.json();
            if (data.success) {
                const modelSel = document.getElementById("settingsGroqModel");
                const voiceToggle = document.getElementById("settingsVoiceToggle");
                const wakeWordInput = document.getElementById("settingsWakeWord");
                const statusSpan = document.getElementById("settingsGroqStatus");
                if (modelSel) modelSel.value = data.groq_model || "llama-3.3-70b-versatile";
                if (voiceToggle) voiceToggle.checked = data.voice_enabled;
                if (wakeWordInput) wakeWordInput.value = data.wake_word || "hey neuro";
                if (statusSpan) {
                    statusSpan.textContent = data.groq_configured ? "Configured & Active" : "Not configured (Offline Core)";
                    statusSpan.style.color = data.groq_configured ? "var(--neon-green)" : "var(--neon-amber)";
                }
            }
        } catch (e) {}
    }

    async saveSettings() {
        const apiKey = document.getElementById("settingsGroqKey").value.trim();
        const model = document.getElementById("settingsGroqModel").value;
        const voiceEnabled = document.getElementById("settingsVoiceToggle").checked;
        const wakeWord = document.getElementById("settingsWakeWord").value.trim();
        const payload = { groq_model: model, voice_enabled: voiceEnabled, wake_word: wakeWord };
        if (apiKey) payload.groq_api_key = apiKey;
        try {
            await fetch("/api/settings", {
                method: "POST", headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            alert("Settings saved and persisted.");
            document.getElementById("settingsGroqKey").value = "";
            this.loadInitialData();
            this.loadSettings();
        } catch (e) {
            alert("Error: " + e.message);
        }
    }

    // ── DOCUMENT RAG ──────────────────────────────────────────────────────────
    async uploadDocument() {
        const fileInput = document.getElementById("docFileInput");
        if (!fileInput || !fileInput.files[0]) {
            alert("Please select a document file (.pdf, .docx, .txt, .md).");
            return;
        }
        const formData = new FormData();
        formData.append("file", fileInput.files[0]);
        const statusEl = document.getElementById("docUploadStatus");
        if (statusEl) statusEl.textContent = "Uploading, parsing, chunking, and indexing...";
        try {
            const resp = await fetch("/api/documents/upload", { method: "POST", body: formData });
            const data = await resp.json();
            if (data.success) {
                this.loadedDocId = data.doc_id;
                if (statusEl) statusEl.textContent = `✓ Indexed '${data.file_name}' (${data.chunks_count} chunks, ${data.word_count} words).`;
                document.getElementById("docActiveName").textContent = data.file_name;
            } else {
                if (statusEl) statusEl.textContent = `Failed: ${data.message}`;
            }
        } catch (e) {
            if (statusEl) statusEl.textContent = `Error: ${e.message}`;
        }
    }

    async askDocument() {
        if (!this.loadedDocId) { alert("Upload a document first."); return; }
        const query = document.getElementById("docQuestionInput").value.trim();
        if (!query) return;
        const answerBox = document.getElementById("docAnswerBox");
        if (answerBox) answerBox.innerHTML = "<div style='color:var(--cyan);'>Retrieving grounded excerpts...</div>";
        try {
            const resp = await fetch("/api/documents/ask", {
                method: "POST", headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ doc_id: this.loadedDocId, query, top_k: 3 })
            });
            const data = await resp.json();
            if (data.success) {
                answerBox.innerHTML = `
                    <div style="font-weight:600;color:#fff;margin-bottom:8px;">Answer:</div>
                    <div style="line-height:1.6;margin-bottom:14px;">${data.answer.replace(/\n/g, "<br>")}</div>
                    <div style="font-size:11px;color:var(--text-muted);font-family:var(--font-mono);">
                        Referenced ${data.relevant_chunks.length} grounded excerpts
                    </div>
                `;
            } else {
                answerBox.innerHTML = `<div style="color:var(--neon-red);">${data.message}</div>`;
            }
        } catch (e) {
            if (answerBox) answerBox.innerHTML = `<div style="color:var(--neon-red);">Error: ${e.message}</div>`;
        }
    }

    async summarizeActiveDocument() {
        if (!this.loadedDocId) { alert("Upload a document first."); return; }
        const answerBox = document.getElementById("docAnswerBox");
        if (answerBox) answerBox.innerHTML = "<div style='color:var(--cyan);'>Generating summary...</div>";
        try {
            const resp = await fetch("/api/documents/summarize", {
                method: "POST", headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ doc_id: this.loadedDocId })
            });
            const data = await resp.json();
            if (data.success) {
                answerBox.innerHTML = `
                    <div style="font-weight:600;color:var(--cyan);margin-bottom:8px;">Document Summary:</div>
                    <div style="line-height:1.6;">${data.summary.replace(/\n/g, "<br>")}</div>
                `;
            }
        } catch (e) {
            if (answerBox) answerBox.innerHTML = `<div style="color:var(--neon-red);">Error: ${e.message}</div>`;
        }
    }

    // ── ANALYTICS ─────────────────────────────────────────────────────────────
    async loadAnalytics() {
        try {
            const resp = await fetch("/api/analytics/overview");
            const data = await resp.json();
            if (!data.success) return;

            const t = data.telemetry;
            const set = (id, val) => { const el = document.getElementById(id); if (el) el.textContent = val; };
            set("analyticsAvgCpu", t.avg_cpu + "%");
            set("analyticsMaxCpu", t.max_cpu);
            set("analyticsAvgRam", t.avg_ram + "%");
            set("analyticsMaxRam", t.max_ram);
            set("analyticsTotalTasks", data.automation.total);
            set("analyticsCompletedTasks", data.automation.completed);
            set("analyticsTotalAlerts", data.security.total_alerts);
            set("analyticsUnackedAlerts", data.security.unacknowledged);

            const labels = t.cpu_history.map(d => d.t);
            const mkDs = (label, points, color) => ({
                label, data: points, borderColor: color, backgroundColor: color + "22",
                fill: true, tension: 0.3, pointRadius: 0, borderWidth: 1.5
            });

            this._buildAnalyticsChart("analyticsCpuChart", labels,
                [mkDs("CPU %", t.cpu_history.map(d => d.v), "#00d4ff")]);
            this._buildAnalyticsChart("analyticsRamChart", labels,
                [mkDs("RAM %", t.ram_history.map(d => d.v), "#7b8cff")]);
            this._buildAnalyticsChart("analyticsNetChart", labels, [
                mkDs("Sent MB", t.net_sent.map(d => d.v), "#00f59b"),
                mkDs("Recv MB", t.net_recv.map(d => d.v), "#f5a623")
            ]);

            const tasksTbody = document.getElementById("analyticsTasksTable");
            if (tasksTbody) {
                tasksTbody.innerHTML = data.automation.recent.length === 0
                    ? "<tr><td colspan='5' style='color:var(--text-muted);'>No automation tasks recorded yet.</td></tr>"
                    : data.automation.recent.map(tk => `
                        <tr>
                            <td style="font-family:var(--font-mono);font-size:11px;">${tk.id}</td>
                            <td>${tk.goal}</td>
                            <td style="color:${tk.status==='completed'?'var(--neon-green)':tk.status==='failed'?'var(--neon-red)':'var(--neon-amber)'};">${tk.status.toUpperCase()}</td>
                            <td>${tk.steps}</td>
                            <td style="font-size:11px;color:var(--text-muted);">${tk.created_at}</td>
                        </tr>
                    `).join("");
            }

            const predTbody = document.getElementById("analyticsPredTable");
            if (predTbody) {
                const recent = data.predictions.slice(0, 20);
                predTbody.innerHTML = recent.length === 0
                    ? "<tr><td colspan='5' style='color:var(--text-muted);'>Visit AI Predictions view to generate log entries.</td></tr>"
                    : recent.map(p => `
                        <tr>
                            <td style="font-size:11px;color:var(--text-muted);">${p.timestamp}</td>
                            <td>${p.metric}</td>
                            <td style="font-size:11px;">${p.model}</td>
                            <td>${p.value !== null ? p.value.toFixed(2) : "--"}</td>
                            <td style="color:var(--cyan);">${p.label || "--"}</td>
                        </tr>
                    `).join("");
            }
        } catch (e) {
            console.error("Analytics load error:", e);
        }
    }

    _buildAnalyticsChart(canvasId, labels, datasets) {
        const canvas = document.getElementById(canvasId);
        if (!canvas) return;
        if (this._analyticsCharts[canvasId]) {
            this._analyticsCharts[canvasId].destroy();
        }
        this._analyticsCharts[canvasId] = new Chart(canvas.getContext("2d"), {
            type: "line",
            data: { labels, datasets },
            options: {
                responsive: true, maintainAspectRatio: false, animation: false,
                scales: {
                    x: { ticks: { color: "#6b7a9f", maxTicksLimit: 8, font: { size: 10 } }, grid: { color: "rgba(100,120,180,0.1)" } },
                    y: { ticks: { color: "#6b7a9f", font: { size: 10 } }, grid: { color: "rgba(100,120,180,0.1)" } }
                },
                plugins: { legend: { labels: { color: "#a0aec0", font: { size: 11 } } } }
            }
        });
    }
}

document.addEventListener("DOMContentLoaded", () => {
    window.App = new NeuroApp();
});
