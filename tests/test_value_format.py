"""Tests for compact table-cell formatting (Presentation helper)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from loganalyzer.presentation.gui.value_format import PLACEHOLDER, format_cell_value


class ValueFormatTests(unittest.TestCase):
    """Verify missing/null handling, nesting, truncation and whitespace."""

    def test_missing_key_is_placeholder(self):
        """A missing key renders as the literal None placeholder."""
        self.assertEqual(PLACEHOLDER, "None")
        self.assertEqual(format_cell_value({}, "missing"), "None")

    def test_explicit_none_is_placeholder(self):
        """An explicit null renders as the same None placeholder."""
        self.assertEqual(format_cell_value({"value": None}, "value"), "None")

    def test_scalars(self):
        """Booleans, numbers and strings are rendered without decoration."""
        self.assertEqual(format_cell_value({"flag": True}, "flag"), "True")
        self.assertEqual(format_cell_value({"flag": False}, "flag"), "False")
        self.assertEqual(format_cell_value({"number": 42}, "number"), "42")
        self.assertEqual(format_cell_value({"name": "text"}, "name"), "text")

    def test_nested_values_are_compact_json(self):
        """Dicts and lists become compact single-line JSON."""
        text = format_cell_value({"context": {"host": "localhost", "retry": [1, 2]}},
                                 "context")
        self.assertIn('"host": "localhost"', text)
        self.assertIn("[1, 2]", text)

    def test_long_values_are_truncated(self):
        """Long values are cut to max_length and end with an ellipsis."""
        text = format_cell_value({"message": "x" * 1000}, "message", max_length=20)
        self.assertEqual(len(text), 20)
        self.assertTrue(text.endswith("\u2026"))

    def test_newlines_and_tabs_are_collapsed(self):
        """Newlines and tabs collapse into single spaces."""
        self.assertEqual(format_cell_value({"message": "a\nb\tc"}, "message"), "a b c")


if __name__ == "__main__":
    unittest.main()