log_analyzer/
│
├── src/
│   └── log_analyzer/
│       │
│       ├── __init__.py
│       ├── __main__.py
│       ├── application.py
│       ├── config.py
│       │
│       ├── data_access/
│       │   ├── __init__.py
│       │   └── jsonl_reader.py
│       │
│       ├── core/
│       │   ├── __init__.py
│       │   ├── parser.py
│       │   ├── filter_engine.py
│       │   └── statistics.py
│       │
│       ├── models/
│       │   ├── __init__.py
│       │   ├── log_entry.py
│       │   ├── read_result.py
│       │   ├── parsing_result.py
│       │   └── load_result.py
│       │
│       ├── presentation/
│       │   ├── __init__.py
│       │   ├── formatter.py
│       │   ├── terminal.py
│       │   └── gui/
│       │       ├── __init__.py
│       │       ├── app.py
│       │       ├── main_window.py
│       │       ├── theme.py
│       │       ├── demo_data.py
│       │       ├── json_highlighter.py
│       │       ├── menu_bar.py
│       │       ├── top_bar.py
│       │       ├── summary_panel.py
│       │       ├── log_table.py
│       │       ├── detail_panel.py
│       │       └── status_bar.py
│       │
│       └── utils/
│           ├── __init__.py
│           └── datetime_utils.py
│
├── tests/
│   ├── test_jsonl_reader.py
│   ├── test_parser.py
│   ├── test_filter_engine.py
│   ├── test_statistics.py
│   └── test_formatter.py
│
├── examples/
│   └── sample.jsonl
│
├── docs/
|   ├── Description_of_features.md
|   ├── ComponentDiagram.md
│   └── architecture.md
│
├── README.md
└── .gitignore