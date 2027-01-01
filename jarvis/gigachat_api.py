"""GigaChat REST adapter. Credentials are supplied at runtime and never bundled."""
from __future__ import annotations

import uuid

import requests

TOKEN_URL = "https://ngw.devices.sberbank.ru:9443/api/v2/oauth"
CHAT_URL = "https://api.giga.chat/v1/chat/completions"
DEFAULT_SCOPE = "GIGACHAT_API_PERS"
DEFAULT_MODEL = "GigaChat"


def ask_gigachat(prompt: str, task_type: str = "chat", auth_key: str = "",
                 conversation=None, scope: str = DEFAULT_SCOPE) -> dict:
    """Exchange the supplied authorization key for a short-lived token and ask GigaChat.

    TLS certificate verification remains enabled (requests' default). The Sber
    trusted root CA must be available to the device's certificate store.
    """
    if not auth_key or not auth_key.strip():
        return {"content": "", "error": "Не задан ключ авторизации GigaChat. Откройте «Ключ API» и укажите ключ."}

    try:
        token_response = requests.post(
            TOKEN_URL,
            headers={
                "Authorization": f"Basic {auth_key.strip()}",
                "RqUID": str(uuid.uuid4()),
                "Content-Type": "application/x-www-form-urlencoded",
                "Accept": "application/json",
            },
            data={"scope": scope},
            timeout=30,
        )
        token_response.raise_for_status()
        access_token = token_response.json().get("access_token", "")
        if not access_token:
            return {"content": "", "error": "GigaChat не вернул OAuth-токен. Проверьте ключ и scope."}

        messages = (list(conversation or []) + [{"role": "user", "content": prompt}])[-13:]
        response = requests.post(
            CHAT_URL,
            headers={
                "Authorization": f"Bearer {access_token}",
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            json={
                "model": DEFAULT_MODEL,
                "messages": messages,
                "max_tokens": 2048,
                "temperature": 0.2 if task_type == "code" else 0.7,
            },
            timeout=60,
        )
        response.raise_for_status()
        data = response.json()
        answer = data.get("choices", [{}])[0].get("message", {}).get("content", "")
        return {"content": (answer or "").strip(), "error": None}
    except requests.exceptions.HTTPError as exc:
        status = exc.response.status_code if exc.response is not None else "unknown"
        if status == 401:
            message = "GigaChat отклонил ключ или OAuth-токен. Проверьте ключ авторизации."
        elif status == 403:
            message = "GigaChat запретил доступ. Проверьте scope и права ключа."
        elif status == 429:
            message = "Превышен лимит запросов GigaChat. Попробуйте позже."
        else:
            message = f"Ошибка API GigaChat (HTTP {status})."
        return {"content": "", "error": message}
    except requests.exceptions.Timeout:
        return {"content": "", "error": "Истекло время ожидания ответа GigaChat."}
    except requests.exceptions.RequestException:
        return {"content": "", "error": "Сетевая ошибка при обращении к GigaChat. Проверьте подключение и доверенный TLS-сертификат Сбера."}
    except (ValueError, KeyError, TypeError, IndexError):
        return {"content": "", "error": "GigaChat вернул ответ в неожиданном формате."}
