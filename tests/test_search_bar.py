"""Tests for the per-column search bar (GUI helper methods)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(
    os.path.join(os.path.dirname(__file__), "..", "src")
))

from loganalyzer.presentation.gui.search_bar import ColumnSearchBar


class _FakeEntry:
    """Minimal Entry stand-in that records selection calls."""

    def __init__(self):
        self.selected = None
        self.cursor = None

    def select_range(self, start, end):
        self.selected = (start, end)

    def icursor(self, index):
        self.cursor = index


class _FakeEvent:
    """Event carrying the widget that received the key press."""

    def __init__(self, widget):
        self.widget = widget


class SelectAllTests(unittest.TestCase):
    """Verify Ctrl+A selects the whole search cell text."""

    def test_ctrl_a_selects_all_text(self):
        entry = _FakeEntry()
        result = ColumnSearchBar._on_select_all(None, _FakeEvent(entry))
        self.assertEqual(entry.selected, (0, "end"))
        self.assertEqual(entry.cursor, "end")
        self.assertEqual(result, "break")


if __name__ == "__main__":
    unittest.main()