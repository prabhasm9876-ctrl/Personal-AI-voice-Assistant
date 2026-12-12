import json
import requests
from typing import List, Dict

OLLAMA_BASE_URL = "http://127.0.0.1:11434"
DEFAULT_MODEL = "mistral:instruct"

def ask_ollama(
    prompt: str,
    model_name: str = DEFAULT_MODEL,
    system_prompt: str = None,
    temperature: float = 0.7,
    num_predict: int = 2048
) -> str:
    target_model = model_name if model_name and model_name.strip() else DEFAULT_MODEL
    payload = {
        "model": target_model,
        "prompt": prompt,
        "stream": False,
        "options": {
            "num_predict": num_predict,
            "temperature": temperature
        }
    }
    if system_prompt:
        payload["system"] = system_prompt

    try:
        # 120s timeout for CPU/GPU offload headroom
        response = requests.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload, timeout=120)
        response.raise_for_status()
        return response.json().get("response", "").strip()
    except requests.exceptions.Timeout:
        print("Ollama API request timed out (120s limit reached).")
        return f"⚠️ Response generation timed out for model '{target_model}'. Try asking a shorter question or check hardware acceleration."
    except Exception as e:
        print(f"Error calling Ollama API: {e}")
        return f"LLM error ({target_model}): {str(e)}"

def list_local_models() -> List[Dict[str, str]]:
    """Fetch installed local models from Ollama /api/tags"""
    try:
        res = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if res.status_code == 200:
            models_data = res.json().get("models", [])
            return [
                {
                    "name": m.get("name"),
                    "size_gb": round(m.get("size", 0) / (1024 ** 3), 2),
                    "modified": m.get("modified_at", "")[:10]
                }
                for m in models_data
            ]
        return []
    except Exception as e:
        print(f"Error listing local models: {e}")
        return []

def activate_model(model_name: str) -> Dict[str, str]:
    """Trigger Ollama model preloading into memory"""
    target_model = model_name if model_name and model_name.strip() else DEFAULT_MODEL
    try:
        # Sending empty generate request triggers Ollama to load model into VRAM/RAM
        payload = {"model": target_model}
        res = requests.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload, timeout=60)
        if res.status_code == 200:
            return {"status": "active", "message": f"Model '{target_model}' activated successfully."}
        return {"status": "error", "message": f"Failed to activate model '{target_model}' (HTTP {res.status_code})."}
    except Exception as e:
        return {"status": "error", "message": f"Error activating model '{target_model}': {str(e)}"}



