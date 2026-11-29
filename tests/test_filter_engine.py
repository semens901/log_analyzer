"""Tests for the column filtering engine."""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "src")
))

from loganalyzer.core.filter_engine import filter_records
from loganalyzer.models.column_spec import ColumnSpec

LEVEL = ColumnSpec(key="level", title="Level")
MESSAGE = ColumnSpec(key="message", title="Message")
CONTEXT = ColumnSpec(key="context", title="Context")


class FilterRecordsTests(unittest.TestCase):

    def setUp(self):
        self.records = [
            {"level": "INFO", "message": "Server started",
             "context": {"thread": "main"}},
            {"level": "ERROR", "message": "Database timeout",
             "context": {"thread": "worker"}},
            {"level": "ERROR", "message": "Cache miss"},
            {"message": None},
        ]

    def test_empty_queries_return_all_records(self):
        result = filter_records(
            self.records, [LEVEL, MESSAGE], {}
        )
        self.assertEqual(result, self.records)
        self.assertIsNot(result, self.records)

    def test_single_column_is_case_insensitive(self):
        result = filter_records(
            self.records, [LEVEL], {"level": "err"}
        )
        self.assertEqual(len(result), 2)
        self.assertTrue(all(record["level"] == "ERROR"
                            for record in result))

    def test_multiple_columns_use_and(self):
        result = filter_records(
            self.records,
            [LEVEL, MESSAGE],
            {"level": "error", "message": "timeout"},
        )
        self.assertEqual(result, [self.records[1]])

    def test_whitespace_is_ignored(self):
        result = filter_records(
            self.records, [MESSAGE], {"message": "  timeout  "}
        )
        self.assertEqual(result, [self.records[1]])

    def test_missing_and_none_match_placeholder(self):
        result = filter_records(
            self.records, [MESSAGE], {"message": "none"}
        )
        self.assertEqual(result, [self.records[3]])

    def test_nested_json_is_searchable(self):
        result = filter_records(
            self.records, [CONTEXT], {"context": "worker"}
        )
        self.assertEqual(result, [self.records[1]])

    def test_alias_key_is_used_from_column_spec(self):
        records = [
            {"severity": "INFO", "message": "one"},
            {"severity": "ERROR", "message": "two"},
        ]
        spec = ColumnSpec(key="severity", title="Level")
        result = filter_records(records, [spec], {"severity": "error"})
        self.assertEqual(result, [records[1]])

    def test_source_list_is_not_modified(self):
        original = list(self.records)
        filter_records(self.records, [LEVEL], {"level": "info"})
        self.assertEqual(self.records, original)


if __name__ == "__main__":
    unittest.main()
