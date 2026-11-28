"""Tests for content-driven column detection (Core schema inference)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from loganalyzer.core.schema import MAX_COLUMNS, detect_columns
from loganalyzer.models.column_spec import (
    ROLE_LEVEL,
    ROLE_LOGGER,
    ROLE_MESSAGE,
    ROLE_TIME,
)

SAMPLES = os.path.abspath(os.path.join(os.path.dirname(__file__), "..",
                                       "examples", "test_logs"))


def keys(columns):
    """Return the record key of each column, in order."""
    return [column.key for column in columns]


def roles(columns):
    """Return the semantic role of each column, in order."""
    return [column.role for column in columns]


class SchemaDetectionTests(unittest.TestCase):
    """Verify role detection, column order, rare keys and caps."""

    def test_roles_come_first_in_fixed_order(self):
        """Roles come first in the fixed Time, Level, Logger, Message order."""
        records = [{"@timestamp": "t", "severity": "INFO", "service": "svc",
                    "msg": "hello", "extra": "x"}]
        columns = detect_columns(records)
        self.assertEqual(keys(columns)[:4], ["@timestamp", "severity", "service", "msg"])
        self.assertEqual(roles(columns)[:4], [ROLE_TIME, ROLE_LEVEL, ROLE_LOGGER, ROLE_MESSAGE])
        self.assertEqual([column.title for column in columns[:4]],
                         ["Time", "Level", "Logger", "Message"])
        self.assertIn("extra", keys(columns))

    def test_rare_key_gets_column_when_schema_is_small(self):
        """A rare key still becomes a column when the schema is small."""
        records = [
            {"timestamp": "t1", "level": "INFO", "message": "a"},
            {"timestamp": "t2", "level": "ERROR", "message": "b", "error_code": "E42"},
        ]
        self.assertIn("error_code", keys(detect_columns(records)))

    def test_empty_records_give_default_columns(self):
        """No records yield the four default role columns."""
        columns = detect_columns([])
        self.assertEqual(keys(columns), ["timestamp", "level", "logger", "message"])

    def test_missing_roles_are_omitted(self):
        """Absent role keys are simply omitted from the schema."""
        columns = detect_columns([{"timestamp": "t", "level": "INFO"}])
        self.assertEqual(keys(columns), ["timestamp", "level"])

    def test_column_count_is_capped(self):
        """The detected column count never exceeds MAX_COLUMNS."""
        records = [{"timestamp": "t", "level": "INFO", "message": "m",
                    **{"k%d" % i: i for i in range(30)}}]
        columns = detect_columns(records)
        self.assertLessEqual(len(columns), MAX_COLUMNS)
        self.assertEqual(columns[0].role, ROLE_TIME)

    def test_generated_alias_sample(self):
        """Aliased keys in the generated sample map to the four roles."""
        from loganalyzer.application import load_log_file

        path = os.path.join(SAMPLES, "aliases.jsonl")
        result = load_log_file(path)
        columns = detect_columns(result.records)
        self.assertEqual(keys(columns)[:4], ["@timestamp", "severity", "service", "msg"])
        self.assertEqual(roles(columns)[:4],
                         [ROLE_TIME, ROLE_LEVEL, ROLE_LOGGER, ROLE_MESSAGE])

    def test_generated_many_keys_sample_is_capped(self):
        """A record with many keys is capped to MAX_COLUMNS columns."""
        from loganalyzer.application import load_log_file

        path = os.path.join(SAMPLES, "many_keys.jsonl")
        result = load_log_file(path)
        columns = detect_columns(result.records)
        self.assertLessEqual(len(columns), MAX_COLUMNS)
        self.assertEqual(columns[0].role, ROLE_TIME)


if __name__ == "__main__":
    unittest.main()