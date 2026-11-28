"""Aggregate statistics over parsed records (Core layer)."""
from typing import Any, Dict, List

from loganalyzer.utils.level_utils import normalize_level

# Canonical severity order shared by statistics and sorting.
LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


def compute_summary(records: List[Dict[str, Any]],
                    level_key: str = "level") -> Dict[str, int]:
    """Count records per log level and return a summary dictionary.

    ``level_key`` is the record key that holds the level (role detection may
    find it under an alias such as ``severity``). Keys: ``total`` plus one key
    per known level; unknown/missing levels only contribute to the total.
    """
    summary: Dict[str, int] = {"total": len(records)}
    # Initialise one counter per known level.
    for level in LEVELS:
        summary[level] = 0
    # Unknown or missing levels only contribute to the total.
    for record in records:
        level = normalize_level(record.get(level_key))
        if level in summary:
            summary[level] += 1
    return summary
