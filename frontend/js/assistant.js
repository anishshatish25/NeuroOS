// AI Assistant Chat & Orchestration Client

class AssistantManager {
    constructor() {
        this.sessionId = "session_" + Math.random().toString(36).substring(2, 9);
        this.pendingAction = null;
        this.initChat();
    }

    initChat() {
        const input = document.getElementById("chatInput");
        const sendBtn = document.getElementById("chatSendBtn");

        if (input) {
            input.addEventListener("keydown", (e) => {
                if (e.key === "Enter" && !e.shiftKey) {
                    e.preventDefault();
                    this.sendMessage(input.value);
                }
            });
        }

        if (sendBtn) {
            sendBtn.addEventListener("click", () => {
                if (input) this.sendMessage(input.value);
            });
        }
    }

    async sendMessage(text) {
        if (!text || !text.trim()) return;
        const input = document.getElementById("chatInput");
        if (input) input.value = "";

        this.appendMessage("user", text);
        this.showTypingIndicator();

        try {
            const payload = {
                message: text,
                session_id: this.sessionId,
                confirmed: false
            };

            const resp = await fetch("/api/assistant/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify(payload)
            });
            const data = await resp.json();
            this.hideTypingIndicator();

            if (data.requires_confirmation) {
                this.pendingAction = {
                    tool: data.pending_tool,
                    args: data.pending_args
                };
                this.appendConfirmationRequest(data.response, data.pending_tool, data.pending_args);
            } else {
                this.appendMessage("assistant", data.response, data.tool_called, data.tool_result);
                // Also trigger TTS speech playback
                if (window.Voice) {
                    window.Voice.speak(data.response);
                }
            }
        } catch (e) {
            this.hideTypingIndicator();
            this.appendMessage("assistant", "System encountered an error processing your command: " + e.message);
        }
    }

    async confirmPendingAction(confirmed) {
        if (!this.pendingAction) return;
        const tool = this.pendingAction.tool;
        const args = this.pendingAction.args;
        this.pendingAction = null;

        if (!confirmed) {
            this.appendMessage("assistant", `Action '${tool}' was cancelled.`);
            return;
        }

        this.showTypingIndicator();
        try {
            const resp = await fetch("/api/assistant/chat", {
                method: "POST",
                headers: { "Content-Type": "application/json" },
                body: JSON.stringify({
                    message: "Confirmed",
                    session_id: this.sessionId,
                    confirmed: true,
                    pending_tool: tool,
                    pending_args: args
                })
            });
            const data = await resp.json();
            this.hideTypingIndicator();
            this.appendMessage("assistant", data.response, tool, data.tool_result);
            if (window.Voice) window.Voice.speak(data.response);
        } catch (e) {
            this.hideTypingIndicator();
            this.appendMessage("assistant", "Confirmation execution failed: " + e.message);
        }
    }

    appendMessage(role, content, toolName = null, toolResult = null) {
        const container = document.getElementById("chatMessages");
        if (!container) return;

        const bubble = document.createElement("div");
        bubble.className = `chat-bubble ${role}`;

        let html = "";
        if (toolName) {
            html += `<div class="tool-execution-badge"><span style="color: #00f3ff;">⚡ Tool Executed:</span> ${toolName}</div>`;
        }
        html += `<div class="bubble-text">${this.escapeHtml(content).replace(/\n/g, "<br>")}</div>`;

        bubble.innerHTML = html;
        container.appendChild(bubble);
        container.scrollTop = container.scrollHeight;
    }

    appendConfirmationRequest(message, tool, args) {
        const container = document.getElementById("chatMessages");
        if (!container) return;

        const bubble = document.createElement("div");
        bubble.className = "chat-bubble assistant";
        bubble.style.borderColor = "var(--neon-amber)";

        bubble.innerHTML = `
            <div style="color: var(--neon-amber); font-weight: bold; margin-bottom: 6px;">⚠️ Authorization Required</div>
            <div style="margin-bottom: 12px;">${this.escapeHtml(message)}</div>
            <div style="display: flex; gap: 10px;">
                <button class="btn btn-primary" onclick="window.Assistant.confirmPendingAction(true)">Authorize & Execute</button>
                <button class="btn btn-secondary" onclick="window.Assistant.confirmPendingAction(false)">Cancel</button>
            </div>
        `;
        container.appendChild(bubble);
        container.scrollTop = container.scrollHeight;
    }

    showTypingIndicator() {
        const container = document.getElementById("chatMessages");
        if (!container) return;
        const ind = document.createElement("div");
        ind.id = "typingIndicator";
        ind.className = "chat-bubble assistant";
        ind.innerHTML = `<span style="color: var(--cyan);">Thinking & planning...</span>`;
        container.appendChild(ind);
        container.scrollTop = container.scrollHeight;
    }

    hideTypingIndicator() {
        const ind = document.getElementById("typingIndicator");
        if (ind) ind.remove();
    }

    escapeHtml(str) {
        if (!str) return "";
        return str.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;");
    }
}

window.Assistant = new AssistantManager();

