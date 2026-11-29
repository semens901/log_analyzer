"""Main window that wires all GUI sections together."""
from tkinter import filedialog, messagebox, ttk
from typing import Callable, Dict, List, Optional

from loganalyzer.models.column_spec import ColumnSpec
from loganalyzer.models.load_result import LoadResult

from .detail_panel import RecordDetailPanel
from .log_table import LogTable
from .menu_bar import MenuBar
from .status_bar import StatusBar
from .summary_panel import SummaryPanel
from .top_bar import TopBar

LoadFileCallback = Callable[[str], object]


class MainWindow(ttk.Frame):
    """Assembles the header, summary, log table, details and status bar."""

    def __init__(
        self,
        master,
        load_result: LoadResult,
        summary: Dict[str, int],
        columns: List[ColumnSpec],
        load_file_callback: Optional[LoadFileCallback] = None,
    ):
        """Build the window, wire selection to the details panel and show data."""
        super().__init__(master)
        self._load_result = load_result
        self._summary = summary
        self._columns = columns
        self._load_file_callback = load_file_callback
        self._menu = None
        self._build_menu()
        self._build_layout()
        self.log_table.set_on_select(self.detail_panel.show_record)
        self.log_table.select_first()
        self._update_status()

    def _build_menu(self) -> None:
        """Create and install the application menu bar on the toplevel window."""
        root = self.winfo_toplevel()
        self._menu = MenuBar(
            root,
            on_open_file=self._on_open_file,
            on_reset_layout=self._on_reset_layout,
            on_about=self._on_about,
            on_exit=self._on_exit,
        )

    def _build_layout(self) -> None:
        """Create top bar, summary, table, details and status bar with grid weights."""
        self.columnconfigure(0, weight=1)
        self.rowconfigure(4, weight=1)

        records = self._load_result.records
        file_name = self._load_result.file_name or "(no file)"
        file_path = self._load_result.file_path

        self.top_bar = TopBar(self, file_name=file_name, file_path=file_path,
                              on_open_file=self._on_open_file)
        self.top_bar.grid(row=0, column=0, sticky="ew")
        self._add_separator(1)

        self.summary_panel = SummaryPanel(self, self._summary)
        self.summary_panel.grid(row=2, column=0, sticky="ew")
        self._add_separator(3)

        main_area = ttk.Frame(self, style="TFrame")
        main_area.grid(row=4, column=0, sticky="nsew")
        main_area.columnconfigure(0, weight=1)
        # Table gets most space; details keep a guaranteed minimum height.
        main_area.rowconfigure(0, weight=4)
        main_area.rowconfigure(2, weight=2, minsize=185)

        self.log_table = LogTable(main_area, records, self._columns)
        self.log_table.grid(row=0, column=0, sticky="nsew")
        
        ttk.Separator(main_area, orient="horizontal").grid(row=1, column=0, sticky="ew")
        self.detail_panel = RecordDetailPanel(main_area)
        self.detail_panel.set_role_keys(self._role_keys())
        self.detail_panel.grid(row=2, column=0, sticky="nsew")

        self._add_separator(5)
        self.status_bar = StatusBar(self, file_name=file_name,
                                    record_count=len(records), view_mode="Structured view")
        self.status_bar.grid(row=6, column=0, sticky="ew")

    def _add_separator(self, row: int) -> None:
        """Add a horizontal separator line at the given grid row."""
        ttk.Separator(self, orient="horizontal").grid(row=row, column=0, sticky="ew")

    def _role_keys(self) -> Dict[str, str]:
        """Map semantic roles to the actual record keys of the current schema."""
        return {spec.role: spec.key for spec in self._columns if spec.role}

    def _update_status(self) -> None:
        """Show the loaded record count and the number of skipped bad lines."""
        count = self._load_result.record_count
        errors = self._load_result.error_count
        if errors:
            self.status_bar.set_status("Loaded %d records (%d malformed lines skipped)" % (count, errors))
        else:
            self.status_bar.set_status("Loaded %d records" % count)

    def _apply_data(self, data) -> None:
        """Refresh every section after a new file has been loaded."""
        load_result, summary, columns = data
        self._load_result = load_result
        self._summary = summary
        self._columns = columns
        self.top_bar.set_file(load_result.file_name or "(no file)", load_result.file_path)
        self.summary_panel.set_summary(summary)
        self.log_table.set_data(load_result.records, columns)
        self.detail_panel.set_role_keys(self._role_keys())
        self.status_bar.set_file_name(load_result.file_name or "(no file)")
        self.status_bar.set_record_count(load_result.record_count)
        self.log_table.select_first()
        self.detail_panel.show_record(load_result.records[0] if load_result.records else None)
        self._update_status()

    def _on_open_file(self) -> None:
        """Pick a JSONL file via a dialog and reload the view with its data."""
        path = filedialog.askopenfilename(
            title="Open JSONL log",
            filetypes=[("JSONL / JSON logs", "*.jsonl *.json"), ("All files", "*.*")],
        )
        if not path:
            return
        if self._load_file_callback is None:
            messagebox.showinfo("Open File", "File loading is not available.")
            return
        # The Application layer supplies the loader; the GUI stays file-agnostic.
        try:
            data = self._load_file_callback(path)
        except Exception as exc:  # defensive UI handling
            messagebox.showerror("Open File", "Failed to load file:\n%s" % exc)
            return
        self._apply_data(data)

    def _on_reset_layout(self) -> None:
        """Restore default column widths and re-select the first record."""
        self.log_table.reset_columns()
        self.log_table.select_first()
        self.status_bar.set_status("Layout reset")

    def _on_about(self) -> None:
        """Show the About dialog."""
        messagebox.showinfo(
            "About LogAnalyzer",
            "LogAnalyzer \u2014 structured JSON log viewer\n"
            "Reads JSONL files (JSON Lines).\n\n"
            "The default view loads examples/sample.jsonl.",
        )

    def _on_exit(self) -> None:
        """Close the application window."""
        self.winfo_toplevel().destroy()
