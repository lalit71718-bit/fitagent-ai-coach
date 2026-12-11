"""Helpers for reading plain text out of agent input histories."""


def _text_of(item) -> str:
    """Plain text of a message-like input item (str / dict / object)."""
    if isinstance(item, str):
        return item
    content = item.get("content") if isinstance(item, dict) else getattr(item, "content", "")
    if isinstance(content, list):  # [{"type": "input_text", "text": ...}, ...]
        return " ".join(
            part.get("text", "") if isinstance(part, dict) else str(part) for part in content
        )
    return str(content or "")


def latest_user_message(history) -> str:
    """The most recent user message in an input history."""
    if isinstance(history, str):
        return history
    for item in reversed(list(history)):
        role = item.get("role") if isinstance(item, dict) else getattr(item, "role", None)
        if role == "user":
            return _text_of(item)
    return ""
