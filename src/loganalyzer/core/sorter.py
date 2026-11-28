"""Record sorting (Core layer)."""
from typing import Any, Callable, Dict, List, Tuple

from loganalyzer.core.statistics import LEVELS
from loganalyzer.utils.datetime_utils import timestamp_sort_key

Record = Dict[str, Any]
SortKey = Callable[[Any], Tuple[int, Any]]

_LEVEL_RANK = {name: index for index, name in enumerate(LEVELS)}

def sort_records(records, field="time", descending=False):
    """Универсальная точка входа сортировки по имени поля."""
    if field == "time":
        return sort_by_time(records, descending)
    if field == "level":
        return sort_by_level(records, descending)
    raise ValueError("Unsupported sort field: %r" % (field,))


def sort_by_time(
    records: List[Record],
    descending: bool = False,
    key: SortKey = timestamp_sort_key,
) -> List[Record]:
    """Return a new list ordered by timestamp; the input list is not modified.

    Valid timestamps are sorted chronologically; records with missing/invalid
    timestamps are always placed at the end (for both directions). Sorting is
    stable, so equal timestamps keep their original order.
    """
    valid = []    # (datetime, record)
    invalid = []  # record, in original order
    for record in records:
        sort_key = key(record.get("timestamp"))
        if sort_key[0] == 0:
            valid.append((sort_key[1], record))
        else:
            invalid.append(record)

    valid.sort(key=lambda item: item[0], reverse=descending)
    ordered = [record for _dt, record in valid]
    ordered.extend(invalid)                      # invalid always last
    return ordered


def level_sort_key(value: Any) -> Tuple[int, int, str]:
    """Sort key: known levels by severity, unknown/missing entries after them."""
    text = "" if value is None else str(value).strip().upper()
    if text in _LEVEL_RANK:
        return (0, _LEVEL_RANK[text], "")
    return (1, 0, text)


def sort_by_level(
    records: List[Record],
    descending: bool = False,
    key: Callable[[Any], Tuple[int, int, str]] = level_sort_key,
) -> List[Record]:
    """Return a new list ordered by level; the input list is not modified.

    Known levels follow the canonical severity order; unknown or missing levels
    are always placed at the end (for both directions). Sorting is stable.
    """
    known = []    # (rank, record)
    unknown = []  # (name, record)
    for record in records:
        sort_key = key(record.get("level"))
        if sort_key[0] == 0:
            known.append((sort_key[1], record))
        else:
            unknown.append((sort_key[2], record))

    known.sort(key=lambda item: item[0], reverse=descending)
    unknown.sort(key=lambda item: item[0])
    ordered = [record for _rank, record in known]
    ordered.extend(record for _name, record in unknown)
    return ordered
