"""Dynamic log table: columns are built from the detected schema."""
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional

from loganalyzer.models.column_spec import ColumnSpec, ROLE_LEVEL, ROLE_MESSAGE
from loganalyzer.utils.level_utils import normalize_level

from .theme import Fonts, level_color
from .value_format import format_cell_value

Record = Dict[str, Any]
_LEVEL_TAGS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")


class LogTable(ttk.Frame):
    """Treeview-based log viewer whose columns come from the detected schema."""

    def __init__(self, master, records: List[Record], columns: List[ColumnSpec],
                 on_select: Optional[Callable[[Optional[Record]], None]] = None):
        """Create the table for the given records and column specification."""
        super().__init__(master, style="Panel.TFrame")
        self._records = records
        self._columns = columns
        self._on_select = on_select
        self._iid_to_record: Dict[str, Record] = {}
        self._column_ids: List[str] = [
            "col_%d" % index for index in range(len(columns))
        ]
        self._level_key = self._find_role_key(ROLE_LEVEL)
        self._build()
        self._populate()

    def _find_role_key(self, role: str) -> Optional[str]:
        """Return the record key that plays the given semantic role."""
        for spec in self._columns:
            if spec.role == role:
                return spec.key
        return None

    def _build(self) -> None:
        """Create the Treeview, its scrollbars and the row-colour tags."""
        self.rowconfigure(0, weight=1)
        self.columnconfigure(0, weight=1)

        self.tree = ttk.Treeview(self, columns=self._column_ids, show="headings",
                                 selectmode="browse", height=16)
        self._apply_columns()

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview,
                            style="Vertical.TScrollbar")
        hsb = ttk.Scrollbar(self, orient="horizontal", command=self.tree.xview,
                            style="Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        vsb.grid(row=0, column=1, sticky="ns")
        hsb.grid(row=1, column=0, sticky="ew")

        # Whole-row colours per level (Treeview cannot colour individual cells).
        for level in _LEVEL_TAGS:
            font = (Fonts.FAMILY_UI, Fonts.SIZE_BASE, "bold") if level == "CRITICAL" \
                else (Fonts.FAMILY_UI, Fonts.SIZE_BASE)
            self.tree.tag_configure(level, foreground=level_color(level), font=font)

        self.tree.bind("<<TreeviewSelect>>", self._handle_select)

    def _apply_columns(self) -> None:
        """Configure Treeview headings and widths from the ColumnSpec list."""
        for column_id, spec in zip(self._column_ids, self._columns):
            self.tree.heading(column_id, text=spec.title, anchor="w")
            minwidth = spec.width if spec.role == ROLE_MESSAGE else max(60, spec.width // 2)
            self.tree.column(column_id, width=spec.width, minwidth=minwidth,
                             stretch=spec.stretch, anchor="w")

    def _populate(self) -> None:
        """Insert every record as a row, formatting values for the columns."""
        for index, record in enumerate(self._records):
            iid = str(index)
            self._iid_to_record[iid] = record
            values = tuple(format_cell_value(record, spec.key) for spec in self._columns)
            self.tree.insert("", "end", iid=iid, tags=self._tags_for(record), values=values)

    def _tags_for(self, record: Record):
        """Return the Treeview tags (level colour) for a record."""
        if self._level_key is None:
            return ()
        level = normalize_level(record.get(self._level_key))
        return (level,) if level in _LEVEL_TAGS else ()

    def _handle_select(self, _event=None) -> None:
        """Forward the record behind the selected row to the callback."""
        if self._on_select is None:
            return
        selection = self.tree.selection()
        record = self._iid_to_record.get(selection[0]) if selection else None
        self._on_select(record)

    def set_on_select(self, callback: Callable[[Optional[Record]], None]) -> None:
        """Register a callback invoked when the selected row changes."""
        self._on_select = callback

    def select_first(self) -> None:
        """Select and focus the first row, if the table has any rows."""
        children = self.tree.get_children("")
        if children:
            self.tree.selection_set(children[0])
            self.tree.focus(children[0])

    def reset_columns(self) -> None:
        """Restore the default widths of the current columns."""
        self._apply_columns()

    def set_data(self, records: List[Record], columns: List[ColumnSpec]) -> None:
        """Replace data and rebuild the column set when the schema changes."""
        self._records = records
        self._columns = columns
        self._column_ids = ["col_%d" % index for index in range(len(columns))]
        self._level_key = self._find_role_key(ROLE_LEVEL)
        self.tree.configure(columns=self._column_ids)
        self._apply_columns()
        self._iid_to_record.clear()
        for iid in self.tree.get_children(""):
            self.tree.delete(iid)
        self._populate()