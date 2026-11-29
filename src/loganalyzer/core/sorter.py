"""Record sorting (Core layer)."""
import json
from typing import Any, Callable, Dict, List, Optional, Tuple

from loganalyzer.core.statistics import LEVELS
from loganalyzer.models.column_spec import ColumnSpec, ROLE_LEVEL, ROLE_TIME
from loganalyzer.utils.datetime_utils import timestamp_sort_key
from loganalyzer.utils.level_utils import normalize_level

Record = Dict[str, Any]
SortKey = Callable[[Any], Tuple[int, Any]]

_LEVEL_RANK = {name: index for index, name in enumerate(LEVELS)}


def sort_by_column(
    records: List[Record],
    spec: ColumnSpec,
    descending: bool = False,
) -> List[Record]:
    """Return a new list sorted by the given column.

    The source list is never modified. Values that are missing, ``None`` or
    cannot be interpreted for the column type always go last, regardless of
    ``descending``.
    """
    if spec.role == ROLE_TIME:
        return sort_by_time(records, descending, field=spec.key)
    if spec.role == ROLE_LEVEL:
        return sort_by_level(records, descending, field=spec.key)

    valid = []    # (sort_key, record)
    missing = []  # records without a usable value, in original order

    for record in records:
        value = record.get(spec.key)
        sort_key = _value_sort_key(value, spec.kind)
        if sort_key is None:
            missing.append(record)
        else:
            valid.append((sort_key, record))

    # Python's sort is stable, so equal values keep their original order.
    valid.sort(key=lambda item: item[0], reverse=descending)
    ordered = [record for _key, record in valid]
    ordered.extend(missing)
    return ordered


def sort_records(
    records: List[Record],
    field: str = "time",
    descending: bool = False,
) -> List[Record]:
    """Compatibility wrapper for the old ``time``/``level`` API."""
    if field in ("time", "timestamp"):
        return sort_by_time(records, descending,
                            field="timestamp" if field == "time" else field)
    if field == "level":
        return sort_by_level(records, descending)
    raise ValueError("Unsupported sort field: %r" % (field,))


def sort_by_time(
    records: List[Record],
    descending: bool = False,
    key: SortKey = timestamp_sort_key,
    field: str = "timestamp",
) -> List[Record]:
    """Sort by a timestamp stored under ``field``.

    Valid timestamps are sorted chronologically; invalid/missing values are
    always placed at the end. The input list is not modified.
    """
    valid = []    # (datetime, record)
    invalid = []  # record, in original order

    for record in records:
        sort_key = key(record.get(field))
        if sort_key[0] == 0:
            valid.append((sort_key[1], record))
        else:
            invalid.append(record)

    valid.sort(key=lambda item: item[0], reverse=descending)
    ordered = [record for _dt, record in valid]
    ordered.extend(invalid)
    return ordered


def level_sort_key(value: Any) -> Tuple[int, int, str]:
    """Sort key: known levels by severity, unknown levels, then missing."""
    if value is None:
        return (2, 0, "")

    text = normalize_level(value)
    if not text:
        return (2, 0, "")
    if text in _LEVEL_RANK:
        return (0, _LEVEL_RANK[text], "")
    return (1, 0, text)


def sort_by_level(
    records: List[Record],
    descending: bool = False,
    key: Callable[[Any], Tuple[int, int, str]] = level_sort_key,
    field: str = "level",
) -> List[Record]:
    """Sort by a log level stored under ``field``.

    Known levels follow DEBUG -> CRITICAL. Unknown levels are sorted by name
    after known ones; missing values always go last.
    """
    known = []    # (rank, record)
    unknown = []  # (name, record)
    missing = []  # records without a level

    for record in records:
        sort_key = key(record.get(field))
        if sort_key[0] == 0:
            known.append((sort_key[1], record))
        elif sort_key[0] == 1:
            unknown.append((sort_key[2], record))
        else:
            missing.append(record)

    known.sort(key=lambda item: item[0], reverse=descending)
    unknown.sort(key=lambda item: item[0])

    ordered = [record for _rank, record in known]
    ordered.extend(record for _name, record in unknown)
    ordered.extend(missing)
    return ordered


def _value_sort_key(value: Any, kind: str) -> Optional[Tuple[int, Any]]:
    """Build a type-aware key for a non-time, non-level column value."""
    if value is None:
        return None

    if kind == "number":
        if isinstance(value, bool):
            return (2, str(value).casefold())
        if isinstance(value, (int, float)):
            return (0, float(value))
        # Mixed data: keep the column sortable instead of raising TypeError.
        return (2, str(value).strip().casefold())

    if kind == "bool":
        if isinstance(value, bool):
            return (0, int(value))
        return (1, str(value).strip().casefold())

    if kind in ("object", "array"):
        try:
            text = json.dumps(value, ensure_ascii=False, sort_keys=True,
                              separators=(",", ":"))
        except (TypeError, ValueError):
            text = str(value)
        return (0, text)

    return (0, str(value).strip().casefold())
