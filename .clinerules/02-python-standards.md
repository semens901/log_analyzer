# Python Coding Standards

## 1. Python Version

The project targets Python 3.8.

All code must be compatible with Python 3.8.

Do not use syntax or standard-library features introduced in later Python versions.

Examples:
- Use `Optional[T]` instead of `T | None`.
- Use `List[T]`, `Dict[K, V]`, and `Tuple[...]` from `typing` where needed.
- Do not use structural pattern matching.
- Do not use built-in generic syntax such as `list[str]`.

## 2. Dependencies

Use only the Python standard library.

Do not:
- Add third-party dependencies without approval.
- Run `pip install`.
- Access public PyPI.
- Modify the system Python installation.
- Add a dependency merely because it makes a small task more convenient.

If an external dependency appears necessary, explain why and wait for approval.

## 3. Code Style

Follow PEP 8.

Use:
- `snake_case` for variables, functions, and modules.
- `PascalCase` for classes.
- `UPPER_CASE` for constants.
- Descriptive names.
- Small functions with clearly defined responsibilities.
- Type hints for public functions and important interfaces.

Avoid:
- Unnecessary one-letter names.
- Excessively long functions.
- Deeply nested conditionals.
- Clever but difficult-to-read expressions.
- Unnecessary comments that repeat the code.

## 4. Error Handling

Handle expected errors explicitly.

Do not use bare `except:`.

Catch specific exceptions whenever possible.

Do not silently ignore errors.

Exception handling must preserve enough context to diagnose the problem.

Distinguish between:
- File access errors.
- JSON decoding errors.
- Invalid input data.
- Application logic errors.

Do not terminate the entire processing operation because of one malformed JSONL record unless the task explicitly requires strict processing.

## 5. Resource Management

Use context managers for files and other resources.

Example:

```python
with open(file_path, "r", encoding="utf-8") as file:
    for line in file:
        ...
```

Avoid manually opening and closing resources when a context manager is available.

## 6. Logging and Output

Do not introduce arbitrary debug `print()` statements into application logic.

Keep diagnostic output separate from normal user-facing output.

Do not expose sensitive information from log records in error messages unnecessarily.

## 7. Maintainability

Prefer straightforward solutions over premature abstraction.

Do not create a class when a simple function is sufficient.

Do not introduce global mutable state without a clear reason.

Do not duplicate existing functionality: inspect the repository before implementing new helpers.