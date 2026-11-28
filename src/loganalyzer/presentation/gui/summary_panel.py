"""Compact summary strip with per-level record counters."""
import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, List, Tuple

from .theme import Palette, Fonts, level_color, ui_font


class SummaryPanel(ttk.Frame):
    """A slim row of record counters with restrained level accents."""

    def __init__(self, master, summary: Dict[str, Any]):
        """Create the counter cells for the given summary values."""
        super().__init__(master, style="Panel.TFrame")
        self._value_labels: Dict[str, Any] = {}
        self._build(summary)

    def _build(self, summary: Dict[str, Any]) -> None:
        """Lay out one compact ``dot + name + value`` cell per counter."""
        cells: List[Tuple[str, str, str]] = [
            ("total", "Total Records", Palette.ACCENT),
            ("DEBUG", "DEBUG", level_color("DEBUG")),
            ("INFO", "INFO", level_color("INFO")),
            ("WARNING", "WARNING", level_color("WARNING")),
            ("ERROR", "ERROR", level_color("ERROR")),
            ("CRITICAL", "CRITICAL", level_color("CRITICAL")),
        ]

        column = 0
        for index, (key, label, color) in enumerate(cells):
            cell = tk.Frame(self, bg=Palette.PANEL)
            cell.grid(row=0, column=column, sticky="w",
                      padx=(16 if index == 0 else 14, 0), pady=8)

            tk.Label(cell, text="\u25CF", bg=Palette.PANEL, fg=color,
                     font=ui_font(Fonts.SIZE_BASE)).pack(side="left", padx=(0, 6))
            tk.Label(cell, text=label, bg=Palette.PANEL, fg=Palette.TEXT_MUTED,
                     font=ui_font(Fonts.SIZE_SMALL)).pack(side="left")
            value_color = Palette.TEXT if key == "total" else color
            value_label = tk.Label(cell, text=str(summary.get(key, 0)), bg=Palette.PANEL,
                                   fg=value_color, font=ui_font(Fonts.SIZE_MEDIUM, bold=True))
            value_label.pack(side="left", padx=(7, 0))
            self._value_labels[key] = value_label

            column += 1
            if index < len(cells) - 1:
                sep = tk.Frame(self, bg=Palette.BORDER, width=1, height=18)
                sep.grid(row=0, column=column, padx=4)
                column += 1

        self.columnconfigure(column, weight=1)

    def set_summary(self, summary: Dict[str, Any]) -> None:
        """Update the displayed counter values."""
        for key, label in self._value_labels.items():
            label.configure(text=str(summary.get(key, 0)))
