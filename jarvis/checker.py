import requests


def check_code(code: str, sandbox_url: str, language: str = "python") -> dict:
    if not sandbox_url or not sandbox_url.strip():
        return {"output": "", "error": "Адрес песочницы не настроен."}
    try:
        response = requests.post(sandbox_url.strip(), json={"code": code, "language": language}, timeout=30)
        response.raise_for_status()
        data = response.json()
        if not isinstance(data, dict):
            return {"output": "", "error": "Песочница вернула неожиданный формат ответа."}
        return data
    except requests.exceptions.Timeout:
        return {"output": "", "error": "Истекло время ожидания песочницы."}
    except requests.exceptions.RequestException as exc:
        return {"output": "", "error": f"Песочница недоступна: {exc}"}
    except ValueError:
        return {"output": "", "error": "Песочница вернула невалидный JSON."}
