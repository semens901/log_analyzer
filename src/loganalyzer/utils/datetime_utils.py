"""Date/time helpers."""
import datetime
from typing import Any, Optional, Tuple

_UTC = datetime.timezone.utc
_INVALID = (1, None)


def timestamp_sort_key(value: Any) -> Tuple[int, Optional[datetime.datetime]]:
    """Build a sortable key for a log timestamp.

    Returns ``(0, datetime)`` for valid values and ``(1, None)`` for missing or
    malformed ones, so the latter always sort after valid entries.
    """
    if isinstance(value, bool):
        return _INVALID
    if isinstance(value, (int, float)):          # epoch seconds
        try:
            return (0, datetime.datetime.fromtimestamp(float(value), tz=_UTC))
        except (OverflowError, OSError, ValueError):
            return _INVALID
    if not isinstance(value, str):
        return _INVALID
    text = value.strip()
    if not text:
        return _INVALID
    if text.endswith("Z"):                       # 3.8 fromisoformat does not accept 'Z'
        text = text[:-1] + "+00:00"
    try:
        parsed = datetime.datetime.fromisoformat(text)
    except ValueError:
        return _INVALID
    if parsed.tzinfo is None:                    # assume UTC for naive values
        parsed = parsed.replace(tzinfo=_UTC)
    else:
        parsed = parsed.astimezone(_UTC)         # normalise offsets to UTC
    return (0, parsed)
