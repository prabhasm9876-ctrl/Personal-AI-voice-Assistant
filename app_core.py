from llm.ollama_llm import ask_ollama

SYSTEM_PROMPT = """You are a fast offline AI assistant.

Answer style rules:
- Be concise but complete
- Prefer step-by-step explanations or bullet points
- Provide full, working code snippets when asked for code
- Avoid unnecessary theory"""


def handle_user_input(
    text: str,
    custom_system_prompt: str = None,
    temperature: float = 0.7,
    model_name: str = "mistral:instruct",
    num_predict: int = 2048
) -> str:
    text = text.strip()
    if not text:
        return "Say something useful."

    sys_p = custom_system_prompt if custom_system_prompt else SYSTEM_PROMPT
    prompt = f"User: {text}\nAssistant:"

    return ask_ollama(
        prompt,
        model_name=model_name,
        system_prompt=sys_p,
        temperature=temperature,
        num_predict=num_predict
    )




