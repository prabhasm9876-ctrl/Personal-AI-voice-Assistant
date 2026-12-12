# Offline AI Assistant & Workbench

##  Architectural Overview
This application is a **100% single-machine, air-gapped AI platform** designed to operate entirely offline without any external network access or cloud API dependencies. All operations—from UI rendering to LLM inference and voice processing—run locally on your machine over `127.0.0.1`.

---

### Core Pillars & System Capabilities

### 1.Single-Machine Execution
- Operates entirely on `localhost` without internet connectivity.
- Zero data leakage, maximum privacy, and complete local execution.

### 2. Dynamic Ollama Model Discovery
- Auto-detects all locally installed GGUF models directly from the Ollama service (`http://127.0.0.1:11434/api/tags`).

### 3. In-App Model Switching & Preloading
- Dynamic model switching via the UI header.
- In-memory model preloading trigger (`POST /assistant/activate`) to warm up models in VRAM/RAM without needing separate terminal commands (`ollama run`).

### 4.  Generation & Response Management
- Configurable response token bounds (`num_predict`), temperature parameters, and streaming/non-streaming payload handling.

### 5. Conversation Thread Management
- Multi-session chat thread creation, switching, deletion, and thread state isolation.

### 6. Multimodal STT & TTS Voice Suite
- **Speech-to-Text (STT)**: Hands-free voice dictation using browser Web Speech API with live visualizer.
- **Text-to-Speech (TTS)**: Built-in SpeechSynthesis audio read-aloud with playback controls.

### 7.  Fault Tolerance & Offline Error Handling
- Active health checks (`/health`) that handle scenarios where Ollama or FastAPI is offline, displaying clear diagnostic status alerts rather than application crashes.

### 8. Inference Telemetry & Latency Tracking
- Measures exact generation latency in milliseconds (`latency_ms`) per response and calculates running average performance stats.

### 9.  System Prompt & Parameter Engineering
- Customizable System Prompt editor, Temperature slider (`0.0` - `1.0`), and API endpoint configuration panel.

### 10.  Code-Generation Interface & Local Persistence
- Rich Markdown parser with language tags, line numbers, syntax highlighting, and 1-click **Copy Code** functionality.
- Automatic thread persistence via `LocalStorage` and JSON conversation export.

---

## Resume Summary

### **Offline AI Assistant Platform** | *Full-Stack Developer*
- Built a **100% offline, single-machine AI platform** using React 18, Vite, Tailwind CSS, FastAPI, and local Ollama REST APIs.
- Implemented **dynamic local model discovery and in-app model preloading** to switch LLMs (`mistral`, `llama3`) on-the-fly without CLI commands.
- Engineered **real-time inference telemetry** calculating sub-second generation latency (`ms`), system health status, and running performance metrics.
- Developed a **multimodal voice suite (STT/TTS)** alongside a code generation interface featuring syntax-highlighted snippets and 1-click code copying.
- Built **multi-thread conversation management** with `LocalStorage` state persistence and structured JSON export capabilities.
