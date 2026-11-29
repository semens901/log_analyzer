"""GUI bootstrap: creates the Tk root and launches the main window.

The GUI only displays data passed in from the Application layer; it does not
read files and contains no business logic.
"""
import os
import sys
import tkinter as tk
from pathlib import Path
from typing import Callable, Dict, List, Optional

from loganalyzer.models.column_spec import ColumnSpec
from loganalyzer.models.load_result import LoadResult

from .main_window import MainWindow
from .theme import configure_theme

WINDOW_WIDTH = 1200
WINDOW_HEIGHT = 760
MIN_WIDTH = 940
MIN_HEIGHT = 600

LoadFileCallback = Callable[[str], object]


def _find_tcl_library(name: str, script: str) -> Optional[Path]:
    """Find system Tcl/Tk scripts when the Python build path is unavailable."""
    candidates = [
        Path(sys.prefix) / "lib" / name,
        Path(sys.base_prefix) / "lib" / name,
        Path("/usr/lib") / name,
        Path("/usr/share/tcltk") / name,
        Path("/usr/local/lib") / name,
    ]
    for parent in (Path("/usr/lib"), Path("/usr/local/lib")):
        candidates.extend(parent.glob("*/" + name))

    for candidate in candidates:
        if (candidate / script).is_file():
            return candidate
    return None


def _configure_tcl_libraries() -> None:
    """Use installed Tcl/Tk scripts if this Python build's paths are missing."""
    for variable, name, script in (
        ("TCL_LIBRARY", "tcl%s" % tk.TclVersion, "init.tcl"),
        ("TK_LIBRARY", "tk%s" % tk.TkVersion, "tk.tcl"),
    ):
        configured = os.environ.get(variable)
        if configured and (Path(configured) / script).is_file():
            continue
        library = _find_tcl_library(name, script)
        if library is not None:
            os.environ[variable] = str(library)


def _center(root: tk.Tk, width: int, height: int) -> None:
    """Position the main window in the upper-middle area of the screen."""
    screen_w = root.winfo_screenwidth()
    screen_h = root.winfo_screenheight()
    x = max(0, (screen_w - width) // 2)
    y = max(0, (screen_h - height) // 3)
    root.geometry("%dx%d+%d+%d" % (width, height, x, y))


def launch(
    load_result: LoadResult,
    summary: Dict[str, int],
    columns: List[ColumnSpec],
    load_file_callback: Optional[LoadFileCallback] = None,
) -> None:
    """Create the root window and start the Tk event loop."""
    _configure_tcl_libraries()
    root = tk.Tk()
    root.title("LogAnalyzer")
    root.minsize(MIN_WIDTH, MIN_HEIGHT)
    configure_theme(root)
    _center(root, WINDOW_WIDTH, WINDOW_HEIGHT)
    # The GUI receives already loaded data; it does not read files itself.
    window = MainWindow(
        root, load_result, summary, columns,
        load_file_callback=load_file_callback,
    )
    window.pack(fill="both", expand=True)
    root.mainloop()
