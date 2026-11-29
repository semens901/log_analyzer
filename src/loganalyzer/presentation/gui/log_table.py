"""Dynamic log table: columns are built from the detected schema."""
import tkinter.font as tkfont
from tkinter import ttk
from typing import Any, Callable, Dict, List, Optional

from loganalyzer.core.filter_engine import filter_records
from loganalyzer.core.sorter import sort_by_column
from loganalyzer.models.column_spec import ColumnSpec, ROLE_LEVEL, ROLE_MESSAGE
from loganalyzer.utils.level_utils import normalize_level

from .search_bar import ColumnSearchBar
from .theme import Fonts, level_color
from .value_format import format_cell_value
from .json_highlighter import format_record

Record = Dict[str, Any]
_LEVEL_TAGS = ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL")

class LogTable(ttk.Frame):
    """Treeview-based log viewer whose columns come from the detected schema."""

    _SORT_ASC = "\u25B2"
    _SORT_DESC = "\u25BC"

    def __init__(self, master, records: List[Record], columns: List[ColumnSpec],
                 on_select: Optional[Callable[[Optional[Record]], None]] = None):
        """Create the table for the given records and column specification."""
        super().__init__(master, style="Panel.TFrame")
        self._source_records = list(records)
        self._records = list(records)
        self._columns = list(columns)
        self._on_select = on_select
        self._queries: Dict[str, str] = {}
        self._iid_to_record: Dict[str, Record] = {}
        self._iid_by_record_id: Dict[int, str] = {}
        self._column_ids: List[str] = [
            "col_%d" % index for index in range(len(self._columns))
        ]
        self._sort_column_id: Optional[str] = None
        self._sort_descending = False
        self._level_key = self._find_role_key(ROLE_LEVEL)
        self._cell_font = tkfont.Font(root=self, family=Fonts.FAMILY_UI,
                                      size=Fonts.SIZE_BASE)
        # All state must exist before the widgets are built and populated.
        self._rebuild_record_iids()
        self._build()
        self._populate()

        self._clear_initial_selection()
        self.after_idle(self._clear_initial_selection)


    def _find_role_key(self, role: str) -> Optional[str]:
        """Return the record key that plays the given semantic role."""
        for spec in self._columns:
            if spec.role == role:
                return spec.key
        return None

    def _build(self) -> None:
        """Create the search row, Treeview, scrollbars and row-colour tags."""
        self.rowconfigure(1, weight=1)
        self.columnconfigure(0, weight=1)

        self.search_bar = ColumnSearchBar(
            self, self._columns, self._on_search_change,
            self._on_search_resize,
        )
        self.search_bar.grid(row=0, column=0, sticky="ew")

        self.tree = ttk.Treeview(self, columns=self._column_ids, show="headings",
                                 selectmode="browse", height=16)
        self._apply_columns()

        vsb = ttk.Scrollbar(self, orient="vertical", command=self.tree.yview,
                            style="Vertical.TScrollbar")
        self._hsb = ttk.Scrollbar(self, orient="horizontal",
                                  command=self._on_xview,
                                  style="Horizontal.TScrollbar")
        self.tree.configure(yscrollcommand=vsb.set,
                            xscrollcommand=self._on_tree_xscroll)

        self.tree.grid(row=1, column=0, sticky="nsew")
        vsb.grid(row=1, column=1, sticky="ns")
        self._hsb.grid(row=2, column=0, sticky="ew")

        # Whole-row colours per level (Treeview cannot colour individual cells).
        for level in _LEVEL_TAGS:
            font = (Fonts.FAMILY_UI, Fonts.SIZE_BASE, "bold") if level == "CRITICAL" \
                else (Fonts.FAMILY_UI, Fonts.SIZE_BASE)
            self.tree.tag_configure(level, foreground=level_color(level), font=font)

        self.tree.bind("<<TreeviewSelect>>", self._handle_select)
        self.tree.bind("<Control-c>", self._copy_selected_record)
        self.tree.bind(
            "<B1-Motion>",
            lambda _event: self._sync_search_widths(),
            add="+",
        )
        self.tree.bind(
            "<ButtonRelease-1>",
            lambda _event: self.after_idle(self._sync_search_widths),
            add="+",
        )

        self.winfo_toplevel().bind("<Shift-F3>", self.on_find_next)
        self.winfo_toplevel().bind("<Shift-F2>", self.on_find_prev)


    def _on_xview(self, *args) -> None:
        """Scroll table and search row horizontally together."""
        self.tree.xview(*args)
        self.search_bar.xview(*args)

    def _on_tree_xscroll(self, first, last) -> None:
        """Keep the search row aligned when the Treeview scrolls."""
        self._hsb.set(first, last)
        self.search_bar.xview("moveto", first)

    def _sync_search_widths(self) -> None:
        """Match search-entry widths to the current Treeview columns."""
        widths = [
            int(self.tree.column(column_id, "width"))
            for column_id in self._column_ids
        ]
        self.search_bar.set_widths(widths)

    def _on_search_change(self, queries: Dict[str, str]) -> None:
        """Apply a new set of per-column queries."""
        self._queries = dict(queries)
        self._rebuild_view(keep_selection=True)

    def _on_search_resize(self, index: int, width: int) -> None:
        """Resize a Treeview column when its search entry is dragged."""
        if not 0 <= index < len(self._column_ids):
            return
        column_id = self._column_ids[index]
        self.tree.column(column_id, width=max(60, int(width)))
        actual = int(self.tree.column(column_id, "width"))
        self.search_bar.set_column_width(index, actual)

    def _rebuild_view(self, keep_selection: bool = True,
                      keep_position: bool = False) -> None:
        """Filter, sort and repopulate the table from the source records.

        With ``keep_position`` (used for sorting) the highlighted row keeps its
        row index, so the record displayed there changes according to the new
        order. Otherwise the same record is re-selected where it moved to.
        """
        selected, old_index, old_yview = self._capture_view_state()
        if not keep_selection:
            selected = None

        records = filter_records(
            self._source_records,
            self._columns,
            self._queries,
            text_of=format_cell_value,
        )

        if self._sort_column_id is not None:
            try:
                index = self._column_ids.index(self._sort_column_id)
            except ValueError:
                index = None
            if index is not None:
                records = sort_by_column(
                    records,
                    self._columns[index],
                    descending=self._sort_descending,
                )

        self._records = records
        self._apply_columns()
        self._populate()

        iid = None
        if keep_position and old_index is not None:
            iid = self._select_row_at(old_index)
        if iid is None:
            iid = self._restore_selection(selected)
        if iid is None and self._records:
            iid = self._select_row_at(0)
        if not self._records:
            self._handle_select()

        # Keep the same scroll offset as before the rebuild.
        self.tree.yview_moveto(old_yview)
        if iid is not None and not keep_position:
            # Selection follows a record that may have moved; keep it visible.
            self.tree.see(iid)

    def _apply_columns(self) -> None:
        """Configure headings, widths and sort indicators."""
        for column_id, spec in zip(self._column_ids, self._columns):
            title = spec.title
            if column_id == self._sort_column_id:
                title += " " + (
                    self._SORT_DESC if self._sort_descending else self._SORT_ASC
                )

            self.tree.heading(
                column_id,
                text=title,
                anchor="w",
                command=lambda cid=column_id: self._on_heading_click(cid),
            )

            minwidth = 60
            self.tree.column(
                column_id,
                width=spec.width,
                minwidth=minwidth,
                stretch=False,
                anchor="w",
            )


    def _populate(self) -> None:
        """Insert records using stable iids and formatted column values."""
        self._iid_to_record.clear()

        for iid in self.tree.get_children(""):
            self.tree.delete(iid)

        for record in self._records:
            iid = self._record_iid(record)
            self._iid_to_record[iid] = record
            values = tuple(
                format_cell_value(record, spec.key)
                for spec in self._columns
            )
            self.tree.insert(
                "",
                "end",
                iid=iid,
                tags=self._tags_for(record),
                values=values,
            )
        
        self._fit_columns_to_content()


    def _fit_columns_to_content(self) -> None:
        """Set column widths from the longest displayed value.

        Widths are capped so one very long message cannot push all other
        columns off-screen; the details panel still shows the complete text.
        """
        for column_id, spec in zip(self._column_ids, self._columns):
            longest = spec.title
            for record in self._source_records:
                text = format_cell_value(record, spec.key)
                if len(text) > len(longest):
                    longest = text

            width = self._cell_font.measure(longest) + 28
            max_width = 720 if spec.role == ROLE_MESSAGE else 520
            width = max(80, min(width, max_width))
            minwidth = 60
            self.tree.column(column_id, width=width, minwidth=minwidth,
                             stretch=False)

        self._sync_search_widths()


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
        self._fit_columns_to_content()

    def set_data(self, records: List[Record], columns: List[ColumnSpec]) -> None:
        """Replace data and reset sorting when a new file is loaded."""
        self._source_records = list(records)
        self._records = list(records)
        self._columns = list(columns)
        self._column_ids = [
            "col_%d" % index for index in range(len(self._columns))
        ]
        self._level_key = self._find_role_key(ROLE_LEVEL)
        self._queries = {}

        # A new file must start in its original order and without search.
        self._sort_column_id = None
        self._sort_descending = False

        self._rebuild_record_iids()
        self.search_bar.set_columns(self._columns)
        self.tree.configure(columns=self._column_ids)
        self._rebuild_view(keep_selection=False)


    def _rebuild_record_iids(self) -> None:
        """Give every source record a stable Treeview iid."""
        self._iid_by_record_id = {
            id(record): str(index)
            for index, record in enumerate(self._source_records)
        }

    def _record_iid(self, record: Record) -> str:
        """Return the stable iid for a record."""
        iid = self._iid_by_record_id.get(id(record))
        if iid is None:
            iid = str(len(self._iid_by_record_id))
            self._iid_by_record_id[id(record)] = iid
        return iid

    def _selected_record(self) -> Optional[Record]:
        """Return the record behind the current selection."""
        selection = self.tree.selection()
        return self._iid_to_record.get(selection[0]) if selection else None

    def _copy_selected_record(self, _event=None) -> str:
        """Copy the selected record as formatted JSON."""
        record = self._selected_record()
        if record is not None:
            self.clipboard_clear()
            self.clipboard_append(format_record(record))
        return "break"

    def _capture_view_state(self):
        """Return the selected record, its row index and the viewport top."""
        selection = self.tree.selection()
        yview_top = self.tree.yview()[0]
        if not selection:
            return None, None, yview_top

        iid = selection[0]
        record = self._iid_to_record.get(iid)
        children = self.tree.get_children("")
        try:
            index = children.index(iid)
        except ValueError:
            index = None
        return record, index, yview_top

    def _select_row_at(self, index: int) -> Optional[str]:
        """Select the row at the given index and return its iid."""
        children = self.tree.get_children("")
        if not children:
            return None
        index = max(0, min(index, len(children) - 1))
        iid = children[index]
        self.tree.selection_set(iid)
        self.tree.focus(iid)
        return iid

    def _restore_selection(self, record: Optional[Record]) -> Optional[str]:
        """Select the same record again and return its new iid."""
        if record is None:
            return None
        for iid, candidate in self._iid_to_record.items():
            if candidate is record:
                self.tree.selection_set(iid)
                self.tree.focus(iid)
                return iid
        return None

    def _on_heading_click(self, column_id: str) -> None:
        """Sort by a clicked column; second click toggles the direction."""
        if column_id not in self._column_ids:
            return

        if self._sort_column_id == column_id:
            self._sort_descending = not self._sort_descending
        else:
            self._sort_column_id = column_id
            self._sort_descending = False

        self._rebuild_view(keep_selection=True, keep_position=True)

    def _clear_initial_selection(self):
        # Замените self._tree на реальное имя атрибута (например, self.tree или self._treeview)
        if self.tree.selection():
            self.tree.selection_remove(self.tree.selection())
        self.tree.focus("")

    def _get_level_col_id(self) -> Optional[str]:
        """Возвращает ID столбца Level."""
        for index, col in enumerate(self._columns):
            # Проверяем все возможные имена полей в ColumnSpec и текст заголовка в Treeview
            col_id = self._column_ids[index]
            heading_text = str(self.tree.heading(col_id, "text")).strip().lower()
            col_key = str(getattr(col, "key", "")).strip().lower()
            
            if (self._level_key and col_key == str(self._level_key).lower()) or heading_text == "level":
                return col_id
        return None


    def on_find_next(self, event=None):
        self._jump_to_same_level(step=1)
        return "break"

    def on_find_prev(self, event=None):
        self._jump_to_same_level(step=-1)
        return "break"

    def _jump_to_same_level(self, step: int = 1) -> bool:
        """Переключает выделение на следующую/предыдущую строку с таким же Level, как у текущей."""
        col_id = self._get_level_col_id()
        if not col_id:
            return False

        items = self.tree.get_children("")
        selected = self.tree.selection()

        if not items:
            return False

        # Проверяем, что есть хотя бы одна выделенная строка и берем её ID через [0]
        if not selected or selected[0] not in items:
            first_iid = items[0]
            self.tree.selection_set(first_iid)
            self.tree.focus(first_iid)
            self.tree.see(first_iid)
            return True

        current_iid = selected[0]
        # Берем значение Level именно из текущей выделенной строки
        target_level = str(self.tree.set(current_iid, col_id)).strip().lower()
        start_index = items.index(current_iid)
        total = len(items)

        # Ищем по кругу следующую строку с точно таким же Level
        for offset in range(1, total + 1):
            idx = (start_index + offset * step) % total
            iid = items[idx]
            cell_level = str(self.tree.set(iid, col_id)).strip().lower()

            if cell_level == target_level:
                self.tree.selection_set(iid)
                self.tree.focus(iid)
                self.tree.see(iid)
                return True

        return False


    def select_next_by_column(self, col_id: str, query: str, step: int = 1) -> bool:
        """
        Переключает выделение на следующую (step=1) или предыдущую (step=-1) строку,
        где значение в столбце col_id содержит текст query.
        """
        items = self.tree.get_children("")
        if not items or not query:
            return False

        query_lower = query.lower()
        selected = self.tree.selection()

        # Определяем, с какого индекса начинать поиск
        if selected and selected[0] in items:
            start_index = items.index(selected[0])
        else:
            start_index = -1 if step > 0 else 0

        total = len(items)
        # Проходим по всем строкам по кругу начиная со следующей
        for offset in range(1, total + 1):
            idx = (start_index + offset * step) % total
            iid = items[idx]
            
            # Получаем текст из нужного столбца (например, "col_0")
            cell_text = str(self.tree.set(iid, col_id)).lower()
            
            if query_lower in cell_text:
                self.tree.selection_set(iid)  # Выделяем найденную строку
                self.tree.focus(iid)          # Переводим на неё фокус
                self.tree.see(iid)            # Прокручиваем таблицу до этой строки
                return True

        return False
