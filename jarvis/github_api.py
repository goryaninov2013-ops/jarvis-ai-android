"""GitHub API client for Jarvis AI.

Tokens are supplied by the app at runtime and are never stored in this module.
Write operations must be called only after an explicit user confirmation in the UI.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional
from urllib.parse import quote

import requests

API_ROOT = "https://api.github.com"
API_VERSION = "2022-11-28"
TIMEOUT = 25


class GitHubError(RuntimeError):
    """A safe, user-displayable GitHub API error."""


def _headers(token: str) -> Dict[str, str]:
    token = (token or "").strip()
    if not token:
        raise GitHubError("Сначала подключите GitHub: не указан токен.")
    return {
        "Accept": "application/vnd.github+json",
        "Authorization": f"Bearer {token}",
        "X-GitHub-Api-Version": API_VERSION,
        "User-Agent": "Jarvis-AI-Android",
    }


def _request(method: str, endpoint: str, token: str,
             payload: Optional[dict] = None) -> Any:
    url = API_ROOT + endpoint
    try:
        response = requests.request(
            method, url, headers=_headers(token), json=payload, timeout=TIMEOUT
        )
    except requests.Timeout as exc:
        raise GitHubError("GitHub не ответил вовремя. Попробуйте позже.") from exc
    except requests.RequestException as exc:
        raise GitHubError(f"Не удалось связаться с GitHub: {type(exc).__name__}.") from exc

    if response.status_code == 401:
        raise GitHubError("GitHub отклонил токен. Проверьте его или подключите новый.")
    if response.status_code == 403:
        raise GitHubError("GitHub запретил операцию. Проверьте права токена и лимиты API.")
    if response.status_code == 404:
        raise GitHubError("Репозиторий или объект не найден либо у токена нет доступа.")
    if response.status_code == 422:
        try:
            detail = response.json().get("message", "Некорректные данные")
        except ValueError:
            detail = "Некорректные данные"
        raise GitHubError(f"GitHub не принял запрос: {detail}")
    if not response.ok:
        raise GitHubError(f"Ошибка GitHub API: HTTP {response.status_code}.")
    if response.status_code == 204 or not response.content:
        return {}
    try:
        return response.json()
    except ValueError as exc:
        raise GitHubError("GitHub вернул ответ в неизвестном формате.") from exc


def _repo_path(repository: str) -> str:
    parts = (repository or "").strip().split("/", 1)
    if len(parts) != 2 or not all(parts):
        raise GitHubError("Укажите репозиторий в формате owner/name.")
    return f"/repos/{quote(parts[0], safe='')}/{quote(parts[1], safe='')}"


def get_authenticated_user(token: str) -> dict:
    data = _request("GET", "/user", token)
    return {"login": data.get("login", ""), "name": data.get("name", "")}


def list_repositories(token: str, limit: int = 30) -> List[dict]:
    limit = max(1, min(int(limit), 100))
    data = _request("GET", f"/user/repos?per_page={limit}&sort=updated", token)
    return [
        {"full_name": item.get("full_name", ""),
         "private": bool(item.get("private")),
         "default_branch": item.get("default_branch", "")}
        for item in data
    ]


def get_repository(token: str, repository: str) -> dict:
    data = _request("GET", _repo_path(repository), token)
    return {
        "full_name": data.get("full_name", ""),
        "description": data.get("description") or "",
        "default_branch": data.get("default_branch", ""),
        "private": bool(data.get("private")),
        "html_url": data.get("html_url", ""),
    }


def list_workflows(token: str, repository: str) -> List[dict]:
    data = _request("GET", _repo_path(repository) + "/actions/workflows?per_page=100", token)
    return [
        {"id": item.get("id"), "name": item.get("name", ""),
         "state": item.get("state", ""), "path": item.get("path", "")}
        for item in data.get("workflows", [])
    ]


def latest_workflow_runs(token: str, repository: str, limit: int = 10) -> List[dict]:
    limit = max(1, min(int(limit), 100))
    data = _request("GET", _repo_path(repository) +
                    f"/actions/runs?per_page={limit}", token)
    return [
        {"id": item.get("id"), "name": item.get("name", ""),
         "status": item.get("status", ""), "conclusion": item.get("conclusion"),
         "branch": item.get("head_branch", ""),
         "created_at": item.get("created_at", ""),
         "html_url": item.get("html_url", "")}
        for item in data.get("workflow_runs", [])
    ]


def get_file(token: str, repository: str, path: str,
             ref: Optional[str] = None) -> dict:
    endpoint = _repo_path(repository) + "/contents/" + quote(path.strip("/"), safe="/")
    if ref:
        endpoint += "?ref=" + quote(ref, safe="")
    data = _request("GET", endpoint, token)
    if data.get("type") != "file":
        raise GitHubError("Указанный путь не является отдельным файлом.")
    import base64
    encoded = (data.get("content") or "").replace("\n", "")
    try:
        content = base64.b64decode(encoded).decode("utf-8")
    except (ValueError, UnicodeDecodeError) as exc:
        raise GitHubError("Не удалось прочитать файл как UTF-8.") from exc
    return {"path": data.get("path", path), "sha": data.get("sha", ""),
            "content": content, "html_url": data.get("html_url", "")}


def update_file(token: str, repository: str, path: str, content: str,
                message: str, sha: str, branch: Optional[str] = None) -> dict:
    if not sha:
        raise GitHubError("Для изменения файла требуется его актуальный SHA.")
    payload = {"message": message, "content": __import__("base64").b64encode(
        content.encode("utf-8")).decode("ascii"), "sha": sha}
    if branch:
        payload["branch"] = branch
    data = _request("PUT", _repo_path(repository) + "/contents/" +
                    quote(path.strip("/"), safe="/"), token, payload)
    return {"commit_sha": data.get("commit", {}).get("sha", ""),
            "html_url": data.get("commit", {}).get("html_url", "")}


def create_issue(token: str, repository: str, title: str, body: str = "") -> dict:
    if not title.strip():
        raise GitHubError("Укажите заголовок Issue.")
    data = _request("POST", _repo_path(repository) + "/issues", token,
                    {"title": title.strip(), "body": body})
    return {"number": data.get("number"), "html_url": data.get("html_url", "")}


def create_pull_request(token: str, repository: str, title: str, head: str,
                        base: str, body: str = "") -> dict:
    if not all(value.strip() for value in (title, head, base)):
        raise GitHubError("Для Pull Request нужны заголовок, ветки head и base.")
    data = _request("POST", _repo_path(repository) + "/pulls", token,
                    {"title": title.strip(), "head": head.strip(),
                     "base": base.strip(), "body": body})
    return {"number": data.get("number"), "html_url": data.get("html_url", "")}
