"""Parsing of raw JSONL lines into record dictionaries (Core layer)."""
import json

from loganalyzer.models.parsing_result import ParsingResult


def parse_line(line_number: int, text: str) -> ParsingResult:
    """Parse a single JSONL line into a ParsingResult.

    Only JSON objects are accepted as log records. Malformed JSON and non-object
    values are reported through ``ParsingResult.error`` instead of raising.
    """
    # json.loads raises JSONDecodeError for malformed lines: report, do not crash.
    try:
        value = json.loads(text)
    except json.JSONDecodeError as exc:
        return ParsingResult(
            data=None,
            error="Line %d: invalid JSON (%s)" % (line_number, exc.msg),
            line_number=line_number,
        )
    # Only JSON objects are treated as records (arrays/scalars are rejected).
    if not isinstance(value, dict):
        return ParsingResult(
            data=None,
            error="Line %d: JSON value is not an object" % line_number,
            line_number=line_number,
        )
    return ParsingResult(data=value, error=None, line_number=line_number)
