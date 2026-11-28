# LogAnalyzer — GUI (Tkinter) interface description

This folder documents the graphical interface of LogAnalyzer. The GUI loads and
displays real JSONL data: by default `examples/sample.jsonl`, and any other file
chosen via **Open File**.

## 1. Overview

- Toolkit: standard-library **Tkinter / ttk** (no third-party libraries).
- Style: **fully dark theme** inspired by modern developer IDEs (VS Code-like).
- Target: Python 3.8, runs on Linux.
- Purpose: establish the look and layout of a structured-JSON log viewer that
  can later be wired to real core components.

## 2. How to run

Requirements: Python 3.8+ with Tkinter and a graphical session.
Tkinter is a system package, not a pip dependency:

- Debian / Ubuntu / **Astra Linux** (Debian-based): `sudo apt install python3-tk`
- Arch / **Manjaro**: `sudo pacman -S tk`

```bash
cd src
python -m loganalyzer
```

By default the application loads `examples/sample.jsonl`. Use **Open File** to
load another JSONL file. If the GUI toolkit is unavailable, the entry point
prints a short diagnostic message instead of a traceback.

## 3. Module layout (`src/loganalyzer/presentation/gui/`)

| File | Responsibility |
|---|---|
| `app.py` | GUI launch: creates the root window and starts the event loop with the data it is given. |
| `main_window.py` | `MainWindow` — assembles all sections and wires table selection to the details panel. |
| `theme.py` | Centralised palette, fonts and ttk style configuration (styling separated from widgets). |
| `demo_data.py` | Legacy synthetic demo data (no longer used; kept for reference). |
| `json_highlighter.py` | Display-only pretty-print + syntax colouring of a record in a `tk.Text`. |
| `menu_bar.py` | File / View / Help menu bar (dark-themed). |
| `top_bar.py` | Header: logo, title, subtitle, demo file info, **Open File** button. |
| `summary_panel.py` | Compact counters: Total, DEBUG, INFO, WARNING, ERROR, CRITICAL. |
| `log_table.py` | `ttk.Treeview` whose columns are built from the detected `ColumnSpec` list; per-level row colours. |
| `value_format.py` | One-line cell formatting: missing → `None`, nested values → compact JSON, long text truncated. |
| `detail_panel.py` | Selected record metadata + highlighted JSON view. |
| `status_bar.py` | Bottom status line: status, file name, record count, view mode. |

All widgets are composed as small classes; none of them contains business logic.

Related non-GUI modules used by the table: `core/schema.py` (column detection),
`models/column_spec.py` (`ColumnSpec`), `utils/level_utils.py` (level normalisation).

## 4. Window layout

```
+--------------------------------------------------------------+
| File   View   Help                                    (menu)  |
+--------------------------------------------------------------+
| [LA] LogAnalyzer            sample.jsonl      [ Open File ]   |
|      Structured JSON Lo...  ~/logs/sample.jsonl              |
+--------------------------------------------------------------+
| ● Total 20  ● DEBUG 5  ● INFO 8  ● WARNING 3  ● ERROR 3 ...   |
+--------------------------------------------------------------+
| Time | Level | Logger | Message              (ttk.Treeview)   |
| ...scrollable log table...                                    |
|--------------------------------------------------------------|  <- separator
| Record Details                                   [ERROR]      |
| Time: ...  Logger: ...                                        |
| message text                                                  |
| { highlighted JSON (monospace, read-only) }                   |
+--------------------------------------------------------------+
| ● Ready            sample.jsonl | 20 records | Structured view|
+--------------------------------------------------------------+
```

- The **log table** receives the majority of vertical space (grid weight 4).
- The **details panel** keeps a guaranteed minimum height (grid weight 2, min 185 px)
  so it never disappears on small resizes.
- The window is resizable (default 1200x760, minimum 940x600) and all sections
  stretch with the window without overlapping.

## 5. Visual style (palette)

| Role | Colour |
|---|---|
| Main background | `#1E1E1E` |
| Panels | `#252526` |
| Extra surfaces | `#2D2D30` |
| Borders / separators | `#3E3E42` |
| Primary text | `#D4D4D4` |
| Secondary text | `#858585` |
| Accent | `#007ACC` |
| Selection | `#094771` |

Log-level accents: DEBUG grey `#8B949E`, INFO blue `#79B8FF`,
WARNING amber `#E3B341`, ERROR salmon `#F48771`, CRITICAL red `#E5534B`.
JSON syntax colours: keys `#9CDCFE`, strings `#CE9178`, numbers `#B5CEA8`,
literals `#569CD6`, punctuation `#808080`.

## 6. Data

- The default file `examples/sample.jsonl` contains ~1000 synthetic JSONL records
  plus a few intentionally malformed lines (to exercise error handling).
- Records mimic structured JSON logs: `timestamp`, `level`, `logger`, `message`,
  and optional `thread`, `context` (nested object) and `tags` (array).
- Columns are inferred from record contents: semantic roles (Time/Level/Logger/
  Message) are found via aliases (`@timestamp`/`severity`/`service`/`msg`, ...);
  up to four extra keys are chosen by frequency/cardinality score (max 8 columns).
- If a record lacks a column key, the cell shows `None`. Nested objects/arrays are
  rendered as compact JSON in a single cell (full JSON is in the details panel).
- Loaded records populate the table; malformed lines are skipped and reported in
  the status bar. Level counters are computed from the loaded records.

## 7. Behaviour and current limitations

- On start the app loads `examples/sample.jsonl` automatically.
- **Open File** (button and File menu) opens a file dialog and reloads the chosen
  JSONL file. On each load the column set is re-detected; the table, counters,
  file name and status are refreshed.
- **View → Reset Layout** restores default column widths and re-selects the first
  record.
- **Help → About** shows a real informational dialog; **File → Exit** closes.
- Not implemented yet: filtering, searching, row sorting (temporarily disabled in
  the dynamic table), advanced analytics, live-tail, export. Selecting a row shows
  that record's JSON.

## 8. Tkinter observations / limitations

- `ttk.Treeview` colouring applies to a **whole row**, not individual cells, so
  log levels are highlighted by colouring each row via tags (CRITICAL is bold).
- Full dark theming relies on the built-in `clam` ttk theme; the native menu bar
  may still receive some window-manager styling depending on the desktop.
- A draggable splitter between table and details would require `ttk.Panedwindow`
  fiddling; instead a fixed grid with weights + minimum height guarantees that
  the details panel stays visible on resize.
- JSON syntax colouring is done with regular-expression tags on a `tk.Text`
  widget (display only). `json.dumps` is used only to pretty-print already
  prepared dictionaries — this is not file parsing.
- The default fonts assume `DejaVu Sans` / `DejaVu Sans Mono` (common on Linux);
  Tk falls back to available fonts otherwise.

## 9. Data flow

- The **Application** layer (`application.py`) loads the file via
  `data_access/jsonl_reader.py`, parses lines with `core/parser.py`, detects table
  columns with `core/schema.py`, computes counters with `core/statistics.py`, and
  passes the result to the GUI.
- The GUI (`presentation/gui`) only displays the data it receives and never reads
  files itself. Widgets expose small update methods (`set_data`, `set_summary`,
  `set_record_count`, `set_file_name`) used when a new file is loaded.
