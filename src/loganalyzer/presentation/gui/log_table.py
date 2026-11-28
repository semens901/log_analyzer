"""Log records table built on ttk.Treeview."""
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional

from .theme import Fonts, level_color, mono_font


class LogTable(ttk.Frame):
    """Treeview-based log viewer with scrollbars and per-level row colours."""

    COLUMNS = (
        ("time", "Time", 245, 200, False),
        ("level", "Level", 110, 85, False),
        ("logger", "Logger", 210, 140, False),
        ("message", "Message", 560, 200, True),
    )

    def __init__(
        self,
        master,
        records: List[Dict[str, Any]],
        on_select: Optional[Callable[[Optional[Dict[str, Any]]], None]] = None,
    ):
        """Create the table, then fill it with the given records."""
        super().__init__(master, style="Panel.TFrame")
        self._records = records
        self._on_select = on_select
        self._iid_to_record: Dict[str, Dict[str, Any]] = {}
        self._build()
        self._populate()

    def _build(self) -> None:
        """Create the Treeview, its scrollbars and the row-colour tags."""
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(
            self,
            columns=[column[0] for column in self.COLUMNS],
            show="headings",
            selectmode="browse",
            height=16,
        )
        for key, title, width, minwidth, stretch in self.COLUMNS:
            self.tree.heading(key, text=title, anchor="w")
            self.tree.column(key, width=width, minwidth=minwidth, stretch=stretch, anchor="w")

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview,
                            style="Vertical.TScrollbar")
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview,
                            style="Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        # Whole-row colours per level (Treeview cannot colour individual cells).
        for level in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            font = (Fonts.FAMILY_UI, Fonts.SIZE_BASE, "bold") if level == "CRITICAL" \
                else (Fonts.FAMILY_UI, Fonts.SIZE_BASE)
            self.tree.tag_configure(level, foreground=level_color(level), font=font)

        self.tree.bind("<<TreeviewSelect>>", self._handle_select)

    def _populate(self) -> None:
        """Insert every record as a row and remember its source dictionary."""
        for index, record in enumerate(self._records):
            # Use the row index as the Treeview item id and keep a lookup map.
            iid = str(index)
            self._iid_to_record[iid] = record
            self.tree.insert(
                "",
                "end",
                iid=iid,
                tags=(str(record.get("level", "")).upper(),),
                values=(
                    record.get("timestamp", ""),
                    record.get("level", ""),
                    record.get("logger", ""),
                    record.get("message", ""),
                ),
            )

    def set_records(self, records: List[Dict[str, Any]]) -> None:
        """Replace all rows with a new list of records (used when reloading)."""
        self._records = records
        self._iid_to_record.clear()
        for iid in self.tree.get_children(""):
            self.tree.delete(iid)
        self._populate()

    def _handle_select(self, _event=None) -> None:
        """Forward the record behind the selected row to the callback."""
        if self._on_select is None:
            return
        selection = self.tree.selection()
        record = self._iid_to_record.get(selection[0]) if selection else None
        self._on_select(record)

    def set_on_select(self, callback: Callable[[Optional[Dict[str, Any]]], None]) -> None:
        """Register a callback invoked when the selected row changes."""
        self._on_select = callback

    def select_first(self) -> None:
        """Select and focus the first row, if the table has any rows."""
        children = self.tree.get_children("")
        if children:
            self.tree.selection_set(children[0])
            self.tree.focus(children[0])

    def reset_columns(self) -> None:
        """Restore the default width settings of every column."""
        for key, _title, width, minwidth, stretch in self.COLUMNS:
            self.tree.column(key, width=width, minwidth=minwidth, stretch=stretch)
