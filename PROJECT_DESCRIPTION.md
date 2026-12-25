# Offline AI Assistant Platform — Technical Summary

## Overview
This application is a local-first AI chat and model-testing platform built with **React 19**, **Vite**, **Tailwind CSS v4**, **FastAPI**, and **Ollama**. LLM inference runs locally over `127.0.0.1` without cloud LLM API keys or external inference dependencies.

> **Voice Privacy Note:** The web UI uses browser Web Speech API (`SpeechRecognition`) for dictation, which in browsers like Chrome may route audio through vendor cloud services. Fully offline voice input is available via the optional CLI script (`app.py`), which uses local Vosk STT and `pyttsx3` TTS.

---

## Implemented Capabilities

1. **Local LLM Inference** — Connects to a local Ollama REST server (`OLLAMA_BASE_URL`, default `http://127.0.0.1:11434`) using non-streaming `/api/generate`.
2. **Dynamic Model Discovery** — Fetches locally installed Ollama models and their sizes from `/api/tags`.
3. **In-App Model Preloading** — Calls `POST /assistant/activate` with `prompt: ""`, `stream: false`, and `keep_alive: "5m"` to load a model into memory before chatting.
4. **Configurable Generation Parameters** — Custom system prompt, temperature slider (`0.0`–`1.0` in UI; `0.0`–`2.0` validated in API), token limit (`num_predict`), and API endpoint configuration.
5. **Local Session Management** — Multi-thread chat history stored in browser `localStorage` with thread creation, switching, deletion, clearing, and JSON export. *(Each prompt is currently sent as a single turn; multi-turn memory is planned.)*
6. **Voice Controls (STT/TTS)** — Browser dictation and speech synthesis playback in the web UI; offline Vosk STT + `pyttsx3` TTS in the CLI.
7. **Health & Error Reporting** — `/health` reports FastAPI and Ollama status without crashing when Ollama is offline; API errors return accurate HTTP status codes (`400`, `404`, `503`, `504`, `500`) and actionable messages (e.g., `ollama pull <model>` hints).
8. **Latency Telemetry** — Tracks per-response generation time in milliseconds (`latency_ms`) and running average latency per thread.
9. **Formatted Code Blocks** — Extracts fenced Markdown code blocks with language headers and 1-click copy.

---

## Tech Stack
- **Frontend:** React 19, Vite, Tailwind CSS v4, Lucide React
- **Backend:** Python 3.10+, FastAPI, Uvicorn, Pydantic v2, Requests
- **LLM Runtime:** Ollama REST API
- **Optional CLI Voice:** Vosk STT, `sounddevice`, `pyttsx3`

---

## Setup & Running
See [README.md](./README.md#getting-started) for complete installation and startup instructions for Ollama, FastAPI, React, and the optional offline CLI voice mode.
