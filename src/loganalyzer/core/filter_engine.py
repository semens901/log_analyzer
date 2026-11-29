"""Filtering and searching engine (Core layer).

The engine is deliberately pure: it receives already parsed records and column
specifications and returns a new list. It does not depend on Tkinter. The GUI
passes ``format_cell_value`` as ``text_of`` so search matches exactly what the
user sees in the table.
"""
import json
from typing import Any, Callable, Dict, List, Mapping, Optional

from loganalyzer.models.column_spec import ColumnSpec

Record = Dict[str, Any]
TextOf = Callable[[Mapping[str, Any], str], str]

PLACEHOLDER = "None"
DEFAULT_MAX_LENGTH = 300


def filter_records(
    records: List[Record],
    columns: List[ColumnSpec],
    queries: Mapping[str, str],
    text_of: Optional[TextOf] = None,
) -> List[Record]:
    """Return records matching every non-empty per-column query.

    ``queries`` is keyed by ``ColumnSpec.key``. Empty/whitespace-only queries
    are ignored. Matching is a case-insensitive substring search. All active
    columns must match (logical AND).
    """
    active = []
    for spec in columns:
        raw_query = queries.get(spec.key, "")
        if raw_query is None:
            continue
        query = str(raw_query).strip().casefold()
        if query:
            active.append((spec.key, query))

    if not active:
        return list(records)

    formatter = text_of or _record_text
    result = []
    for record in records:
        for key, query in active:
            text = str(formatter(record, key))
            if query not in text.casefold():
                break
        else:
            result.append(record)
    return result


def _record_text(record: Mapping[str, Any], key: str) -> str:
    """Return table-like display text for a record key."""
    if key not in record:
        return PLACEHOLDER
    return _value_text(record.get(key))


def _value_text(value: Any) -> str:
    """Convert a scalar or nested value to a compact single-line string."""
    if value is None:
        return PLACEHOLDER
    if isinstance(value, (dict, list)):
        try:
            text = json.dumps(value, ensure_ascii=False,
                              separators=(", ", ": "))
        except (TypeError, ValueError):
            text = str(value)
    elif isinstance(value, bool):
        text = "True" if value else "False"
    else:
        text = str(value)

    text = " ".join(text.split())
    if len(text) > DEFAULT_MAX_LENGTH:
        text = text[:DEFAULT_MAX_LENGTH - 1] + "\u2026"
    return text
