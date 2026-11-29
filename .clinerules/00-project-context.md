# Project Context — LogAnalyzer

## 0. Canonical Project Location

- Project root: `/home/simon/PythonProjects/LogAnalyzer/log_analyzer`
- IDE workspace root: `/home/simon/PythonProjects/LogAnalyzer`
- Python interpreter: `/home/simon/PythonProjects/LogAnalyzer/.venv/bin/python`
- Import source root: `/home/simon/PythonProjects/LogAnalyzer/log_analyzer/src`

The old `/home/simon/CppProjects/LogAnalyzer` copy was a stale duplicate and is
deleted. Do not recreate it and do not use it. Always resolve the project under
`PythonProjects`.

If a tool shell reports `/home/simon/CppProjects/...` as its starting directory,
that is a stale session artifact, not the project location. Use absolute paths
or `cd` to the canonical path above before running commands.

## 1. Project Overview

LogAnalyzer is a Python application for reading, viewing, filtering, and analyzing log files in JSONL format.

The application is intended to help developers inspect large log files, find relevant records, identify errors, and understand log data without manually processing files.

The project is developed incrementally. Its architecture should allow new features and presentation interfaces to be added without rewriting the core logic.

## 2. Technology Stack

Mandatory requirements:

- Python 3.8.
- Standard Python library only.
- No third-party dependencies unless explicitly approved by the project owner.
- No `pip` installation or attempts to access public PyPI.
- Use `unittest` for automated tests.
- Use type hints compatible with Python 3.8.

## 3. Input Data

The primary input format is JSONL (JSON Lines).

Each non-empty line represents an independent JSON value, usually a JSON object describing a log record.

The application must be prepared for:

- Large input files, typically 10–100 MB.
- Different JSON object structures.
- Missing fields and optional values.
- `null` values.
- Nested JSON objects and arrays.
- Unicode text.
- Malformed JSON lines.
- Long messages and stack traces.

Do not assume that all log records have an identical schema.

## 4. Memory and Performance

The application must be designed to process large files without loading the entire file into memory unnecessarily.

Prefer:

- Iterators and generators.
- Lazy processing.
- Sequential file reading.
- Incremental statistics calculation.
- Avoiding unnecessary copies of log records.

Do not introduce premature optimization. First implement correct and maintainable solutions, then optimize based on measured bottlenecks.

## 5. Project Ownership

The user is the project owner and makes all architectural and product decisions.

The AI agent is responsible for assisting with implementation, debugging, testing, code review, and documentation.

The agent must not independently redefine the project scope, replace architectural decisions, or introduce new dependencies.

## 6. Important Principles

- Maintainability is more important than unnecessary abstraction.
- Prefer simple and explicit implementations.
- Keep business logic independent of the user interface.
- Do not silently discard malformed input.
- Do not modify original log files.
- Do not invent requirements that are not present in the task or project documentation.

If a requirement is ambiguous and its interpretation could affect architecture or application behavior, ask the project owner before implementation.