```mermaid
%%{init: {"flowchart": {"nodeSpacing": 30, "rankSpacing": 55}} }%%
flowchart TB
    User(["User"])

    subgraph Entry["Entry point"]
        Main["__main__.py<br/>start application"]
    end

    subgraph Application["Application Layer"]
        App["application.py<br/>load data, launch GUI"]
    end

    subgraph DataAccess["Data Access Layer"]
        Reader["jsonl_reader.py<br/>stream raw lines"]
    end

    subgraph Core["Core Layer"]
        Parser["parser.py<br/>parse JSON lines"]
        Schema["schema.py<br/>detect table columns"]
        Stats["statistics.py<br/>count records by level"]
    end

    subgraph Models["Models"]
        PResult["ParsingResult<br/>per-line parse outcome"]
        LResult["LoadResult<br/>parsed records + errors"]
        Columns["ColumnSpec<br/>table column description"]
    end

    subgraph Presentation["Presentation Layer (Tkinter)"]
        Launch["gui/app.py<br/>create window, event loop"]
        Window["main_window.py<br/>assemble GUI sections"]
        TopBar["top_bar.py<br/>file info, Open button"]
        Summary["summary_panel.py<br/>level counters strip"]
        Table["log_table.py<br/>dynamic columns table"]
        Details["detail_panel.py<br/>record metadata and JSON"]
        Status["status_bar.py<br/>file and record status"]
        Menu["menu_bar.py<br/>File, View, Help menus"]
        Highlighter["json_highlighter.py<br/>pretty JSON, colouring"]
        Format["value_format.py<br/>format table cells"]
        Theme["theme.py<br/>dark palette and fonts"]
    end

    subgraph Utils["Utils"]
        LevelUtils["level_utils.py<br/>normalise log levels"]
    end

    subgraph Reserved["Reserved / not implemented"]
        Filter["filter_engine.py<br/>filtering (not implemented)"]
        Sorter["sorter.py<br/>row sorting (not wired)"]
        Config["config.py<br/>configuration (reserved)"]
        DateTime["datetime_utils.py<br/>time helpers (reserved)"]
        Terminal["terminal.py<br/>CLI output (reserved)"]
        Formatter["formatter.py<br/>text output (reserved)"]
        LogEntry["log_entry.py<br/>record model (reserved)"]
        ReadResult["read_result.py<br/>read model (reserved)"]
        Demo["demo_data.py<br/>legacy demo data"]
    end

    User --> Main
    Main --> App

    App --> Reader
    App --> Parser
    App --> Schema
    App --> Stats
    App --> LResult
    App --> Launch

    Parser --> PResult
    Schema --> Columns
    Stats --> LevelUtils

    Launch --> Window
    Window --> TopBar
    Window --> Summary
    Window --> Table
    Window --> Details
    Window --> Status
    Window --> Menu
    Window --> LResult
    Window --> Columns
    Details --> Highlighter
    Details --> Columns
    Table --> Columns
    Table --> Format
    Table --> LevelUtils

    TopBar & Summary & Table & Details & Status & Menu & Window & Highlighter & Format --> Theme

    classDef reserved fill:#2b2b2b,stroke:#555,stroke-dasharray:4 3,color:#888
    class Filter,Sorter,Config,DateTime,Terminal,Formatter,LogEntry,ReadResult,Demo reserved
```

## Notes

- Each node shows the module name and a short purpose (2–8 words); node spacing
  is increased so labels stay readable and do not overlap.
- Solid arrows are runtime / import dependencies. The diagram reflects the code in
  the `src/loganalyzer/` package as implemented.
- **Application** (`application.py`) is the composition root: it reads the file via
  Data Access, parses lines with Core, detects table columns (`core/schema.py`),
  builds `LoadResult` / `ColumnSpec`, computes counters and passes data to
  Presentation.
- **Presentation** depends on **Models**, shared **Utils** and its own widgets. It has
  **no dependency on Core or Data Access**: the GUI never reads or parses files.
- **Core** does not depend on Presentation; it uses **Models** and shared **Utils**
  (level normalisation, timestamps).
- Reserved modules (dashed) are not wired into the application yet: filtering/
  searching (`filter_engine.py`), row sorting (`sorter.py`, temporarily disabled),
  configuration, datetime helpers, terminal UI, formatter and legacy models.
- `gui/demo_data.py` is retained for reference only; the app loads real JSONL data
  from `examples/sample.jsonl`.
