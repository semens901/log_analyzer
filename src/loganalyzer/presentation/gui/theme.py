"""Centralised dark theme (palette, fonts and ttk styling) for the GUI.

Keeping every colour and style definition in one place keeps the individual
widget modules free of hard-coded values and makes the look of the application
easy to adjust later.
"""
import tkinter as tk
from tkinter import ttk
from typing import Dict, Tuple


class Palette:
    """Dark colour palette inspired by modern developer IDEs (e.g. VS Code)."""

    # Surfaces
    BG = "#1E1E1E"
    PANEL = "#252526"
    SURFACE = "#2D2D30"
    SURFACE_ALT = "#333337"
    BORDER = "#3E3E42"

    # Text
    TEXT = "#D4D4D4"
    TEXT_MUTED = "#858585"

    # Accent / selection
    ACCENT = "#007ACC"
    ACCENT_HOVER = "#1177BB"
    ACCENT_PRESSED = "#0062A3"
    SELECTION = "#094771"

    # Log level accents
    LEVEL_DEBUG = "#8B949E"
    LEVEL_INFO = "#79B8FF"
    LEVEL_WARNING = "#E3B341"
    LEVEL_ERROR = "#F48771"
    LEVEL_CRITICAL = "#E5534B"

    # JSON syntax colours
    JSON_KEY = "#9CDCFE"
    JSON_STRING = "#CE9178"
    JSON_NUMBER = "#B5CEA8"
    JSON_LITERAL = "#569CD6"
    JSON_PUNCT = "#808080"


class Fonts:
    """Shared font definitions (family + sizes)."""

    FAMILY_UI = "DejaVu Sans"
    FAMILY_MONO = "DejaVu Sans Mono"
    SIZE_BASE = 10
    SIZE_SMALL = 9
    SIZE_MEDIUM = 11
    SIZE_TITLE = 15


# Map uppercased log level names to their accent colours.
LEVEL_COLORS: Dict[str, str] = {
    "DEBUG": Palette.LEVEL_DEBUG,
    "INFO": Palette.LEVEL_INFO,
    "WARNING": Palette.LEVEL_WARNING,
    "ERROR": Palette.LEVEL_ERROR,
    "CRITICAL": Palette.LEVEL_CRITICAL,
}


def level_color(level: str) -> str:
    """Return the accent colour associated with a log level."""
    return LEVEL_COLORS.get(str(level).upper(), Palette.TEXT)


def ui_font(size: int = Fonts.SIZE_BASE, bold: bool = False) -> Tuple[str, int, str]:
    """Build a UI font tuple."""
    return (Fonts.FAMILY_UI, size, "bold") if bold else (Fonts.FAMILY_UI, size)


def mono_font(size: int = Fonts.SIZE_BASE, bold: bool = False) -> Tuple[str, int, str]:
    """Build a monospaced font tuple (for JSON / log text)."""
    return (Fonts.FAMILY_MONO, size, "bold") if bold else (Fonts.FAMILY_MONO, size)


def configure_theme(root: tk.Tk) -> None:
    """Apply the dark palette to the Tk root and all ttk widgets in use."""
    style = ttk.Style(root)
    try:
        style.theme_use("clam")
    except tk.TclError:
        # Fall back to the default theme if 'clam' is unavailable.
        pass

    root.configure(background=Palette.BG)
    base_font = ui_font()
    small_font = ui_font(Fonts.SIZE_SMALL)

    # --- Generic defaults -------------------------------------------------
    style.configure(
        ".",
        background=Palette.BG,
        foreground=Palette.TEXT,
        fieldbackground=Palette.SURFACE,
        bordercolor=Palette.BORDER,
        darkcolor=Palette.BG,
        lightcolor=Palette.BG,
        troughcolor=Palette.BG,
        font=base_font,
    )

    # --- Frames / labels --------------------------------------------------
    style.configure("TFrame", background=Palette.BG)
    style.configure("Panel.TFrame", background=Palette.PANEL)
    style.configure("Surface.TFrame", background=Palette.SURFACE)

    style.configure("TLabel", background=Palette.BG, foreground=Palette.TEXT, font=base_font)
    style.configure("Panel.TLabel", background=Palette.PANEL, foreground=Palette.TEXT, font=base_font)
    style.configure("Muted.TLabel", background=Palette.PANEL, foreground=Palette.TEXT_MUTED, font=small_font)
    style.configure("Title.TLabel", background=Palette.BG, foreground=Palette.TEXT, font=ui_font(Fonts.SIZE_TITLE, bold=True))
    style.configure("Subtitle.TLabel", background=Palette.BG, foreground=Palette.TEXT_MUTED, font=small_font)
    style.configure("Section.TLabel", background=Palette.PANEL, foreground=Palette.TEXT_MUTED, font=ui_font(Fonts.SIZE_SMALL, bold=True))
    style.configure("StatName.TLabel", background=Palette.PANEL, foreground=Palette.TEXT_MUTED, font=small_font)
    style.configure("StatValue.TLabel", background=Palette.PANEL, foreground=Palette.TEXT, font=ui_font(Fonts.SIZE_MEDIUM, bold=True))
    style.configure("Status.TLabel", background=Palette.SURFACE, foreground=Palette.TEXT_MUTED, font=small_font)
    style.configure("StatusAccent.TLabel", background=Palette.SURFACE, foreground=Palette.ACCENT, font=small_font)

    # --- Buttons ----------------------------------------------------------
    style.configure(
        "TButton",
        background=Palette.SURFACE,
        foreground=Palette.TEXT,
        bordercolor=Palette.BORDER,
        focuscolor=Palette.ACCENT,
        font=base_font,
        padding=(10, 4),
        relief="flat",
    )
    style.map(
        "TButton",
        background=[("pressed", Palette.SURFACE_ALT), ("active", Palette.SURFACE_ALT)],
        foreground=[("disabled", Palette.TEXT_MUTED)],
    )
    style.configure(
        "Accent.TButton",
        background=Palette.ACCENT,
        foreground="#FFFFFF",
        bordercolor=Palette.ACCENT,
        focuscolor=Palette.ACCENT,
        font=base_font,
        padding=(12, 5),
        relief="flat",
    )
    style.map(
        "Accent.TButton",
        background=[("pressed", Palette.ACCENT_PRESSED), ("active", Palette.ACCENT_HOVER)],
        foreground=[("disabled", Palette.TEXT_MUTED)],
    )

    # --- Separators -------------------------------------------------------
    style.configure("TSeparator", background=Palette.BORDER)

    # --- Scrollbars -------------------------------------------------------
    for orient in ("Vertical", "Horizontal"):
        style.configure(
            "%s.TScrollbar" % orient,
            background=Palette.SURFACE,
            troughcolor=Palette.BG,
            bordercolor=Palette.BG,
            arrowcolor=Palette.TEXT_MUTED,
            relief="flat",
        )
        style.map("%s.TScrollbar" % orient, background=[("active", Palette.SURFACE_ALT)])

    # --- Treeview ---------------------------------------------------------
    style.configure(
        "Treeview",
        background=Palette.BG,
        fieldbackground=Palette.BG,
        foreground=Palette.TEXT,
        bordercolor=Palette.BORDER,
        rowheight=25,
        font=base_font,
        borderwidth=0,
    )
    style.map(
        "Treeview",
        background=[("selected", Palette.SELECTION)],
        foreground=[("selected", "#FFFFFF")],
    )
    style.configure(
        "Treeview.Heading",
        background=Palette.SURFACE,
        foreground=Palette.TEXT_MUTED,
        bordercolor=Palette.BORDER,
        relief="flat",
        font=ui_font(Fonts.SIZE_SMALL, bold=True),
        padding=(8, 6),
    )
    style.map("Treeview.Heading", background=[("active", Palette.SURFACE_ALT)])

    # --- Search entries above the table -----------------------------------
    style.configure(
        "Search.TEntry",
        fieldbackground=Palette.SURFACE,
        foreground=Palette.TEXT,
        bordercolor=Palette.BORDER,
        padding=(4, 2),
    )
    style.map("Search.TEntry", bordercolor=[("focus", Palette.ACCENT)])

    # Remove the focus ring rectangle drawn inside the tree area.
    style.layout("Treeview", [("Treeview.treearea", {"sticky": "nswe"})])
