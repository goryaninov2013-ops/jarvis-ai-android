"""OpenAI Chat Completions adapter. API keys are supplied at runtime only."""
from __future__ import annotations

import requests

BASE_URL = "https://api.openai.com/v1"
CHAT_MODEL = "gpt-4.1-mini"


def ask_openai(prompt: str, task_type: str = "chat", api_key: str = "", conversation=None,
               model: str = CHAT_MODEL) -> dict:
    if not (api_key or "").strip():
        return {"content": "", "error": "Не задан API-ключ OpenAI. Добавьте его в настройках Jarvis."}
    headers = {"Authorization": f"Bearer {api_key.strip()}",
               "Content-Type": "application/json"}
    messages = list(conversation or []) + [{"role": "user", "content": prompt}]
    payload = {"model": model, "messages": messages[-13:],
               "max_completion_tokens": 2048, "temperature": 0.2 if task_type == "code" else 0.7}
    try:
        response = requests.post(f"{BASE_URL}/chat/completions", headers=headers,
                                 json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        answer = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        if isinstance(answer, list):
            answer = "".join(part.get("text", "") for part in answer if isinstance(part, dict))
        return {"content": (answer or "").strip(), "error": None}
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        if status == 401:
            message = "OpenAI отклонил API-ключ. Проверьте ключ и доступ к API."
        elif status == 429:
            message = "Превышен лимит или баланс API OpenAI. Проверьте usage и billing."
        else:
            message = f"Ошибка API OpenAI (HTTP {status})."
        return {"content": "", "error": message}
    except requests.exceptions.Timeout:
        return {"content": "", "error": "Истекло время ожидания ответа OpenAI."}
    except requests.exceptions.RequestException as exc:
        return {"content": "", "error": f"Сетевая ошибка OpenAI: {type(exc).__name__}."}
    except (ValueError, KeyError, TypeError):
        return {"content": "", "error": "OpenAI вернул ответ в неожиданном формате."}
