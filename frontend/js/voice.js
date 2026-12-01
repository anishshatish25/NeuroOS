// Voice Assistant Module: Web Speech API + Audio Canvas Visualizer + TTS

class VoiceManager {
    constructor() {
        this.recognition = null;
        this.isListening = false;
        this.isSpeaking = false;
        this.canvas = document.getElementById("voiceCanvas");
        this.ctx = this.canvas ? this.canvas.getContext("2d") : null;
        this.animationFrame = null;
        this.wavePhase = 0;
        this.wakeWord = "hey neuro";
        this.wakeWordEnabled = true;

        this.initRecognition();
        this.initCanvas();
    }

    initRecognition() {
        const SpeechRec = window.SpeechRecognition || window.webkitSpeechRecognition;
        if (!SpeechRec) {
            console.warn("Web Speech API not supported in this browser. Fallback text input enabled.");
            return;
        }

        this.recognition = new SpeechRec();
        this.recognition.continuous = false;
        this.recognition.interimResults = false;
        this.recognition.lang = "en-US";

        this.recognition.onstart = () => {
            this.isListening = true;
            this.updateVoiceStatus("Listening...", "active");
        };

        this.recognition.onresult = (event) => {
            const transcript = event.results[0][0].transcript.trim();
            console.log("Transcribed speech:", transcript);
            this.handleTranscribedText(transcript);
        };

        this.recognition.onerror = (event) => {
            console.warn("Speech recognition error:", event.error);
            this.isListening = false;
            this.updateVoiceStatus("Voice Idle", "idle");
        };

        this.recognition.onend = () => {
            this.isListening = false;
            this.updateVoiceStatus("Voice Idle", "idle");
        };
    }

    toggleListening() {
        if (!this.recognition) {
            alert("Speech recognition is not supported in this browser.");
            return;
        }

        if (this.isListening) {
            this.recognition.stop();
            this.isListening = false;
            this.updateVoiceStatus("Voice Idle", "idle");
        } else {
            try {
                this.recognition.start();
            } catch (e) {
                console.error("Recognition start error:", e);
            }
        }
    }

    handleTranscribedText(text) {
        // Check for wake word if present
        let command = text;
        const low = text.toLowerCase();
        if (low.startsWith(this.wakeWord)) {
            command = text.substring(this.wakeWord.length).trim();
        }

        // Put text into chat input and submit
        const input = document.getElementById("chatInput");
        if (input) {
            input.value = command;
            window.Assistant.sendMessage(command);
        }
    }

    speak(text) {
        if (!window.speechSynthesis) return;

        // Cancel existing speech
        window.speechSynthesis.cancel();

        const utterance = new SpeechSynthesisUtterance(text);
        utterance.rate = 1.0;
        utterance.pitch = 1.0;

        utterance.onstart = () => {
            this.isSpeaking = true;
            this.updateVoiceStatus("Speaking...", "speaking");
        };

        utterance.onend = () => {
            this.isSpeaking = false;
            this.updateVoiceStatus("Voice Idle", "idle");
        };

        window.speechSynthesis.speak(utterance);
    }

    updateVoiceStatus(text, state) {
        const statusEl = document.getElementById("orbStatusText");
        const micBtn = document.getElementById("micToggleBtn");
        if (statusEl) statusEl.textContent = text;
        if (micBtn) {
            if (state === "active") micBtn.classList.add("active");
            else micBtn.classList.remove("active");
        }
    }

    initCanvas() {
        if (!this.canvas || !this.ctx) return;
        this.renderWave();
    }

    renderWave() {
        if (!this.ctx) return;
        const width = this.canvas.width = this.canvas.offsetWidth;
        const height = this.canvas.height = this.canvas.offsetHeight;

        this.ctx.clearRect(0, 0, width, height);

        // Draw glowing audio sine wave
        this.ctx.lineWidth = 2;
        this.ctx.strokeStyle = this.isListening ? "#00f3ff" : (this.isSpeaking ? "#0a84ff" : "rgba(0, 243, 255, 0.2)");
        this.ctx.shadowBlur = this.isListening || this.isSpeaking ? 12 : 2;
        this.ctx.shadowColor = "#00f3ff";

        this.ctx.beginPath();
        const amplitude = this.isListening ? 16 : (this.isSpeaking ? 12 : 3);
        const frequency = 0.04;

        for (let x = 0; x < width; x++) {
            const y = (height / 2) + Math.sin(x * frequency + this.wavePhase) * amplitude * Math.sin(x / width * Math.PI);
            if (x === 0) this.ctx.moveTo(x, y);
            else this.ctx.lineTo(x, y);
        }
        this.ctx.stroke();

        this.wavePhase += this.isListening ? 0.15 : (this.isSpeaking ? 0.1 : 0.03);
        requestAnimationFrame(() => this.renderWave());
    }
}

window.Voice = new VoiceManager();

