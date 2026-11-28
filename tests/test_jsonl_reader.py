"""Tests for the JSONL reader (Data Access)."""
import os
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from loganalyzer.data_access.jsonl_reader import iter_lines


class JsonlReaderTests(unittest.TestCase):
    """Verify lazy line reading and I/O error behaviour."""

    def _write(self, text):
        """Create a temporary JSONL file with the given text and return its path."""
        handle, path = tempfile.mkstemp(suffix=".jsonl")
        with os.fdopen(handle, "w", encoding="utf-8") as stream:
            stream.write(text)
        self.addCleanup(os.remove, path)
        return path

    def test_reads_non_empty_lines_with_numbers(self):
        """Non-empty lines are yielded with 1-based numbers; blanks are skipped."""
        path = self._write('{"a": 1}\n\n{"b": 2}\n')
        self.assertEqual(list(iter_lines(path)), [(1, '{"a": 1}'), (3, '{"b": 2}')])

    def test_empty_file_yields_nothing(self):
        """An empty file produces no lines."""
        path = self._write("")
        self.assertEqual(list(iter_lines(path)), [])

    def test_missing_file_raises_oserror(self):
        """A missing file raises OSError when the generator is iterated."""
        with self.assertRaises(OSError):
            list(iter_lines("/no/such/file.jsonl"))


if __name__ == "__main__":
    unittest.main()
