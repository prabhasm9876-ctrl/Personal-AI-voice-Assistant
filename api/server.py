import json
import os
import time
from typing import Optional

import requests
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse, StreamingResponse
from pydantic import BaseModel, Field

from app_core import handle_user_input, stream_user_input
from llm.ollama_llm import (
    DEFAULT_MODEL,
    OLLAMA_BASE_URL,
    OllamaServiceError,
    activate_model,
    list_local_models,
)

app = FastAPI(title="Offline AI Assistant Engine & Model Tester")

_default_origins = "http://localhost:5173,http://127.0.0.1:5173,http://localhost:4173,http://127.0.0.1:4173"
allowed_origins = [
    origin.strip()
    for origin in os.getenv("CORS_ORIGINS", _default_origins).split(",")
    if origin.strip()
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=allowed_origins,
    allow_credentials=False,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)


class ChatRequest(BaseModel):
    text: str
    model: Optional[str] = DEFAULT_MODEL
    system_prompt: Optional[str] = None
    temperature: Optional[float] = Field(default=0.7, ge=0.0, le=2.0)
    num_predict: Optional[int] = Field(default=2048, ge=1, le=32768)


class ChatResponse(BaseModel):
    response: str
    latency_ms: int
    model: str = DEFAULT_MODEL
    status: str = "success"


class ActivateRequest(BaseModel):
    model: str = Field(..., min_length=1)


@app.post("/assistant/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    start_time = time.time()
    used_model = req.model.strip() if req.model and req.model.strip() else DEFAULT_MODEL
    try:
        reply = handle_user_input(
            req.text,
            custom_system_prompt=req.system_prompt,
            temperature=req.temperature if req.temperature is not None else 0.7,
            model_name=used_model,
            num_predict=req.num_predict if req.num_predict is not None else 2048,
            raise_on_error=True,
        )
        latency = int((time.time() - start_time) * 1000)
        return {
            "response": reply,
            "latency_ms": latency,
            "model": used_model,
            "status": "success",
        }
    except ValueError as e:
        latency = int((time.time() - start_time) * 1000)
        return JSONResponse(
            status_code=400,
            content={
                "response": str(e),
                "latency_ms": latency,
                "model": used_model,
                "status": "error",
            },
        )
    except OllamaServiceError as e:
        latency = int((time.time() - start_time) * 1000)
        return JSONResponse(
            status_code=e.status_code,
            content={
                "response": e.message,
                "latency_ms": latency,
                "model": used_model,
                "status": "error",
            },
        )
    except Exception as e:
        latency = int((time.time() - start_time) * 1000)
        return JSONResponse(
            status_code=500,
            content={
                "response": f"Server error: {str(e)}",
                "latency_ms": latency,
                "model": used_model,
                "status": "error",
            },
        )


@app.post("/assistant/chat/stream")
def chat_stream(req: ChatRequest):
    start_time = time.time()
    used_model = req.model.strip() if req.model and req.model.strip() else DEFAULT_MODEL
    try:
        chunk_iter = stream_user_input(
            req.text,
            custom_system_prompt=req.system_prompt,
            temperature=req.temperature if req.temperature is not None else 0.7,
            model_name=used_model,
            num_predict=req.num_predict if req.num_predict is not None else 2048,
        )
    except ValueError as e:
        latency = int((time.time() - start_time) * 1000)
        return JSONResponse(
            status_code=400,
            content={"response": str(e), "latency_ms": latency, "model": used_model, "status": "error"},
        )
    except OllamaServiceError as e:
        latency = int((time.time() - start_time) * 1000)
        return JSONResponse(
            status_code=e.status_code,
            content={"response": e.message, "latency_ms": latency, "model": used_model, "status": "error"},
        )

    def event_stream():
        ttft_ms: Optional[int] = None
        try:
            for chunk in chunk_iter:
                token = chunk.get("token", "")
                if token:
                    if ttft_ms is None:
                        ttft_ms = int((time.time() - start_time) * 1000)
                    yield f"data: {json.dumps({'type': 'token', 'content': token})}\n\n"

                if chunk.get("done"):
                    latency = int((time.time() - start_time) * 1000)
                    eval_count = chunk.get("eval_count") or 0
                    eval_duration_ns = chunk.get("eval_duration") or 0
                    tok_per_sec = (
                        round(eval_count / (eval_duration_ns / 1e9), 1)
                        if eval_count and eval_duration_ns
                        else None
                    )
                    done_payload = {
                        "type": "done",
                        "model": used_model,
                        "latency_ms": latency,
                        "ttft_ms": ttft_ms or latency,
                        "tokens_per_sec": tok_per_sec,
                    }
                    yield f"data: {json.dumps(done_payload)}\n\n"
        except OllamaServiceError as e:
            yield f"data: {json.dumps({'type': 'error', 'message': e.message})}\n\n"
        except Exception as e:
            yield f"data: {json.dumps({'type': 'error', 'message': f'Stream error: {str(e)}'})}\n\n"

    return StreamingResponse(
        event_stream(),
        media_type="text/event-stream",
        headers={
            "Cache-Control": "no-cache",
            "Connection": "keep-alive",
            "X-Accel-Buffering": "no",
        },
    )


@app.get("/assistant/models")
def get_models():
    models = list_local_models()
    return {"models": models, "count": len(models)}


@app.post("/assistant/activate")
def activate(req: ActivateRequest):
    start_time = time.time()
    result = activate_model(req.model)
    latency = int((time.time() - start_time) * 1000)
    status_code = int(result.get("http_status", 200 if result.get("status") == "active" else 500))
    return JSONResponse(
        status_code=status_code,
        content={
            "status": result.get("status", "unknown"),
            "message": result.get("message", ""),
            "model": req.model.strip(),
            "load_latency_ms": latency,
        },
    )


@app.get("/health")
def health():
    ollama_status = "offline"
    models_count = 0
    try:
        res = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=2)
        if res.status_code == 200:
            ollama_status = "online"
            models_count = len(res.json().get("models", []))
        else:
            ollama_status = "error"
    except Exception:
        ollama_status = "unreachable"

    return {
        "status": "ok" if ollama_status == "online" else "degraded",
        "fastapi": "online",
        "ollama": ollama_status,
        "available_models_count": models_count,
    }


@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Offline AI Assistant Engine & Model Tester active",
        "docs": "/docs",
    }


@app.get("/chat")
def chat_get(text: str, model: str = DEFAULT_MODEL):
    start_time = time.time()
    try:
        reply = handle_user_input(text, model_name=model, raise_on_error=True)
        latency = int((time.time() - start_time) * 1000)
        return {"response": reply, "latency_ms": latency, "model": model, "status": "success"}
    except ValueError as e:
        latency = int((time.time() - start_time) * 1000)
        return JSONResponse(
            status_code=400,
            content={"response": str(e), "latency_ms": latency, "model": model, "status": "error"},
        )
    except OllamaServiceError as e:
        latency = int((time.time() - start_time) * 1000)
        return JSONResponse(
            status_code=e.status_code,
            content={"response": e.message, "latency_ms": latency, "model": model, "status": "error"},
        )
