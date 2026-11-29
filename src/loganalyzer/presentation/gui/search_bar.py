"""Per-column search fields shown above the log table."""
import tkinter as tk
from tkinter import ttk
from typing import Callable, Dict, List, Optional

from loganalyzer.models.column_spec import ColumnSpec

from .theme import Palette

Queries = Dict[str, str]
ChangeCallback = Callable[[Queries], None]
ResizeCallback = Callable[[int, int], None]


class ColumnSearchBar(ttk.Frame):
    """A row of entries aligned with the dynamic table columns."""

    HEIGHT = 28
    DEBOUNCE_MS = 180
    MIN_COLUMN_WIDTH = 60
    EDGE_MARGIN = 6

    def __init__(self, master, columns: List[ColumnSpec],
                 on_change: ChangeCallback,
                 on_resize: Optional[ResizeCallback] = None):
        """Create one search entry per column."""
        super().__init__(master, style="Panel.TFrame")
        self._columns = list(columns)
        self._on_change = on_change
        self._on_resize = on_resize
        self._entries: Dict[str, ttk.Entry] = {}
        self._widths: List[int] = []
        self._after_id: Optional[str] = None
        self._resize_index: Optional[int] = None
        self._resize_start_x = 0
        self._resize_start_width = 0

        self._canvas = tk.Canvas(
            self,
            height=self.HEIGHT,
            highlightthickness=0,
            borderwidth=0,
            background=Palette.PANEL,
        )
        self._canvas.pack(side="left", fill="x", expand=True)
        self._inner = ttk.Frame(self._canvas, style="Panel.TFrame")
        self._window_id = self._canvas.create_window(
            (0, 0), window=self._inner, anchor="nw"
        )
        self._build_entries()

    def _build_entries(self) -> None:
        """Build entries and initial column widths."""
        for index, spec in enumerate(self._columns):
            entry = ttk.Entry(self._inner, style="Search.TEntry", width=1)
            entry.grid(row=0, column=index, sticky="ew", padx=0)
            entry.bind("<KeyRelease>", self._schedule_change)
            entry.bind("<Control-a>", self._on_select_all)
            entry.bind("<Control-A>", self._on_select_all)
            entry.bind("<Motion>",
                       lambda event, i=index: self._on_entry_motion(event, i))
            entry.bind("<Leave>",
                       lambda event, i=index: self._on_entry_leave(event, i))
            entry.bind("<ButtonPress-1>",
                       lambda event, i=index: self._on_entry_press(event, i))
            entry.bind("<B1-Motion>",
                       lambda event, i=index: self._on_entry_drag(event, i))
            entry.bind("<ButtonRelease-1>",
                       lambda event, i=index: self._on_entry_release(event, i))
            self._entries[spec.key] = entry
            self._inner.grid_columnconfigure(index, minsize=spec.width,
                                             weight=0)
        self.set_widths([spec.width for spec in self._columns])

    def _on_select_all(self, event):
        """Select the whole entry text when Ctrl+A is pressed."""
        entry = event.widget
        entry.select_range(0, "end")
        entry.icursor("end")
        return "break"

    def _on_entry_motion(self, event, index: int) -> None:
        """Show the horizontal-resize cursor near the entry's right edge."""
        if self._resize_index is not None:
            return
        entry = self._entries[self._columns[index].key]
        if event.x >= entry.winfo_width() - self.EDGE_MARGIN:
            entry.configure(cursor="sb_h_double_arrow")
        else:
            entry.configure(cursor="xterm")

    def _on_entry_leave(self, _event, index: int) -> None:
        """Restore the text cursor after leaving an entry."""
        if self._resize_index is not None:
            return
        entry = self._entries[self._columns[index].key]
        entry.configure(cursor="")

    def _on_entry_press(self, event, index: int):
        """Start resizing if the press is near the entry's right edge."""
        entry = self._entries[self._columns[index].key]
        if event.x < entry.winfo_width() - self.EDGE_MARGIN:
            return None

        self._resize_index = index
        self._resize_start_x = event.x_root
        self._resize_start_width = self._widths[index]
        entry.configure(cursor="sb_h_double_arrow")
        return "break"

    def _on_entry_drag(self, event, index: int):
        """Resize the search cell and its Treeview column together."""
        if self._resize_index != index:
            return None

        delta = event.x_root - self._resize_start_x
        width = max(self.MIN_COLUMN_WIDTH,
                    self._resize_start_width + delta)
        self.set_column_width(index, width)
        if self._on_resize is not None:
            self._on_resize(index, width)
        return "break"

    def _on_entry_release(self, _event, index: int):
        """Finish resizing and restore the cursor."""
        if self._resize_index != index:
            return None

        entry = self._entries[self._columns[index].key]
        self._resize_index = None
        entry.configure(cursor="")
        if self._on_resize is not None:
            self._on_resize(index, self._widths[index])
        return "break"

    def _schedule_change(self, _event=None) -> None:
        """Debounce table rebuilds while the user is typing."""
        if self._after_id is not None:
            self.after_cancel(self._after_id)
        self._after_id = self.after(self.DEBOUNCE_MS, self._emit_change)

    def _emit_change(self) -> None:
        """Send the current queries to LogTable."""
        self._after_id = None
        self._on_change(self.get_queries())

    def get_queries(self) -> Queries:
        """Return current text keyed by the record key of each column."""
        return {
            spec.key: self._entries[spec.key].get()
            for spec in self._columns
            if spec.key in self._entries
        }

    def set_widths(self, widths: List[int]) -> None:
        """Set all entry cells to the Treeview column widths."""
        self._widths = [max(1, int(width)) for width in widths]
        for index, width in enumerate(self._widths):
            self._inner.grid_columnconfigure(index, minsize=width, weight=0)
        self._update_scrollregion()

    def set_column_width(self, index: int, width: int) -> None:
        """Set one entry cell width while dragging its border."""
        if not 0 <= index < len(self._widths):
            return
        self._widths[index] = max(1, int(width))
        self._inner.grid_columnconfigure(
            index, minsize=self._widths[index], weight=0
        )
        self._update_scrollregion()

    def _update_scrollregion(self) -> None:
        """Update the canvas extent after a width change."""
        total = sum(self._widths)
        self._canvas.configure(scrollregion=(0, 0, total, self.HEIGHT))
        self._canvas.itemconfigure(self._window_id, width=total)

    def set_columns(self, columns: List[ColumnSpec]) -> None:
        """Rebuild entries after a file with a different schema is opened."""
        for entry in self._entries.values():
            entry.destroy()
        self._entries.clear()
        self._widths = []

        old_count = len(self._columns)
        self._columns = list(columns)
        for index in range(max(old_count, len(self._columns))):
            self._inner.grid_columnconfigure(index, minsize=0)

        self._build_entries()

    def clear(self, notify: bool = False) -> None:
        """Clear all fields; optionally notify the table."""
        for entry in self._entries.values():
            entry.delete(0, "end")
        if notify:
            self._emit_change()

    def xview(self, *args):
        """Forward horizontal scrolling to the internal canvas."""
        return self._canvas.xview(*args)