from typing import Dict, Iterator, Optional

from llm.ollama_llm import DEFAULT_MODEL, ask_ollama, stream_ollama

SYSTEM_PROMPT = """You are a fast offline AI assistant.

Answer style rules:
- Be concise but complete
- Prefer step-by-step explanations or bullet points
- Provide full, working code snippets when asked for code
- Avoid unnecessary theory"""


def _prepare_prompt(text: str, custom_system_prompt: Optional[str], raise_on_error: bool) -> tuple[str, str]:
    cleaned = text.strip()
    if not cleaned:
        if raise_on_error:
            raise ValueError("Prompt text cannot be empty.")
        return "", ""
    sys_p = custom_system_prompt if custom_system_prompt else SYSTEM_PROMPT
    return f"User: {cleaned}\nAssistant:", sys_p


def handle_user_input(
    text: str,
    custom_system_prompt: Optional[str] = None,
    temperature: float = 0.7,
    model_name: str = DEFAULT_MODEL,
    num_predict: int = 2048,
    raise_on_error: bool = False,
) -> str:
    prompt, sys_p = _prepare_prompt(text, custom_system_prompt, raise_on_error)
    if not prompt:
        return "Please enter a non-empty prompt."

    return ask_ollama(
        prompt,
        model_name=model_name,
        system_prompt=sys_p,
        temperature=temperature,
        num_predict=num_predict,
        raise_on_error=raise_on_error,
    )


def stream_user_input(
    text: str,
    custom_system_prompt: Optional[str] = None,
    temperature: float = 0.7,
    model_name: str = DEFAULT_MODEL,
    num_predict: int = 2048,
) -> Iterator[Dict[str, object]]:
    prompt, sys_p = _prepare_prompt(text, custom_system_prompt, raise_on_error=True)
    return stream_ollama(
        prompt,
        model_name=model_name,
        system_prompt=sys_p,
        temperature=temperature,
        num_predict=num_predict,
    )
