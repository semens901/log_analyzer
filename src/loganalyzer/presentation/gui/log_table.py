"""Log records table built on ttk.Treeview."""
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional

from .theme import Fonts, level_color, mono_font

Record = Dict[str, Any]
SortCallback = Callable[[List[Record], str, bool], List[Record]]


class LogTable(ttk.Frame):
    """Treeview-based log viewer with scrollbars and per-level row colours."""

    COLUMNS = (
        ("time", "Time", 260, 200, False),
        ("level", "Level", 110, 85, False),
        ("logger", "Logger", 210, 140, False),
        ("message", "Message", 560, 200, True),
    )

    SORTABLE_COLUMNS = ("time", "level")

    def __init__(
        self,
        master,
        records: List[Dict[str, Any]],
        on_select: Optional[Callable[[Optional[Dict[str, Any]]], None]] = None,
        sort_callback: Optional[SortCallback] = None,
    ):
        """Create the table, then fill it with the given records."""
        super().__init__(master, style="Panel.TFrame")
        self._records = records
        self._on_select = on_select
        self._sort_callback = sort_callback
        self._iid_to_record: Dict[str, Record] = {}
        self._sort_column = None      # active sortable column (or None)
        self._descending = False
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
            options = {"text": title, "anchor": "w"}
            if key in self.SORTABLE_COLUMNS:
                options["command"] = lambda k=key: self.toggle_sort(k)
            self.tree.heading(key, **options)
            self.tree.column(key, width=width, minwidth=minwidth,
                             stretch=stretch, anchor="w")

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

    def toggle_time_sort(self) -> None:
        """Sort by time, toggling the direction on each click."""
        self.toggle_sort("time")

    def sort_by_time(self, descending: bool = False) -> None:
        """Sort the current rows by timestamp with an explicit direction."""
        self._sort_column = "time"
        self._descending = descending
        self._apply_sort("time", descending)

    def _reorder_rows(self, ordered: List[Record]) -> None:
        """Move existing rows into order, keeping the cursor at the same position.

        Rows are reordered in place with ``Treeview.move`` (no re-insertion).
        The selection is anchored to the same row index, so the highlighted row
        stays visually in place while the record under it changes.
        """
        selection = self.tree.selection()
        children_before = self.tree.get_children("")
        old_index = children_before.index(selection[0]) if selection else None
        top = self.tree.yview()[0]

        iid_by_id = {id(record): iid for iid, record in self._iid_to_record.items()}
        for position, record in enumerate(ordered):
            iid = iid_by_id.get(id(record))
            if iid is not None:
                self.tree.move(iid, "", position)

        # Keep the viewport where it was so the table does not jump on sort.
        self.tree.yview_moveto(top)

        if old_index is None:
            return
        children_after = self.tree.get_children("")
        if not children_after:
            return
        anchor = children_after[min(old_index, len(children_after) - 1)]
        self.tree.selection_set(anchor)
        self.tree.focus(anchor)
        if self._on_select is not None:
            self._on_select(self._iid_to_record.get(anchor))

    def set_records(self, records: List[Record]) -> None:
        """Replace rows (used on reload) and reset the sort indicator."""
        self._records = records
        self._sort_column = None
        self._descending = False
        self._iid_to_record.clear()
        for iid in self.tree.get_children(""):
            self.tree.delete(iid)
        self._populate()
        self._update_sort_indicator()

    def toggle_sort(self, column: str) -> None:
        """Sort by ``column``; clicking the same column again reverses it."""
        if self._sort_column == column:
            self._descending = not self._descending
        else:
            self._sort_column = column
            self._descending = False
        self._apply_sort(column, self._descending)

    def _apply_sort(self, column: str, descending: bool) -> None:
        """Order rows via the injected callback and reorder them in place."""
        self._descending = descending
        if self._sort_callback is not None:
            ordered = self._sort_callback(list(self._records), column, descending)
        else:
            ordered = self._fallback_sort(column, descending)
        self._reorder_rows(ordered)          # same cursor-anchored behaviour
        self._records = ordered
        self._update_sort_indicator()

    def _fallback_sort(self, column: str, descending: bool) -> List[Record]:
        """Local sort used when no Application callback was injected."""
        if column == "time":
            return sorted(self._records,
                          key=lambda rec: str(rec.get("timestamp", "")),
                          reverse=descending)
        if column == "level":
            ranks = {name: index for index, name in enumerate(
                ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"))}
            known = []
            unknown = []
            for record in self._records:
                text = str(record.get("level", "")).upper()
                if text in ranks:
                    known.append((ranks[text], record))
                else:
                    unknown.append((text, record))
            known.sort(key=lambda item: item[0], reverse=descending)
            unknown.sort(key=lambda item: item[0])
            ordered = [record for _rank, record in known]
            ordered.extend(record for _name, record in unknown)
            return ordered
        return list(self._records)

    def _update_sort_indicator(self) -> None:
        """Show the ▲/▼ arrow on the active column and clear the others."""
        titles = {key: title for key, title, _w, _m, _s in self.COLUMNS}
        for key, title in titles.items():
            self.tree.heading(key, text=title)
        if self._sort_column is not None:
            arrow = "\u25BC" if self._descending else "\u25B2"
            self.tree.heading(self._sort_column,
                              text=titles[self._sort_column] + " " + arrow)