# NeuroOS – AI-Powered Intelligent Operating Environment

> A JARVIS-inspired, voice-enabled, agentic AI desktop application powered by Groq LLM, real-time system monitoring, machine learning predictions, and document intelligence.

---

## Abstract

NeuroOS is a final-year MSc AI & Machine Learning project that creates an intelligent layer over the Windows operating system. It combines a Groq-powered conversational AI assistant, real-time hardware telemetry, scikit-learn predictive models, retrieval-augmented document understanding, and a futuristic browser-based desktop interface — all served from a FastAPI Python backend.

---

## Features

| Module | Description |
|---|---|
| **Futuristic Desktop UI** | Dark-navy cyberpunk interface with live telemetry, animated orb, voice visualizer |
| **Groq AI Assistant** | Natural-language commands via LLaMA 3.3 70B with tool-calling and conversation memory |
| **Voice Interface** | Browser Web Speech API (STT + TTS), wake-word detection ("Hey Neuro") |
| **Application Control** | Launch/close Chrome, VS Code, Notepad, Edge, Spotify, and more |
| **AI File Manager** | Browse, search, create, move, delete files with SHA-256 duplicate detection |
| **Agentic Automation** | Multi-step task planner with confirmation gates and execution history |
| **Real-Time Monitoring** | WebSocket-streamed CPU, RAM, disk, network, process table |
| **ML Predictions** | Random Forest CPU/RAM forecasting, workload classification, Isolation Forest anomaly detection |
| **Document RAG** | PDF/DOCX/TXT upload → TF-IDF retrieval → Groq-grounded answers |
| **Security Center** | Rule-based + ML anomaly alerts with acknowledge workflow |
| **Reminders** | SQLite-persisted personal task reminders with due-time scheduling |
| **Analytics** | Historical telemetry charts, ML prediction log, automation history |
| **Settings** | Persistent Groq API key, model, voice, wake-word configuration |

---

## Architecture

```
Browser (HTML/CSS/JS)
        │
        │ REST / WebSocket
        ▼
FastAPI Backend (Python 3.11)
        │
        ├── Core: AgentOrchestrator → GroqService → ToolRegistry → PermissionManager
        ├── Monitoring: CPUMonitor, MemoryMonitor, DiskMonitor, NetworkMonitor (psutil)
        ├── ML Engine: CPUPredictor, MemoryPredictor, WorkloadClassifier, AnomalyDetector
        ├── Computer: ApplicationManager, FileService, AutomationService
        ├── Documents: DocumentReader → RAGService (TF-IDF + Groq)
        ├── Security: AnomalyMonitor, AuditLogger
        └── Database: SQLite via SQLAlchemy (conversations, metrics, alerts, tasks, reminders)
```

---

## Technology Stack

| Layer | Technology |
|---|---|
| Backend | Python 3.11, FastAPI, Uvicorn, Pydantic v2, SQLAlchemy |
| LLM | Groq API (LLaMA 3.3-70B-Versatile / configurable) |
| ML | Scikit-Learn, Pandas, NumPy, Joblib |
| System | Psutil, PyAutoGUI, Subprocess |
| Documents | PyPDF, Python-DOCX, TF-IDF (sklearn) |
| Voice | Web Speech API (browser STT/TTS), pyttsx3 fallback |
| Frontend | HTML5, CSS3, JavaScript (ES6+), Chart.js, WebSockets |
| Database | SQLite |

---

## Project Structure

```
NeuroOS/
├── backend/
│   ├── main.py                  # FastAPI app, WebSocket, background telemetry
│   ├── config.py                # Pydantic settings, .env loader
│   ├── database.py              # SQLAlchemy models + init
│   ├── api/                     # All FastAPI routers (12 modules)
│   ├── core/                    # Groq service, agent orchestrator, tool registry
│   ├── monitoring/              # CPU, RAM, disk, network, process monitors
│   ├── ml_engine/               # Prediction, classification, anomaly models
│   ├── computer/                # App manager, file service, automation
│   ├── documents/               # Document reader, RAG service
│   ├── security/                # Anomaly monitor, audit logger
│   ├── reminders/               # Reminder CRUD service
│   └── models/saved_models/     # Pre-trained joblib model files
├── frontend/
│   ├── index.html               # Single-page application (12 view panels)
│   ├── css/style.css            # Full futuristic theme
│   ├── css/animations.css       # Keyframe animations
│   └── js/                      # app.js, assistant.js, monitoring.js, voice.js, automation.js
├── data/
│   ├── neuroos.db               # SQLite database
│   ├── documents/               # Uploaded document storage
│   └── logs/                    # Audit log
├── scripts/
│   ├── run_neuroos.py           # Production launcher
│   ├── train_models.py          # ML training pipeline CLI
│   └── test_all_endpoints.py   # Integration test suite
├── .env.example
├── requirements.txt
└── README.md
```

---

## Installation

### Requirements

- Python 3.11+
- Windows 10/11 (Linux supported with minor path adjustments)
- A free [Groq API key](https://console.groq.com/)

### Steps

```bash
# 1. Clone or extract the project
cd "Neuro OS"

# 2. Create virtual environment
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate  # Linux/Mac

# 3. Install dependencies
pip install -r requirements.txt

# 4. Configure environment
copy .env.example .env
# Edit .env and set your GROQ_API_KEY
```

### Environment Configuration (`.env`)

```env
GROQ_API_KEY=gsk_your_key_here
GROQ_MODEL=llama-3.3-70b-versatile
HOST=127.0.0.1
PORT=8000
DEBUG=True
VOICE_ENABLED=True
WAKE_WORD=hey neuro
SAFE_MODE=True
DATABASE_URL=sqlite:///./data/neuroos.db
```

---

## Running NeuroOS

```bash
# Start the server
python scripts/run_neuroos.py

# Or directly with uvicorn
python -m uvicorn backend.main:app --host 127.0.0.1 --port 8000

# Open in browser
# http://127.0.0.1:8000
```

The application opens at **http://127.0.0.1:8000**

---

## Training ML Models

Models are pre-trained and saved in `backend/models/saved_models/`. To retrain on current system telemetry:

```bash
# CLI training (generates 240 synthetic samples + real DB history)
python scripts/train_models.py

# Or via the UI: AI Predictions → "Retrain All Models"
# Or via API: POST /api/predictions/train
```

Models trained:
- `cpu_predictor.joblib` — Random Forest Regressor (CPU forecasting)
- `cpu_baseline_linear.joblib` — Linear Regression baseline
- `ram_predictor.joblib` — Random Forest Regressor (RAM forecasting)
- `workload_classifier.joblib` — Random Forest Classifier (4 workload classes)
- `anomaly_detector.joblib` — Isolation Forest (unsupervised anomaly detection)

---

## Voice Assistant

The voice interface uses the browser's Web Speech API:

1. Click the **microphone button** (🎤) in the assistant panel
2. Say **"Hey Neuro"** followed by your command, or use push-to-talk
3. NeuroOS responds in text and speech

**Example commands:**
- "Hey Neuro, what's my CPU usage?"
- "Open Google Chrome"
- "Find duplicate files"
- "Create a folder called AI Projects"
- "Summarize this PDF"
- "Remind me to submit my project tomorrow at 10 AM"
- "Prepare my project workspace"

Wake-word detection works entirely in the browser — no continuous audio recording. The microphone activates only when you click the button.

---

## API Documentation

FastAPI auto-generates interactive docs at:
- **Swagger UI**: http://127.0.0.1:8000/docs
- **ReDoc**: http://127.0.0.1:8000/redoc

### Key Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | `/api/health` | Server health check |
| GET | `/api/system/overview` | Full system snapshot |
| GET | `/api/system/cpu` | CPU metrics |
| GET | `/api/system/memory` | RAM metrics |
| GET | `/api/system/disk` | Disk metrics |
| GET | `/api/system/network` | Network I/O |
| GET | `/api/processes/list` | Running processes |
| POST | `/api/assistant/chat` | Send message to Neuro |
| GET | `/api/assistant/history` | Conversation history |
| GET | `/api/applications/list` | Known applications |
| POST | `/api/applications/launch` | Launch application |
| GET | `/api/files/list` | List directory |
| POST | `/api/files/search` | Search files |
| POST | `/api/files/create-folder` | Create folder |
| POST | `/api/files/delete` | Delete file (confirmed) |
| POST | `/api/files/duplicates` | SHA-256 duplicate scan |
| GET | `/api/predictions/all` | All ML predictions |
| POST | `/api/predictions/train` | Retrain ML models |
| GET | `/api/security/alerts` | Security alerts |
| POST | `/api/documents/upload` | Upload + index document |
| POST | `/api/documents/ask` | Ask document question |
| POST | `/api/automation/plan` | Create agentic task plan |
| POST | `/api/automation/execute` | Execute task plan |
| GET | `/api/analytics/overview` | Analytics data |
| GET | `/api/reminders` | List reminders |
| POST | `/api/reminders/create` | Create reminder |
| WS | `/ws/telemetry` | Live 1-second telemetry stream |

---

## Security Design

- Groq API key is never sent to the frontend — stored server-side only
- All file operations restricted to `ALLOWED_BASE_PATHS` (configured in `.env`)
- Path traversal prevention on every file operation
- LLM cannot directly execute shell commands — all actions go through `ToolRegistry`
- Destructive operations (delete, close app) require explicit user confirmation
- Critical OS processes (lsass, services, csrss) are protected from termination
- Complete audit log at `data/logs/neuroos_audit.log`
- SAFE_MODE flag prevents dangerous operations in production

---

## Running Tests

```bash
# Full integration test suite (server must be running)
python scripts/test_all_endpoints.py

# Unit tests
pytest backend/tests/ -v
```

---

## Limitations

- Voice STT uses browser Web Speech API — requires Chrome/Edge and internet for speech recognition
- GPU monitoring requires optional `gputil` or `pynvml` package (not included by default)
- System temperature monitoring requires platform-specific drivers
- Wake-word is detected client-side via regex pattern matching, not dedicated neural model
- Process CPU % shows 0.0 (cached background thread avoids blocking Windows PDH)

---

## Future Enhancements

1. openWakeWord neural wake-word detection
2. Faster-Whisper local STT via microphone capture
3. GPU monitoring integration
4. ChromaDB vector store for document embedding
5. Email and calendar integration
6. Custom application profiles and shortcut learning
7. LSTM-based time-series forecasting for better prediction
8. Dark/light theme toggle
9. Report export (PDF/CSV)

---

## Demonstration Guide

### Live Demo Steps

1. **Start server**: `python scripts/run_neuroos.py`
2. **Open browser**: http://127.0.0.1:8000
3. **Dashboard**: Show live CPU/RAM cards and telemetry graph
4. **AI Assistant**: Type "Check my system performance" → shows real metrics
5. **Voice**: Click mic → say "Open Calculator" → Neuro launches it
6. **File Manager**: Browse, create a folder, scan duplicates
7. **ML Predictions**: Click "AI Predictions" → show forecasted CPU/RAM/workload
8. **Retrain**: Click "Retrain All Models" → show evaluation metrics
9. **Document RAG**: Upload your project PDF → ask "What is the main contribution?"
10. **Security**: Show Security Center with anomaly alerts
11. **Analytics**: Show historical charts and prediction log
12. **Automation**: Type "Full system health audit" → show multi-step execution
13. **Settings**: Show Groq configuration and persistent settings

---

## Hardware Requirements

| Component | Minimum | Recommended |
|---|---|---|
| CPU | 2 cores | 4+ cores |
| RAM | 4 GB | 8 GB |
| Storage | 2 GB free | 5 GB free |
| OS | Windows 10 | Windows 11 |
| Browser | Chrome 90+ | Chrome 115+ |
| Internet | Required for Groq API | Required for Groq API |

---

## License

MIT License — Academic Project, Final Year MSc AI & Machine Learning
