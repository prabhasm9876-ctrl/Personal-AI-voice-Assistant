# Offline AI Assistant Platform

A single-machine, privacy-focused artificial intelligence platform designed to run local Large Language Models (LLMs) and voice processing entirely offline without cloud dependencies.

---

## Overview

The Offline AI Assistant Platform provides a complete web interface and backend API for interacting with locally hosted open-source AI models. Built on top of Ollama, FastAPI, and React, the system processes all data locally on port 127.0.0.1, ensuring zero data leakage and full offline functionality.

---

## Core Features

- **Local Execution & Privacy**: Operates entirely offline using local Ollama instances. No data is sent to external servers or cloud APIs.
- **Dynamic Model Management**: Automatically detects installed local GGUF models and supports on-demand memory preloading directly from the user interface.
- **Inference Telemetry**: Displays real-time generation latency (in milliseconds), system health indicators, and model status metrics.
- **Multimodal Voice Suite**: Includes Speech-to-Text (STT) voice dictation via browser Web Speech API / Vosk, and Text-to-Speech (TTS) audio playback.
- **Code Workbench**: Displays generated code with syntax highlighting, line numbers, language labels, and a single-click copy utility.
- **Session Isolation**: Supports multi-thread conversation management with local storage persistence and JSON export options.
- **Configurable Inference Parameters**: Allows customization of system prompts, temperature settings (0.0 to 1.0), and custom backend API URLs.

---

## Architecture Overview

```
+-----------------------------------------------------------+
|                  React 19 + Vite Frontend                 |
|       (Web Interface, Telemetry, Voice STT/TTS)           |
+-----------------------------+-----------------------------+
                              |
                              | HTTP REST (Port 8000)
                              v
+-----------------------------------------------------------+
|                   FastAPI Backend Engine                  |
|     (api/server.py - Manages Chat & Health Endpoints)      |
+-----------------------------+-----------------------------+
                              |
                              | HTTP REST (Port 11434)
                              v
+-----------------------------------------------------------+
|                  Ollama LLM Execution Engine              |
|        (Hosts models such as Mistral, LLaMA3, Qwen)       |
+-----------------------------------------------------------+
```

---

## Technical Stack

- **Frontend**: React 19, Vite, Vanilla CSS / Tailwind CSS, Lucide React
- **Backend**: Python 3.10+, FastAPI, Uvicorn, Pydantic, Requests
- **Inference Runtime**: Ollama (REST API)
- **Voice Stack**: Vosk STT, Pyttsx3 TTS, Web Speech API

---

## API Reference

| Endpoint | Method | Description |
| :--- | :--- | :--- |
| `/assistant/chat` | `POST` | Processes prompt requests with specified model name, system prompt, and temperature. Returns response text and latency measurements. |
| `/assistant/models` | `GET` | Returns a list of all currently installed Ollama models and their memory sizes. |
| `/assistant/activate` | `POST` | Preloads a specified model into system memory (RAM/VRAM) to reduce initial generation latency. |
| `/health` | `GET` | Returns the operating status of the FastAPI server and the connected Ollama service. |

---

offline-ai-agent/
├── api/
│   └── server.py          # FastAPI application entry point and routes
├── app.py                 # Terminal-based voice and text assistant script
├── app_core.py            # Prompt formatting and core invocation logic
├── llm/
│   └── ollama_llm.py      # Ollama API client implementation
├── voice/                 # Speech-to-Text and Text-to-Speech scripts
│   ├── stt.py
│   ├── tts.py
│   └── assist.py
├── frontend/              # Web application built with React and Vite
│   ├── src/
│   │   ├── components/    # User interface components
│   │   ├── App.jsx        # Main application state and session routing
│   │   └── main.jsx
│   ├── package.json
│   └── vite.config.js
├── README.md              # Project documentation
└── PROJECT_DESCRIPTION.md # Detailed architectural specification
```
