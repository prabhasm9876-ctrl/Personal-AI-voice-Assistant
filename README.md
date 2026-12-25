# Offline AI Assistant Platform

A local web interface, FastAPI backend, and optional CLI voice assistant built on top of **Ollama** for running open-source LLMs locally on your machine.

> **Privacy note:** All LLM inference and chat storage run strictly on `127.0.0.1` via Ollama and browser `localStorage`. In the **web UI**, voice dictation uses the browser's Web Speech API (which may send audio to your browser vendor's speech service, e.g., Google in Chrome). For fully offline speech-to-text, use the optional CLI script (`app.py`) powered by **Vosk**.

---

## Features (Currently Implemented)

- **Local LLM Inference**: Talks to your local Ollama instance over HTTP (`127.0.0.1:11434`).
- **Dynamic Model Discovery & Preloading**: Lists installed Ollama models with sizes (`/assistant/models`) and preloads a selected model into memory (`/assistant/activate`).
- **Latency Tracking & Health Checks**: Reports per-response generation time in milliseconds, running session average, and FastAPI/Ollama connection status (`/health`).
- **Multi-Thread Local Sessions**: Create, switch, clear, delete, and export conversations as JSON (stored in browser `localStorage`).
- **Prompt & Parameter Controls**: Edit the system prompt, temperature (`0.0`–`1.0` in UI, `0.0`–`2.0` in API), and backend API URL.
- **Voice Input & Output**:
  - **Web UI**: Browser Web Speech API dictation (`SpeechRecognition`) and `speechSynthesis` read-aloud.
  - **CLI (`app.py`)**: Offline Vosk speech-to-text and `pyttsx3` text-to-speech.
- **Formatted Code Blocks**: Renders fenced Markdown code blocks with language labels and 1-click copy.

> **Note:** Responses now stream token-by-token over Server-Sent Events (`/assistant/chat/stream`) with Stop/Abort support and live tokens/sec telemetry. Each request currently sends a single turn (`prompt = "User: ...\nAssistant:"`); multi-turn memory, syntax highlighting, and local RAG are on the roadmap below.

---

## Architecture

```
+-----------------------------------------------------------+
|                  React 19 + Vite Frontend                 |
|     (Chat UI, Model Selector, Settings, Browser STT/TTS)  |
+-----------------------------+-----------------------------+
                              |
                              | HTTP REST (127.0.0.1:8000)
                              v
+-----------------------------------------------------------+
|                   FastAPI Backend Engine                  |
|      (api/server.py - Chat, Models, Activate, Health)     |
+-----------------------------+-----------------------------+
                              |
                              | HTTP REST (127.0.0.1:11434)
                              v
+-----------------------------------------------------------+
|                  Ollama LLM Execution Engine              |
|            (Local models e.g. mistral, llama3)            |
+-----------------------------------------------------------+
```

---

## Getting Started

### Prerequisites
- **Ollama** installed ([ollama.com](https://ollama.com))
- **Python 3.10+**
- **Node.js 18+**

### 1. Start Ollama and pull a model
```powershell
ollama serve
ollama pull mistral:instruct
```
*(You can pull any other model, e.g., `llama3.2` or `qwen2.5`, and pick it from the UI dropdown.)*

### 2. Install & start the FastAPI backend
From the repository root:
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1    # On Linux/macOS: source .venv/bin/activate
pip install -r requirements.txt
uvicorn api.server:app --host 127.0.0.1 --port 8000 --reload
```
- Health check: `http://127.0.0.1:8000/health`
- Interactive API docs: `http://127.0.0.1:8000/docs`

### 3. Install & start the React frontend
In a second terminal:
```powershell
cd frontend
npm install
npm run dev
```
Open the URL printed by Vite (default: `http://localhost:5173`).

### Optional: Environment Variables
Copy `.env.example` if you want to override defaults in your shell:
- `OLLAMA_BASE_URL` (default: `http://127.0.0.1:11434`)
- `DEFAULT_MODEL` (default: `mistral:instruct`)
- `CORS_ORIGINS` (default: localhost/127.0.0.1 ports `5173` and `4173`)
- `VOSK_MODEL_PATH` (default: `models/vosk-model-small-en-us`)

### Optional: Offline CLI Voice Assistant (`app.py`)
```powershell
pip install -r requirements-voice.txt
```
Download [`vosk-model-small-en-us-0.15`](https://alphacephei.com/vosk/models), extract it to `models/vosk-model-small-en-us`, then run:
```powershell
python app.py
```

---

## API Reference

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/assistant/chat` | `POST` | Non-streaming prompt endpoint. Returns `{ response, latency_ms, model, status }` with proper HTTP status codes on failure (`400`, `404`, `503`, `504`, `500`). |
| `/assistant/chat/stream` | `POST` | Streams tokens over SSE (`text/event-stream`) with `token`, `done` (`latency_ms`, `ttft_ms`, `tokens_per_sec`), and `error` events. |
| `/assistant/models` | `GET` | Lists installed Ollama models with sizes (GB) and modified dates. |
| `/assistant/activate` | `POST` | Preloads the specified model into memory (`keep_alive: "5m"`). Returns `404` with a `pull` hint if missing, or `503` if Ollama is offline. |
| `/health` | `GET` | Reports FastAPI status, Ollama connectivity (`online` / `unreachable` / `error`), and installed model count. |
| `/chat` | `GET` | Simple query-parameter endpoint (`?text=...&model=...`) for quick testing. |

---

## Project Structure

```
offline-ai-agent/
├── api/
│   └── server.py              # FastAPI routes, validation, CORS, HTTP error mapping
├── llm/
│   └── ollama_llm.py          # Ollama REST client (generate, list models, preload)
├── app_core.py                # Prompt formatting and core invocation logic
├── app.py                     # Optional offline CLI voice & text assistant (Vosk + pyttsx3)
├── voice/                     # Standalone voice/audio helper & test scripts
├── frontend/                  # React 19 + Vite + Tailwind CSS v4 web application
│   ├── src/
│   │   ├── components/        # UI components (Sidebar, Header, ChatFeed, ChatMessage, etc.)
│   │   ├── App.jsx            # Main state, session persistence, API integration
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── .env.example
├── requirements.txt           # Core backend Python dependencies
├── requirements-voice.txt     # Optional CLI voice dependencies
├── README.md
└── PROJECT_DESCRIPTION.md
```

---

## Roadmap

- Multi-turn conversation memory using Ollama's `/api/chat` endpoint
- Token-by-token streaming (SSE) with abort/stop support and TTFT / tok/s telemetry
- Markdown renderer with real syntax highlighting and line numbers
- Backend offline STT endpoint (Vosk / faster-whisper) so web voice stays local
- Local document RAG with source citations
- Automated tests (`pytest` + frontend lint/build CI)
