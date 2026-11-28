"""Result of parsing a single JSONL line."""
from dataclasses import dataclass
from typing import Any, Dict, Optional


@dataclass
class ParsingResult:
    """Outcome of parsing one line: either ``data`` or an ``error`` message."""

    data: Optional[Dict[str, Any]]  # parsed JSON object (None on error)
    error: Optional[str]            # human-readable error message (None on success)
    line_number: int                # source line number (1-based)

    @property
    def is_ok(self) -> bool:
        """True when the line produced a record and no error."""
        return self.error is None and self.data is not None
