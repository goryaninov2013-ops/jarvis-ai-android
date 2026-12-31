import json
import os
from pathlib import Path
from datetime import datetime


def _ensure_dir(path):
    Path(path).mkdir(parents=True, exist_ok=True)


def save_history(entry: dict, data_dir: str, obsidian_inbox: str = "") -> dict:
    """Save app history privately; optionally mirror a note to an Obsidian Inbox."""
    result = {"history_saved": False, "obsidian_saved": False, "warnings": []}
    history_file = os.path.join(data_dir, "history.json")
    try:
        _ensure_dir(data_dir)
        history = []
        if os.path.exists(history_file):
            with open(history_file, "r", encoding="utf-8") as handle:
                loaded = json.load(handle)
                if isinstance(loaded, list):
                    history = loaded
        history.append(entry)
        temp_file = history_file + ".tmp"
        with open(temp_file, "w", encoding="utf-8") as handle:
            json.dump(history[-500:], handle, ensure_ascii=False, indent=2)
        os.replace(temp_file, history_file)
        result["history_saved"] = True
    except (OSError, ValueError, TypeError) as exc:
        result["warnings"].append(f"Не удалось сохранить историю приложения: {exc}")

    if obsidian_inbox:
        try:
            _ensure_dir(obsidian_inbox)
            stamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S_%f")
            note = (f"---\ndate: {entry.get('time', '')}\ntags: [jarvis_history]\n---\n\n"
                    f"## Запрос\n{str(entry.get('prompt', ''))[:500]}\n\n"
                    f"## Ответ\n{str(entry.get('response', ''))[:2000]}\n")
            with open(os.path.join(obsidian_inbox, f"{stamp}_note.md"), "w", encoding="utf-8") as handle:
                handle.write(note)
            result["obsidian_saved"] = True
        except OSError as exc:
            result["warnings"].append(f"Не удалось записать заметку Obsidian: {exc}")
    return result


def load_history(data_dir: str, limit: int = 10) -> list:
    history_file = os.path.join(data_dir, "history.json")
    try:
        with open(history_file, "r", encoding="utf-8") as handle:
            history = json.load(handle)
        return history[-limit:] if isinstance(history, list) else []
    except (OSError, ValueError, TypeError):
        return []


def load_conversation(data_dir: str) -> list:
    path = os.path.join(data_dir, "conversation.json")
    try:
        with open(path, "r", encoding="utf-8") as handle:
            value = json.load(handle)
        return value[-12:] if isinstance(value, list) else []
    except (OSError, ValueError, TypeError):
        return []


def save_conversation(data_dir: str, messages: list) -> bool:
    path = os.path.join(data_dir, "conversation.json")
    try:
        _ensure_dir(data_dir)
        temp_path = path + ".tmp"
        with open(temp_path, "w", encoding="utf-8") as handle:
            json.dump(messages[-12:], handle, ensure_ascii=False, indent=2)
        os.replace(temp_path, path)
        return True
    except (OSError, ValueError, TypeError):
        return False


def clear_conversation(data_dir: str) -> bool:
    path = os.path.join(data_dir, "conversation.json")
    try:
        if os.path.exists(path):
            os.remove(path)
        return True
    except OSError:
        return False
