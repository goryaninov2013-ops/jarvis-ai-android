import requests

BASE_URL = "https://api.deepseek.com/v1"
CHAT_MODEL = "deepseek-chat"
CODE_MODEL = "deepseek-coder"


def ask_deepseek(prompt: str, task_type: str = "chat", api_key: str = "", conversation=None) -> dict:
    """Send one request to DeepSeek. The key is supplied at runtime, never bundled."""
    if not api_key or not api_key.strip():
        return {"content": "", "error": "Не задан API-ключ. Нажмите «Ключ API» и введите ключ DeepSeek."}

    model = CODE_MODEL if task_type == "code" else CHAT_MODEL
    headers = {"Authorization": f"Bearer {api_key.strip()}", "Content-Type": "application/json"}
    payload = {
        "model": model,
        "messages": (list(conversation or []) + [{"role": "user", "content": prompt}])[-13:],
        "max_tokens": 2048,
        "temperature": 0.2 if task_type == "code" else 0.7,
    }
    try:
        response = requests.post(f"{BASE_URL}/chat/completions", headers=headers, json=payload, timeout=60)
        response.raise_for_status()
        data = response.json()
        answer = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return {"content": (answer or "").strip(), "error": None}
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        if status == 401:
            message = "DeepSeek отклонил API-ключ. Проверьте ключ и его доступ."
        elif status == 429:
            message = "Превышен лимит запросов DeepSeek. Попробуйте позже."
        else:
            message = f"Ошибка API DeepSeek (HTTP {status})."
        return {"content": "", "error": message}
    except requests.exceptions.Timeout:
        return {"content": "", "error": "Истекло время ожидания ответа DeepSeek."}
    except requests.exceptions.RequestException as exc:
        return {"content": "", "error": f"Сетевая ошибка: {exc}"}
    except (ValueError, KeyError, TypeError):
        return {"content": "", "error": "DeepSeek вернул ответ в неожиданном формате."}
