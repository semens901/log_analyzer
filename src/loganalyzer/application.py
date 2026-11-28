"""Application layer: coordinates data access, core and presentation.

Loads a JSONL file (Data Access + Core) and launches the GUI (Presentation).
This keeps file reading out of the presentation layer and business logic out of
the widgets."""
from pathlib import Path
from typing import Dict, List, Optional, Tuple

from loganalyzer.core.parser import parse_line
from loganalyzer.core.schema import detect_columns
from loganalyzer.core.statistics import compute_summary
from loganalyzer.data_access.jsonl_reader import iter_lines
from loganalyzer.models.column_spec import ColumnSpec, ROLE_LEVEL
from loganalyzer.models.load_result import LoadResult

# ``LoadResult``, level summary and the detected column specification.
Summary = Dict[str, int]
LoadedData = Tuple[LoadResult, Summary, List[ColumnSpec]]

def default_log_path() -> str:
    """Return the default example log file (``examples/sample.jsonl``)."""
    # .../log_analyzer/src/loganalyzer/application.py -> repo root is parents[2]
    project_root = Path(__file__).resolve().parents[2]
    return str(project_root / "examples" / "sample.jsonl")


def load_log_file(path: str) -> LoadResult:
    """Read and parse a JSONL file into a LoadResult (streamed line by line)."""
    records = []
    errors = []
    # Stream the file line by line: keep valid records, collect per-line errors.
    try:
        for number, text in iter_lines(path):
            result = parse_line(number, text)
            if result.is_ok and result.data is not None:
                records.append(result.data)
            else:
                errors.append(result.error or ("Line %d: unknown error" % number))
    except OSError as exc:
        # File-level failure (missing file, permissions, decoding).
        errors.append("Cannot read file '%s': %s" % (path, exc))
    return LoadResult(records=records, errors=errors, file_path=path)


def _load(path: str) -> LoadedData:
    """Load a file and return ``(LoadResult, summary, columns)``."""
    result = load_log_file(path)
    columns = detect_columns(result.records)
    level_key = next((spec.key for spec in columns if spec.role == ROLE_LEVEL), "level")
    summary = compute_summary(result.records, level_key=level_key)
    return result, summary, columns


def load_default() -> LoadedData:
    """Load the bundled example file (``examples/sample.jsonl``)."""
    return _load(default_log_path())


def run(path: Optional[str] = None) -> None:
    """Application entry point: load data, then start the GUI."""
    load_result, summary, columns = _load(path) if path else load_default()
    # Import the GUI lazily so Data Access / Core do not require Tkinter.
    from loganalyzer.presentation.gui.app import launch

    launch(
        load_result=load_result,
        summary=summary,
        columns=columns,
        load_file_callback=_load,
    )
