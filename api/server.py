import time
import requests
from typing import Optional
from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
from app_core import handle_user_input
from llm.ollama_llm import list_local_models, activate_model

app = FastAPI(title="Offline AI Assistant Engine & Model Tester")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # fine for local dev
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class ChatRequest(BaseModel):
    text: str
    model: Optional[str] = "mistral:instruct"
    system_prompt: Optional[str] = None
    temperature: Optional[float] = 0.7
    num_predict: Optional[int] = 2048

class ChatResponse(BaseModel):
    response: str
    latency_ms: int
    model: str = "mistral:instruct"
    status: str = "success"

class ActivateRequest(BaseModel):
    model: str

@app.post("/assistant/chat", response_model=ChatResponse)
def chat(req: ChatRequest):
    start_time = time.time()
    used_model = req.model or "mistral:instruct"
    try:
        reply = handle_user_input(
            req.text,
            custom_system_prompt=req.system_prompt,
            temperature=req.temperature if req.temperature is not None else 0.7,
            model_name=used_model,
            num_predict=req.num_predict if req.num_predict is not None else 2048
        )
        latency = int((time.time() - start_time) * 1000)
        return {
            "response": reply,
            "latency_ms": latency,
            "model": used_model,
            "status": "success"
        }
    except Exception as e:
        latency = int((time.time() - start_time) * 1000)
        return {
            "response": f"Server error: {str(e)}",
            "latency_ms": latency,
            "model": used_model,
            "status": "error"
        }

@app.get("/assistant/models")
def get_models():
    models = list_local_models()
    return {"models": models, "count": len(models)}

@app.post("/assistant/activate")
def activate(req: ActivateRequest):
    start_time = time.time()
    result = activate_model(req.model)
    latency = int((time.time() - start_time) * 1000)
    return {
        "status": result.get("status", "unknown"),
        "message": result.get("message", ""),
        "model": req.model,
        "load_latency_ms": latency
    }

@app.get("/health")
def health():
    ollama_status = "offline"
    models_count = 0
    try:
        res = requests.get("http://127.0.0.1:11434/api/tags", timeout=2)
        if res.status_code == 200:
            ollama_status = "online"
            models_count = len(res.json().get("models", []))
    except Exception:
        ollama_status = "unreachable"

    return {
        "status": "ok",
        "fastapi": "online",
        "ollama": ollama_status,
        "available_models_count": models_count
    }

@app.get("/")
def root():
    return {
        "status": "ok",
        "message": "Offline AI Assistant Engine & Model Tester active",
        "docs": "/docs"
    }

@app.get("/chat")
def chat_get(text: str, model: str = "mistral:instruct"):
    start_time = time.time()
    reply = handle_user_input(text, model_name=model)
    latency = int((time.time() - start_time) * 1000)
    return {"response": reply, "latency_ms": latency, "model": model}
