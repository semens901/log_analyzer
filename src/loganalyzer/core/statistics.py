"""Aggregate statistics over parsed records (Core layer)."""
from typing import Any, Dict, List

# Canonical severity order shared by statistics and sorting.
LEVELS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


def compute_summary(records: List[Dict[str, Any]]) -> Dict[str, int]:
    """Count records per log level and return a summary dictionary.

    Keys: ``total`` plus one key per known level. ``total`` is the number of
    already-parsed records passed in.
    """
    summary: Dict[str, int] = {"total": len(records)}
    # Initialise one counter per known level.
    for level in LEVELS:
        summary[level] = 0
    # Unknown or missing levels only contribute to the total.
    for record in records:
        level = str(record.get("level", "")).upper()
        if level in summary:
            summary[level] += 1
    return summary
