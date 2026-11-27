# Testing Rules

## 1. General Requirements

Use the Python standard-library `unittest` framework.

Every significant new feature must include appropriate tests.

When fixing a bug, add a regression test whenever practical.

Tests must be repeatable and independent of external services.

## 2. Test Organization

Follow the existing test directory structure.

Use descriptive test names that explain the expected behavior.

Prefer testing public behavior instead of implementation details.

Do not modify production code solely to make tests pass unless the change is justified.

## 3. Test Data

Use synthetic log records.

Never use real production logs, credentials, personal data, or confidential information in tests.

Use temporary directories and files through `tempfile` when testing file operations.

Tests must not modify the original input files.

## 4. Important Test Cases

When applicable, test:

### File Reading
- Empty files.
- One-line files.
- Multiple records.
- Large files.
- Missing files.
- Files with invalid encoding.
- File access errors.

### JSONL Parsing
- Valid JSON objects.
- Valid JSON values of other types.
- Malformed JSON lines.
- Empty lines.
- Missing fields.
- `null` values.
- Nested objects and arrays.
- Unicode text.
- Very long messages.

### Filtering and Searching
- Exact matches.
- Partial matches.
- No matches.
- Multiple conditions.
- Missing fields.
- Different value types.

### Statistics
- Empty input.
- Single record.
- Multiple records.
- Malformed records.
- Boundary values.
- Missing optional fields.

## 5. Performance

For operations that process large files, verify that the implementation does not unnecessarily load all records into memory.

Do not create fragile tests that depend on exact execution time.

If performance is a concern, use a separate benchmark or profiling procedure.

## 6. Before Completing a Task

Run the relevant tests.

When possible, run the full test suite.

If tests cannot be executed, explain why.

Never claim that tests passed unless they were actually executed and the result was successful.