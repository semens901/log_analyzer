"""Sequential, lazy reading of JSONL files (Data Access layer).

This module only reads raw lines from disk; it does not parse JSON. Parsing is
the responsibility of the Core layer.
"""
from typing import Iterator, Tuple


def iter_lines(path: str) -> Iterator[Tuple[int, str]]:
    """Yield ``(line_number, line_text)`` for non-empty lines of a JSONL file.

    Lines are read lazily (one at a time) so large files are not loaded into
    memory. Blank lines are skipped. I/O errors (missing file, permissions,
    decoding) propagate to the caller, which reports them.
    """
    # Open as UTF-8 text and rely on the context manager to close the file.
    with open(path, "r", encoding="utf-8") as handle:
        for number, raw in enumerate(handle, start=1):
            # Remove only the line terminator; keep the JSON payload intact.
            text = raw.rstrip("\r\n")
            if text.strip() == "":
                continue  # skip blank lines
            yield number, text
