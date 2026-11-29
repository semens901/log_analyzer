import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "src")
))

from loganalyzer.core.sorter import sort_by_column
from loganalyzer.models.column_spec import ColumnSpec, ROLE_LEVEL, ROLE_TIME


def make_column(key, kind="text", role=None):
    """Build a minimal ColumnSpec for sorting tests."""
    return ColumnSpec(key=key, title=key, role=role, kind=kind)


class SortByColumnTests(unittest.TestCase):

    def test_time_alias_and_missing_last(self):
        records = [
            {"id": 1, "@timestamp": "2024-01-02T00:00:00Z"},
            {"id": 2},
            {"id": 3, "@timestamp": None},
            {"id": 4, "@timestamp": "not-a-date"},
            {"id": 5, "@timestamp": "2024-01-01T00:00:00Z"},
        ]
        spec = make_column("@timestamp", role=ROLE_TIME)

        ordered = sort_by_column(records, spec)
        self.assertEqual([r["id"] for r in ordered], [5, 1, 2, 3, 4])

        descending = sort_by_column(records, spec, descending=True)
        self.assertEqual([r["id"] for r in descending], [1, 5, 2, 3, 4])

    def test_level_aliases_and_missing_last(self):
        records = [
            {"id": 1, "severity": "WARN"},
            {"id": 2, "severity": "ERR"},
            {"id": 3, "severity": "FATAL"},
            {"id": 4, "severity": "INFO"},
            {"id": 5, "severity": None},
        ]
        spec = make_column("severity", role=ROLE_LEVEL)

        ordered = sort_by_column(records, spec)
        self.assertEqual([r["id"] for r in ordered], [4, 1, 2, 3, 5])

        descending = sort_by_column(records, spec, descending=True)
        self.assertEqual([r["id"] for r in descending], [3, 2, 1, 4, 5])

    def test_numbers_are_not_sorted_as_text(self):
        records = [{"value": 10}, {"value": 2}, {"value": 1}]
        spec = make_column("value", kind="number")

        ordered = sort_by_column(records, spec)
        self.assertEqual([r["value"] for r in ordered], [1, 2, 10])

    def test_booleans_false_before_true(self):
        records = [{"value": True}, {"value": False}, {"value": None}]
        spec = make_column("value", kind="bool")

        ordered = sort_by_column(records, spec)
        self.assertEqual([r["value"] for r in ordered], [False, True, None])

    def test_text_is_case_insensitive(self):
        records = [{"value": "b"}, {"value": "A"}, {"value": "a"}]
        spec = make_column("value")

        ordered = sort_by_column(records, spec)
        self.assertEqual([r["value"] for r in ordered], ["A", "a", "b"])

    def test_mixed_values_do_not_raise(self):
        records = [{"value": 2}, {"value": "x"}, {"value": None}]
        spec = make_column("value", kind="number")

        ordered = sort_by_column(records, spec)
        self.assertEqual([r["value"] for r in ordered], [2, "x", None])

    def test_input_list_is_not_modified(self):
        records = [{"value": 2}, {"value": 1}]
        spec = make_column("value", kind="number")

        ordered = sort_by_column(records, spec)

        self.assertIsNot(ordered, records)
        self.assertEqual(records, [{"value": 2}, {"value": 1}])
        self.assertEqual([r["value"] for r in ordered], [1, 2])


if __name__ == "__main__":
    unittest.main()
