# LogAnalyzer

LogAnalyzer is a local Python application for reading, viewing, filtering and
analysing structured JSON log files (JSONL). The project targets **Python 3.8**
and uses **only the standard library**.

## Status

Implemented:

- Layered package (Models / Data Access / Core / Application / Presentation).
- **JSONL reader** (`data_access/jsonl_reader.py`) and **JSON parser** (`core/parser.py`).
- Basic **statistics**: record count per log level (`core/statistics.py`).
- **Dark-theme Tkinter GUI** that loads `examples/sample.jsonl` by default and can
  open other JSONL files via **Open File**.

Not implemented yet: filtering, searching, sorting, advanced analytics,
live-tail and export.

## Running the GUI

Requirements: Python 3.8+ with Tkinter and a graphical session.
Tkinter is a system package, not a pip dependency:

- Debian / Ubuntu / **Astra Linux** (Debian-based): `sudo apt install python3-tk`
- Arch / **Manjaro**: `sudo pacman -S tk`

From the `src` directory:

```bash
cd src
python -m loganalyzer
```

By default the application loads `examples/sample.jsonl`; use the **Open File**
button to load another JSONL file.

A window titled **LogAnalyzer** opens. See [`docs/gui/README.md`](docs/gui/README.md)
for a full description of the interface.

## Documentation

- [`docs/Architecture.md`](docs/Architecture.md) — project structure.
- [`docs/ComponentDiagram.md`](docs/ComponentDiagram.md) — component diagram.
- [`docs/Description_of_features.md`](docs/Description_of_features.md) — feature list.
- [`docs/gui/README.md`](docs/gui/README.md) — GUI interface description.
