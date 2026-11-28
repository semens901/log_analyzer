"""Convert record values into compact single-line table cells."""
import json
from typing import Any, Mapping

PLACEHOLDER = "None"
DEFAULT_MAX_LENGTH = 300


def format_cell_value(record: Mapping[str, Any], key: str,
                      max_length: int = DEFAULT_MAX_LENGTH) -> str:
    """Return a short display string for ``record[key]``.

    Missing keys and explicit ``None`` both render as ``None``. Nested objects
    and arrays are rendered as compact JSON in a single cell; long values are
    truncated (the full record is always available in the details panel).
    """
    if key not in record:
        return PLACEHOLDER
    value = record.get(key)
    if value is None:
        return PLACEHOLDER
    if isinstance(value, (dict, list)):
        try:
            text = json.dumps(value, ensure_ascii=False, separators=(", ", ": "))
        except (TypeError, ValueError):
            text = str(value)
    elif isinstance(value, bool):
        text = "True" if value else "False"
    else:
        text = str(value)
    text = " ".join(text.split())            # collapse newlines/tabs
    if len(text) > max_length:
        text = text[:max_length - 1] + "\u2026"
    return text