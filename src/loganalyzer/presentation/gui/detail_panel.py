"""Record details panel: metadata summary plus a highlighted JSON view."""
import tkinter as tk
from tkinter import ttk
from typing import Any, Dict, Optional

from .theme import Palette, Fonts, level_color, mono_font, ui_font
from .json_highlighter import configure_json_tags, render_record


class RecordDetailPanel(ttk.Frame):
    """Shows the selected record's metadata and pretty-printed JSON."""

    def __init__(self, master):
        """Create the metadata labels and the read-only JSON view."""
        super().__init__(master, style="Panel.TFrame")
        self._build()
        self.show_record(None)

    def _build(self) -> None:
        """Build the header, metadata rows, message label and JSON area."""
        self.columnconfigure(0, weight=1)
        self.rowconfigure(3, weight=1)

        header = tk.Frame(self, bg=Palette.PANEL)
        header.grid(row=0, column=0, sticky="ew", padx=12, pady=(8, 4))
        header.columnconfigure(0, weight=1)
        tk.Label(header, text="Record Details", bg=Palette.PANEL, fg=Palette.TEXT_MUTED,
                 font=ui_font(Fonts.SIZE_SMALL, bold=True)).grid(row=0, column=0, sticky="w")
        self._level_badge = tk.Label(header, text="\u2014", bg=Palette.SURFACE, fg=Palette.TEXT,
                                     font=ui_font(Fonts.SIZE_SMALL, bold=True), padx=8, pady=1)
        self._level_badge.grid(row=0, column=1, sticky="e")

        meta = tk.Frame(self, bg=Palette.PANEL)
        meta.grid(row=1, column=0, sticky="ew", padx=12)
        meta.columnconfigure(1, weight=1)
        self._time_lbl = self._meta_row(meta, 0, "Time")
        self._logger_lbl = self._meta_row(meta, 1, "Logger")

        self._message_lbl = tk.Label(self, text="", bg=Palette.PANEL, fg=Palette.TEXT,
                                     font=ui_font(Fonts.SIZE_BASE), anchor="w",
                                     justify="left", wraplength=900)
        self._message_lbl.grid(row=2, column=0, sticky="ew", padx=12, pady=(2, 6))

        text_frame = tk.Frame(self, bg=Palette.SURFACE)
        text_frame.grid(row=3, column=0, sticky="nsew", padx=12, pady=(0, 12))
        text_frame.rowconfigure(0, weight=1)
        text_frame.columnconfigure(0, weight=1)

        # Read-only JSON view: monospace font, dark selection, small requested height.
        self._json = tk.Text(text_frame, wrap="none", bg=Palette.SURFACE, fg=Palette.TEXT,
                             insertbackground=Palette.TEXT, relief="flat", bd=0,
                             selectbackground=Palette.SELECTION, selectforeground="#FFFFFF",
                             highlightthickness=0, padx=10, pady=8, font=mono_font(),
                             height=8, width=24)
        vsb = ttk.Scrollbar(text_frame, orient="vertical", command=self._json.yview,
                            style="Vertical.TScrollbar")
        hsb = ttk.Scrollbar(text_frame, orient="horizontal", command=self._json.xview,
                            style="Horizontal.TScrollbar")
        self._json.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)
        self._json.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")
        configure_json_tags(self._json)

        self.bind("<Configure>", self._on_resize)

    def _meta_row(self, parent, row: int, label: str) -> tk.Label:
        """Create a label/value metadata row and return the value label."""
        tk.Label(parent, text=label, bg=Palette.PANEL, fg=Palette.TEXT_MUTED,
                 font=ui_font(Fonts.SIZE_SMALL), width=7, anchor="w").grid(
            row=row, column=0, sticky="w", pady=1)
        value = tk.Label(parent, text="\u2014", bg=Palette.PANEL, fg=Palette.TEXT,
                         font=ui_font(Fonts.SIZE_SMALL), anchor="w")
        value.grid(row=row, column=1, sticky="w", pady=1)
        return value

    def _on_resize(self, event) -> None:
        """Keep the message label wrapped to the current panel width."""
        self._message_lbl.configure(wraplength=max(200, event.width - 40))

    def show_record(self, record: Optional[Dict[str, Any]]) -> None:
        """Display the given record (or a placeholder when ``None``)."""
        if record is None:
            self._level_badge.configure(text="\u2014", bg=Palette.SURFACE, fg=Palette.TEXT)
            self._time_lbl.configure(text="\u2014")
            self._logger_lbl.configure(text="\u2014")
            self._message_lbl.configure(text="No record selected.")
            render_record(self._json, None)
            return

        level = str(record.get("level", ""))
        if level:
            self._level_badge.configure(text=level, bg=level_color(level), fg="#1E1E1E")
        else:
            self._level_badge.configure(text="\u2014", bg=Palette.SURFACE, fg=Palette.TEXT)
        self._time_lbl.configure(text=record.get("timestamp", "\u2014"))
        self._logger_lbl.configure(text=record.get("logger", "\u2014"))
        self._message_lbl.configure(text=record.get("message", ""))
        render_record(self._json, record)
