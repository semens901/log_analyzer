"""Bottom status bar with file, record-count and view-mode information."""
import tkinter as tk
from tkinter import ttk

from .theme import Palette, Fonts, ui_font


class StatusBar(ttk.Frame):
    """Compact status bar shown at the bottom of the main window."""

    def __init__(self, master, file_name: str, record_count: int, view_mode: str):
        """Create the status bar for the given file and record count."""
        super().__init__(master, style="Surface.TFrame")
        self._status_var = tk.StringVar(value="Ready")
        self._build(file_name, record_count, view_mode)

    def _build(self, file_name: str, record_count: int, view_mode: str) -> None:
        """Lay out the left status message and the right information segments."""
        left = tk.Frame(self, bg=Palette.SURFACE)
        left.pack(side="left", padx=12, pady=4)
        self._dot = tk.Label(left, text="\u25CF", bg=Palette.SURFACE,
                             fg=Palette.ACCENT, font=ui_font(Fonts.SIZE_SMALL))
        self._dot.pack(side="left", padx=(0, 6))
        tk.Label(left, textvariable=self._status_var, bg=Palette.SURFACE,
                 fg=Palette.TEXT_MUTED, font=ui_font(Fonts.SIZE_SMALL)).pack(side="left")

        right = tk.Frame(self, bg=Palette.SURFACE)
        right.pack(side="right", padx=12, pady=4)
        self._file_label = self._segment(right, file_name, color=Palette.TEXT_MUTED)
        self._separator(right)
        self._count_label = self._segment(right, "%d records" % record_count, color=Palette.TEXT)
        self._separator(right)
        self._segment(right, view_mode, color=Palette.ACCENT)

    def _segment(self, parent, text: str, color: str = Palette.TEXT):
        """Add a text segment to the right-hand group and return its label."""
        label = tk.Label(parent, text=text, bg=Palette.SURFACE, fg=color,
                         font=ui_font(Fonts.SIZE_SMALL))
        label.pack(side="left", padx=8)
        return label

    def _separator(self, parent) -> None:
        """Add a thin vertical divider between status segments."""
        tk.Frame(parent, bg=Palette.BORDER, width=1, height=14).pack(
            side="left", padx=2, pady=2)

    def set_status(self, text: str) -> None:
        """Update the left-hand status message."""
        self._status_var.set(text)

    def set_record_count(self, count: int) -> None:
        """Update the record-count segment."""
        self._count_label.configure(text="%d records" % count)

    def set_file_name(self, name: str) -> None:
        """Update the displayed file name."""
        self._file_label.configure(text=name)
