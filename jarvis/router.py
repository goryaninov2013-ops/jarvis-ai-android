CODE_KEYWORDS = [
    "код", "function", "def ", "class ", "import ", "print(",
    "ошибка", "exception", "traceback", "stack trace", "```",
]


def classify_task(prompt: str) -> str:
    text = (prompt or "").lower()
    if any(keyword in text for keyword in CODE_KEYWORDS):
        return "code"
    return "chat"
