"""Top application bar: branding, current file info and the Open File action."""
import tkinter as tk
from tkinter import ttk
from typing import Callable

from .theme import Palette, Fonts, ui_font


class TopBar(ttk.Frame):
    """Header row with the application title, file info and Open File button."""

    def __init__(self, master, file_name: str, file_path: str, on_open_file: Callable[[], None]):
        """Build the header with the current file name/path and Open button."""
        super().__init__(master, style="Panel.TFrame")
        self._on_open_file = on_open_file
        self._build(file_name, file_path)

    def _build(self, file_name: str, file_path: str) -> None:
        """Create logo, title, file info block and the accent Open File button."""
        self.columnconfigure(1, weight=1)

        # Accent logo badge.
        logo = tk.Label(
            self,
            text="LA",
            bg=Palette.ACCENT,
            fg="#FFFFFF",
            font=ui_font(Fonts.SIZE_MEDIUM, bold=True),
            padx=6,
            pady=2,
        )
        logo.grid(row=0, column=0, rowspan=2, padx=(16, 12), pady=10, sticky="w")

        title = ttk.Label(self, text="LogAnalyzer", style="Title.TLabel")
        title.grid(row=0, column=1, sticky="w", pady=(10, 0))

        subtitle = ttk.Label(self, text="Structured JSON Log Viewer", style="Subtitle.TLabel")
        subtitle.grid(row=1, column=1, sticky="w", pady=(0, 10))

        # File information block.
        info = tk.Frame(self, bg=Palette.PANEL)
        info.grid(row=0, column=2, rowspan=2, sticky="e", padx=(12, 12))
        self._name_label = tk.Label(info, text=file_name, bg=Palette.PANEL,
                                    fg=Palette.TEXT, font=ui_font(Fonts.SIZE_SMALL))
        self._name_label.pack(side="top", anchor="e")
        self._path_label = tk.Label(info, text=file_path, bg=Palette.PANEL,
                                    fg=Palette.TEXT_MUTED, font=ui_font(Fonts.SIZE_SMALL))
        self._path_label.pack(side="top", anchor="e")

        self.open_button = ttk.Button(
            self, text="Open File", style="Accent.TButton", command=self._on_open_file
        )
        self.open_button.grid(row=0, column=3, rowspan=2, padx=(0, 16), pady=10)

    def set_file(self, file_name: str, file_path: str) -> None:
        """Update the displayed file name / path."""
        self._name_label.configure(text=file_name)
        self._path_label.configure(text=file_path)
