# Архитектура проекта

Структура каталогов (имена файлов и пакетов остаются английскими):

```text
log_analyzer/
│
├── src/
│   └── loganalyzer/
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
│       │   ├── schema.py
│       │   ├── sorter.py
│       │   └── statistics.py
│       │
│       ├── models/
│       │   ├── __init__.py
│       │   ├── log_entry.py
│       │   ├── read_result.py
│       │   ├── parsing_result.py
│       │   ├── load_result.py
│       │   └── column_spec.py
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
│       │       ├── value_format.py
│       │       └── status_bar.py
│       │
│       └── utils/
│           ├── __init__.py
│           ├── level_utils.py
│           └── datetime_utils.py
│
├── tests/
│   ├── test_jsonl_reader.py
│   ├── test_parser.py
│   ├── test_filter_engine.py
│   ├── test_statistics.py
│   ├── test_schema_detection.py
│   ├── test_value_format.py
│   └── test_formatter.py
│
├── examples/
│   ├── sample.jsonl
│   ├── generate_log_samples.py
│   └── test_logs/
│
├── docs/
│   ├── Description_of_features.md
│   ├── Description_of_features_ru.md
│   ├── ComponentDiagram.md
│   ├── ComponentDiagram_ru.md
│   ├── Architecture.md
│   ├── Architecture_ru.md
│   └── gui/
│       ├── README.md
│       └── README_ru.md
│
├── README.md
├── README_ru.md
└── .gitignore
```