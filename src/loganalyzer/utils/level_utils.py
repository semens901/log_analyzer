"""Log-level normalisation shared by Core and Presentation."""
from typing import Any

LEVEL_ALIASES = {
    "WARN": "WARNING",
    "ERR": "ERROR",
    "FATAL": "CRITICAL",
    "TRACE": "DEBUG",
}


def normalize_level(value: Any) -> str:
    """Return an upper-case canonical level name (common aliases expanded)."""
    text = "" if value is None else str(value).strip().upper()
    return LEVEL_ALIASES.get(text, text)