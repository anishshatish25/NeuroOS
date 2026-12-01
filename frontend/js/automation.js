// Multi-Step Agentic Automation Client

class AutomationManager {
    constructor() {
        this.currentTaskId = null;
        this.pollInterval = null;
    }

    async createPlan(goal) {
        const statusBox = document.getElementById("automationStatusBox");
        const stepsContainer = document.getElementById("automationStepsList");
        if (statusBox) statusBox.style.display = "block";
        if (stepsContainer) stepsContainer.innerHTML = "<div style='color: var(--cyan);'>Analyzing goal and synthesizing execution plan...</div>";

        try {
            const resp = await fetch("/api/automation/plan", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ goal: goal })
            });
            const data = await resp.json();

            if (data.success) {
                this.currentTaskId = data.task_id;
                this.renderPlanSteps(data.steps, data.task_id);
            } else {
                if (stepsContainer) stepsContainer.innerHTML = `<div style="color: var(--neon-red);">Failed to create plan: ${data.message}</div>`;
            }
        } catch (e) {
            if (stepsContainer) stepsContainer.innerHTML = `<div style="color: var(--neon-red);">Error: ${e.message}</div>`;
        }
    }

    renderPlanSteps(steps, taskId) {
        const container = document.getElementById("automationStepsList");
        if (!container) return;

        let html = `
            <div style="display: flex; justify-content: space-between; align-items: center; margin-bottom: 14px;">
                <div style="font-family: var(--font-heading); font-size: 16px; color: var(--cyan);">PLAN: ${steps.length} Sequenced Operations</div>
                <div style="display: flex; gap: 8px;">
                    <button class="btn btn-primary" onclick="window.Automation.executePlan('${taskId}')">Run All Steps</button>
                    <button class="btn btn-secondary" onclick="window.Automation.cancelPlan('${taskId}')">Cancel</button>
                </div>
            </div>
            <div style="display: flex; flex-direction: column; gap: 10px;">
        `;

        steps.forEach(s => {
            html += `
                <div class="card" style="padding: 12px; background: rgba(8, 16, 40, 0.6);" id="stepCard_${s.step_num}">
                    <div style="display: flex; justify-content: space-between; align-items: center;">
                        <span style="font-weight: 600; color: #fff;">Step ${s.step_num}: ${s.description}</span>
                        <span class="badge" style="background: rgba(0, 243, 255, 0.1); color: var(--cyan); padding: 2px 8px; border-radius: 4px; font-size: 11px;">
                            ${s.tool}
                        </span>
                    </div>
                </div>
            `;
        });

        html += `</div>`;
        container.innerHTML = html;
    }

    async executePlan(taskId) {
        const container = document.getElementById("automationStepsList");
        const progressEl = document.getElementById("automationProgressText");
        if (progressEl) progressEl.textContent = "Status: Executing sequenced agentic steps...";

        try {
            const resp = await fetch("/api/automation/execute", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ task_id: taskId, confirmed: true })
            });
            const data = await resp.json();

            if (data.success) {
                if (progressEl) progressEl.textContent = `Status: Complete! Successfully executed ${data.steps_completed} steps.`;
                this.renderExecutionResults(data.results);
            } else {
                if (progressEl) progressEl.textContent = `Status: ${data.message || data.error}`;
            }
        } catch (e) {
            if (progressEl) progressEl.textContent = `Execution error: ${e.message}`;
        }
    }

    renderExecutionResults(results) {
        results.forEach(r => {
            const card = document.getElementById(`stepCard_${r.step_num}`);
            if (card) {
                card.style.borderColor = "var(--neon-green)";
                const resText = r.result.message || JSON.stringify(r.result);
                card.innerHTML += `<div style="margin-top: 8px; font-size: 12px; color: var(--neon-green);">✓ Done: ${resText.substring(0, 120)}...</div>`;
            }
        });
    }

    async cancelPlan(taskId) {
        try {
            await fetch("/api/automation/cancel", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({ task_id: taskId })
            });
            const progressEl = document.getElementById("automationProgressText");
            if (progressEl) progressEl.textContent = "Status: Task cancelled.";
        } catch (e) {}
    }
}

window.Automation = new AutomationManager();

