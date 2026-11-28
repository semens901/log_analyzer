"""Display-only JSON rendering for the record details panel.

This module does not parse log files and does not implement application logic.
It only pretty-prints an already parsed record and applies lightweight syntax
colouring inside a Tk Text widget so the details panel looks like a real JSON
viewer.
"""
import json
import re
import tkinter as tk
from typing import Any, Dict, Optional

from .theme import Palette

# One regex with named groups: keys, strings, numbers, literals (bool/null), punct.
_TOKEN_RE = re.compile(
    r'(?P<key>"(?:\\.|[^"\\])*"(?=\s*:))'
    r'|(?P<string>"(?:\\.|[^"\\])*")'
    r'|(?P<number>-?\b\d+(?:\.\d+)?(?:[eE][+-]?\d+)?\b)'
    r'|(?P<literal>\b(?:true|false|null)\b)'
    r'|(?P<punct>[\[\]{}:,])'
)

_TAG_COLORS: Dict[str, str] = {
    "key": Palette.JSON_KEY,
    "string": Palette.JSON_STRING,
    "number": Palette.JSON_NUMBER,
    "literal": Palette.JSON_LITERAL,
    "punct": Palette.JSON_PUNCT,
}


def configure_json_tags(text_widget: tk.Text) -> None:
    """Register the syntax-colour tags on a Text widget."""
    for tag, color in _TAG_COLORS.items():
        text_widget.tag_configure(tag, foreground=color)


def format_record(record: Any) -> str:
    """Pretty-print a record dictionary as JSON text."""
    return json.dumps(record, indent=4, ensure_ascii=False)


def render_record(text_widget: tk.Text, record: Optional[Any]) -> None:
    """Render a record into the given read-only Text widget."""
    text_widget.configure(state="normal")
    text_widget.delete("1.0", "end")
    if record is None:
        # Empty state shown when no row is selected.
        text_widget.insert("end", "Select a record to view its JSON details.")
        text_widget.configure(state="disabled")
        return
    text = format_record(record)
    text_widget.insert("end", text)
    _apply_highlights(text_widget, text)
    text_widget.configure(state="disabled")


def _apply_highlights(text_widget: tk.Text, text: str) -> None:
    """Apply syntax tags to every recognised JSON token in ``text``."""
    for match in _TOKEN_RE.finditer(text):
        tag = match.lastgroup
        if not tag:
            continue
        start = text_widget.index("1.0 + %d chars" % match.start())
        end = text_widget.index("1.0 + %d chars" % match.end())
        text_widget.tag_add(tag, start, end)
