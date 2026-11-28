"""Tests for the JSONL line parser (Core)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from loganalyzer.core.parser import parse_line


class ParserTests(unittest.TestCase):
    """Verify parsing of valid, malformed and non-object JSON lines."""

    def test_valid_object(self):
        """A valid JSON object yields data and no error."""
        result = parse_line(1, '{"level": "INFO", "message": "hello"}')
        self.assertTrue(result.is_ok)
        self.assertIsNone(result.error)
        self.assertEqual(result.data["level"], "INFO")

    def test_invalid_json_reports_error(self):
        """Malformed JSON is reported as an error with its line number."""
        result = parse_line(2, "{bad json")
        self.assertFalse(result.is_ok)
        self.assertIsNone(result.data)
        self.assertIn("invalid JSON", result.error)
        self.assertEqual(result.line_number, 2)

    def test_non_object_value_reports_error(self):
        """Valid JSON that is not an object is rejected as a record."""
        result = parse_line(3, "[1, 2, 3]")
        self.assertFalse(result.is_ok)
        self.assertIn("not an object", result.error)

    def test_nested_and_unicode(self):
        """Nested objects/arrays and Unicode text are preserved."""
        result = parse_line(4, '{"msg": "\u043f\u0440\u0438\u0432\u0435\u0442", "ctx": {"a": [1, 2]}}')
        self.assertTrue(result.is_ok)
        self.assertEqual(result.data["ctx"]["a"], [1, 2])


if __name__ == "__main__":
    unittest.main()
