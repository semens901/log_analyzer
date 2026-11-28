"""Infer table columns from the structure of parsed log records (Core layer).

The detector is intentionally simple and local: it reads already parsed record
dictionaries, collects per-key statistics and selects a small, stable set of
columns. It does not modify records and does not depend on Tkinter.

Policy (agreed with the project owner):
* semantic roles (time/level/logger/message) are detected through aliases and
  always come first, in a fixed order;
* up to four extra columns are chosen by a usefulness score;
* when the schema is small enough, even rare keys become columns;
* sensitive-looking keys are NOT filtered out by request.
"""
import json
from dataclasses import dataclass, field
from typing import Any, Dict, List, Optional, Set

from loganalyzer.models.column_spec import (
    ColumnSpec,
    ROLE_LEVEL,
    ROLE_LOGGER,
    ROLE_MESSAGE,
    ROLE_ORDER,
    ROLE_TIME,
    ROLE_TITLES,
)

MAX_COLUMNS = 8
MAX_EXTRAS = 4

_DISTINCT_LIMIT = 256
_SAMPLE_LIMIT = 3
_WIDTH_LIMIT = 320

ROLE_ALIASES = {
    ROLE_TIME: ("timestamp", "time", "@timestamp", "ts", "datetime",
                "event_time", "eventtime", "log_time"),
    ROLE_LEVEL: ("level", "severity", "loglevel", "log_level", "lvl", "severity_text"),
    ROLE_LOGGER: ("logger", "name", "service", "component", "source", "module", "channel"),
    ROLE_MESSAGE: ("message", "msg", "text", "event", "description", "body"),
}

_NESTED_TYPES = ("dict", "list")


@dataclass
class _FieldStats:
    """Statistics collected for a single top-level record key."""

    key: str
    presence: int = 0
    types: Set[str] = field(default_factory=set)
    distinct: Set[str] = field(default_factory=set)
    distinct_overflow: bool = False
    samples: List[str] = field(default_factory=list)


def detect_columns(records: List[Dict[str, Any]],
                   max_columns: int = MAX_COLUMNS) -> List[ColumnSpec]:
    """Choose the table columns for the given parsed records."""
    if not records:
        return _default_columns()

    stats = _collect_stats(records)
    if not stats:
        return _default_columns()

    role_keys = _detect_roles(stats)
    columns: List[ColumnSpec] = []
    used: Set[str] = set()

    for role in ROLE_ORDER:
        key = role_keys.get(role)
        if key is None or key in used:
            continue
        used.add(key)
        columns.append(_build_spec(key, stats[key], role))

    extras = [key for key in stats if key not in used]
    capacity = min(MAX_EXTRAS, max(0, max_columns - len(columns)))
    ordered_extras = sorted(
        extras,
        key=lambda key: _extra_sort_key(key, stats[key], len(records)),
        reverse=True,
    )
    for key in ordered_extras[:capacity]:
        columns.append(_build_spec(key, stats[key], None))

    return columns[:max_columns]


def _collect_stats(records: List[Dict[str, Any]]) -> Dict[str, _FieldStats]:
    """Collect per-key statistics in one pass over the records."""
    stats: Dict[str, _FieldStats] = {}
    for record in records:
        for key, value in record.items():
            item = stats.get(key)
            if item is None:
                item = _FieldStats(key=key)
                stats[key] = item
            item.presence += 1
            if len(item.types) < 8:
                item.types.add(type(value).__name__)
            if not item.distinct_overflow:
                marker = _distinct_marker(value)
                if marker not in item.distinct:
                    if len(item.distinct) < _DISTINCT_LIMIT:
                        item.distinct.add(marker)
                    else:
                        item.distinct_overflow = True
            if len(item.samples) < _SAMPLE_LIMIT:
                item.samples.append(_sample_text(value))
    return stats


def _distinct_marker(value: Any) -> str:
    """Return a cheap marker used to estimate value cardinality."""
    if value is None:
        return "None"
    if isinstance(value, (dict, list)):
        return type(value).__name__       # nested values are not expanded
    return str(value)


def _sample_text(value: Any) -> str:
    """Return a short, whitespace-collapsed sample for width estimation."""
    if isinstance(value, (dict, list)):
        try:
            text = json.dumps(value, ensure_ascii=False, separators=(", ", ": "))
        except (TypeError, ValueError):
            text = str(value)
    else:
        text = str(value)
    text = " ".join(text.split())
    return text[:60]


def _detect_roles(stats: Dict[str, _FieldStats]) -> Dict[str, str]:
    """Map semantic roles to the best matching actual key."""
    mapping: Dict[str, str] = {}
    used: Set[str] = set()
    lowered = {key.lower(): key for key in stats}

    for role in ROLE_ORDER:
        best = None  # (presence, -alias_index, key)
        for index, alias in enumerate(ROLE_ALIASES[role]):
            key = lowered.get(alias)
            if key is None or key in used:
                continue
            candidate = (stats[key].presence, -index, key)
            if best is None or candidate > best:
                best = candidate
        if best is not None:
            mapping[role] = best[2]
            used.add(best[2])
    return mapping


def _build_spec(key: str, stat: _FieldStats, role: Optional[str]) -> ColumnSpec:
    """Create a ColumnSpec for a key (role columns get fixed widths)."""
    title = ROLE_TITLES.get(role, key)
    if role == ROLE_TIME:
        width = 240
    elif role == ROLE_LEVEL:
        width = 110
    elif role == ROLE_LOGGER:
        width = 210
    elif role == ROLE_MESSAGE:
        width = 560
    else:
        width = _width_for(stat)
    return ColumnSpec(
        key=key,
        title=title,
        role=role,
        kind=_kind(stat.types),
        width=width,
        stretch=(role == ROLE_MESSAGE),
    )


def _kind(types: Set[str]) -> str:
    """Classify a field's observed Python types into a display kind."""
    if not types:
        return "text"
    if types <= {"dict"}:
        return "object"
    if types <= {"list"}:
        return "array"
    if types <= {"int", "float"}:
        return "number"
    if types == {"bool"}:
        return "bool"
    if types <= {"NoneType"}:
        return "empty"
    return "text"


def _width_for(stat: _FieldStats) -> int:
    """Estimate a sensible pixel width from the key and sample lengths."""
    lengths = [len(stat.key)] + [len(sample) for sample in stat.samples]
    width = 8 * (max(lengths) + 2) + 24
    if _kind(stat.types) in ("object", "array"):
        width = max(width, 240)
    return max(90, min(_WIDTH_LIMIT, width))


def _score(stat: _FieldStats, total: int) -> float:
    """Score extra-column usefulness: presence, low cardinality, scalar bonus."""
    if total <= 0:
        return 0.0
    presence_ratio = stat.presence / float(total)
    if stat.presence <= 0:
        cardinality_ratio = 1.0
    elif stat.distinct_overflow:
        cardinality_ratio = 1.0
    else:
        cardinality_ratio = len(stat.distinct) / float(stat.presence)
    nested = bool(stat.types.intersection(_NESTED_TYPES))
    scalar_bonus = 0.2 if nested else 1.0
    return 2.0 * presence_ratio + 1.5 * (1.0 - cardinality_ratio) + scalar_bonus


def _extra_sort_key(key: str, stat: _FieldStats, total: int):
    """Sort key for extra columns (score first, then presence)."""
    return (_score(stat, total), stat.presence)


def _default_columns() -> List[ColumnSpec]:
    """Return the four role columns used when no records are available."""
    return [
        ColumnSpec(key="timestamp", title="Time", role=ROLE_TIME,
                   kind="text", width=240),
        ColumnSpec(key="level", title="Level", role=ROLE_LEVEL,
                   kind="text", width=110),
        ColumnSpec(key="logger", title="Logger", role=ROLE_LOGGER,
                   kind="text", width=210),
        ColumnSpec(key="message", title="Message", role=ROLE_MESSAGE,
                   kind="text", width=560, stretch=True),
    ]