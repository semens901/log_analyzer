"""Aggregated result of loading a log file."""
import os
from dataclasses import dataclass, field
from typing import Any, Dict, List


@dataclass
class LoadResult:
    """Successfully parsed records plus human-readable errors for skipped lines."""

    records: List[Dict[str, Any]] = field(default_factory=list)  # parsed records
    errors: List[str] = field(default_factory=list)              # skipped-line errors
    file_path: str = ""                                          # source file path

    @property
    def file_name(self) -> str:
        """Base name of the loaded file (for display)."""
        return os.path.basename(self.file_path) if self.file_path else ""

    @property
    def record_count(self) -> int:
        """Number of successfully parsed records."""
        return len(self.records)

    @property
    def error_count(self) -> int:
        """Number of lines that could not be parsed."""
        return len(self.errors)
