"""Provider-neutral interface used by the Jarvis application."""
from __future__ import annotations

from jarvis.deepseek_api import ask_deepseek
from jarvis.gigachat_api import ask_gigachat
from jarvis.openai_api import ask_openai

PROVIDERS = ("deepseek", "gigachat", "openai")
DEFAULT_PROVIDER = "deepseek"


def ask_model(prompt: str, task_type: str = "chat", provider: str = DEFAULT_PROVIDER,
              api_keys: dict | None = None, conversation=None) -> dict:
    """Dispatch a chat request without persisting or logging provider credentials."""
    selected = (provider or DEFAULT_PROVIDER).strip().lower()
    keys = api_keys if isinstance(api_keys, dict) else {}
    if selected == "deepseek":
        return ask_deepseek(prompt, task_type, keys.get("deepseek", ""), conversation)
    if selected == "gigachat":
        return ask_gigachat(prompt, task_type, keys.get("gigachat", ""), conversation)
    if selected == "openai":
        return ask_openai(prompt, task_type, keys.get("openai", ""), conversation)
    return {"content": "", "error": f"Неизвестный ИИ-провайдер: {selected}."}
