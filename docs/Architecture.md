loganalyzer/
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
│       │   └── statistics.py
│       │
│       ├── models/
│       │   ├── __init__.py
│       │   ├── log_entry.py
│       │   └── read_result.py
│       │
│       ├── presentation/
│       │   ├── __init__.py
│       │   ├── formatter.py
│       │   └── terminal.py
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