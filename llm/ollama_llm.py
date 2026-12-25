import json
import os
from typing import Dict, Iterator, List, Optional

import requests

OLLAMA_BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://127.0.0.1:11434").rstrip("/")
DEFAULT_MODEL = os.getenv("DEFAULT_MODEL", "mistral:instruct")


class OllamaServiceError(Exception):
    """Raised when Ollama returns an error or cannot be reached."""

    def __init__(self, message: str, status_code: int = 502):
        super().__init__(message)
        self.message = message
        self.status_code = status_code


def _extract_error_message(res: requests.Response, fallback: str) -> str:
    try:
        detail = res.json().get("error", "")
    except ValueError:
        detail = res.text.strip()
    return detail or fallback


def _build_generate_payload(
    prompt: str,
    model_name: Optional[str],
    system_prompt: Optional[str],
    temperature: float,
    num_predict: int,
    stream: bool,
) -> tuple[str, Dict[str, object]]:
    target_model = model_name.strip() if model_name and model_name.strip() else DEFAULT_MODEL
    payload: Dict[str, object] = {
        "model": target_model,
        "prompt": prompt,
        "stream": stream,
        "options": {
            "num_predict": num_predict,
            "temperature": temperature,
        },
    }
    if system_prompt:
        payload["system"] = system_prompt
    return target_model, payload


def _open_generate_response(
    target_model: str,
    payload: Dict[str, object],
    stream: bool,
) -> requests.Response:
    try:
        response = requests.post(
            f"{OLLAMA_BASE_URL}/api/generate",
            json=payload,
            stream=stream,
            timeout=120,
        )
    except requests.exceptions.ConnectionError:
        raise OllamaServiceError(
            f"Cannot reach Ollama at {OLLAMA_BASE_URL}. Ensure 'ollama serve' is running.",
            status_code=503,
        )
    except requests.exceptions.Timeout:
        raise OllamaServiceError(
            f"Response generation timed out for model '{target_model}' (120s limit reached). "
            "Try asking a shorter question or check hardware acceleration.",
            status_code=504,
        )
    except Exception as e:
        raise OllamaServiceError(f"LLM error ({target_model}): {str(e)}", status_code=500)

    if response.status_code != 200:
        err_msg = _extract_error_message(
            response,
            f"Ollama returned HTTP {response.status_code} for model '{target_model}'.",
        )
        if response.status_code == 404:
            err_msg = f"{err_msg}. Run 'ollama pull {target_model}' first."
        response.close()
        raise OllamaServiceError(err_msg, status_code=response.status_code)

    return response


def ask_ollama(
    prompt: str,
    model_name: Optional[str] = DEFAULT_MODEL,
    system_prompt: Optional[str] = None,
    temperature: float = 0.7,
    num_predict: int = 2048,
    raise_on_error: bool = False,
) -> str:
    target_model, payload = _build_generate_payload(
        prompt, model_name, system_prompt, temperature, num_predict, stream=False
    )
    try:
        response = _open_generate_response(target_model, payload, stream=False)
        try:
            return response.json().get("response", "").strip()
        finally:
            response.close()
    except OllamaServiceError as e:
        if raise_on_error:
            raise
        return e.message if e.status_code in {503, 504} else f"LLM error ({target_model}): {e.message}"


def stream_ollama(
    prompt: str,
    model_name: Optional[str] = DEFAULT_MODEL,
    system_prompt: Optional[str] = None,
    temperature: float = 0.7,
    num_predict: int = 2048,
) -> Iterator[Dict[str, object]]:
    """Open a streaming request to Ollama and return a token chunk iterator."""
    target_model, payload = _build_generate_payload(
        prompt, model_name, system_prompt, temperature, num_predict, stream=True
    )
    response = _open_generate_response(target_model, payload, stream=True)

    def _iter_chunks() -> Iterator[Dict[str, object]]:
        try:
            for line in response.iter_lines(decode_unicode=True):
                if not line:
                    continue
                data = json.loads(line)
                if data.get("error"):
                    raise OllamaServiceError(str(data["error"]), status_code=502)
                yield {
                    "token": data.get("response", ""),
                    "done": bool(data.get("done", False)),
                    "eval_count": data.get("eval_count"),
                    "eval_duration": data.get("eval_duration"),
                }
        finally:
            response.close()

    return _iter_chunks()


def list_local_models() -> List[Dict[str, object]]:
    """Fetch installed local models from Ollama /api/tags."""
    try:
        res = requests.get(f"{OLLAMA_BASE_URL}/api/tags", timeout=5)
        if res.status_code == 200:
            models_data = res.json().get("models", [])
            return [
                {
                    "name": m.get("name"),
                    "size_gb": round(m.get("size", 0) / (1024 ** 3), 2),
                    "modified": m.get("modified_at", "")[:10],
                }
                for m in models_data
            ]
        return []
    except Exception:
        return []


def activate_model(model_name: str) -> Dict[str, object]:
    """Trigger Ollama model preloading into memory."""
    target_model = model_name.strip() if model_name and model_name.strip() else DEFAULT_MODEL
    try:
        # Empty prompt with stream=False and keep_alive instructs Ollama to load the model into memory
        payload = {
            "model": target_model,
            "prompt": "",
            "stream": False,
            "keep_alive": "5m",
        }
        res = requests.post(f"{OLLAMA_BASE_URL}/api/generate", json=payload, timeout=120)
        if res.status_code == 200:
            return {
                "status": "active",
                "message": f"Model '{target_model}' activated successfully.",
                "http_status": 200,
            }

        msg = _extract_error_message(
            res,
            f"Failed to activate model '{target_model}' (HTTP {res.status_code}).",
        )
        if res.status_code == 404:
            msg = f"{msg}. Run 'ollama pull {target_model}' first."

        return {
            "status": "error",
            "message": msg,
            "http_status": res.status_code,
        }
    except requests.exceptions.ConnectionError:
        return {
            "status": "error",
            "message": f"Cannot reach Ollama at {OLLAMA_BASE_URL}. Ensure 'ollama serve' is running.",
            "http_status": 503,
        }
    except requests.exceptions.Timeout:
        return {
            "status": "error",
            "message": f"Timed out loading model '{target_model}' (120s limit reached).",
            "http_status": 504,
        }
    except Exception as e:
        return {
            "status": "error",
            "message": f"Error activating model '{target_model}': {str(e)}",
            "http_status": 500,
        }
