"""Application menu bar (File / View / Help) for the GUI prototype."""
import tkinter as tk
from typing import Callable

from .theme import Palette, Fonts, ui_font


class MenuBar:
    """Builds and installs a dark-themed menu bar on the root window."""

    def __init__(
        self,
        root,
        on_open_file: Callable[[], None],
        on_reset_layout: Callable[[], None],
        on_about: Callable[[], None],
        on_exit: Callable[[], None],
    ):
        """Create the File / View / Help menus and attach them to the window."""
        self._root = root
        self._menu_style = dict(
            tearoff=0,
            bg=Palette.PANEL,
            fg=Palette.TEXT,
            activebackground=Palette.ACCENT,
            activeforeground="#FFFFFF",
            bd=0,
            font=ui_font(Fonts.SIZE_SMALL),
        )
        self.menubar = tk.Menu(root, **self._menu_style)

        # File menu: open a log file or exit the application.
        file_menu = tk.Menu(self.menubar, **self._menu_style)
        file_menu.add_command(label="Open File\u2026", command=on_open_file)
        file_menu.add_separator()
        file_menu.add_command(label="Exit", command=on_exit)
        self.menubar.add_cascade(label="File", menu=file_menu)

        # View menu: restore the default table column widths.
        view_menu = tk.Menu(self.menubar, **self._menu_style)
        view_menu.add_command(label="Reset Layout", command=on_reset_layout)
        self.menubar.add_cascade(label="View", menu=view_menu)

        # Help menu: about dialog.
        help_menu = tk.Menu(self.menubar, **self._menu_style)
        help_menu.add_command(label="About LogAnalyzer", command=on_about)
        self.menubar.add_cascade(label="Help", menu=help_menu)

        root.configure(menu=self.menubar)
