"""Tests for statistics (Core)."""
import os
import sys
import unittest

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "src")))

from loganalyzer.core.statistics import compute_summary


class StatisticsTests(unittest.TestCase):
    """Verify per-level counting and empty-input handling."""

    def test_empty_input(self):
        """Empty input yields zero for the total and every level."""
        summary = compute_summary([])
        self.assertEqual(summary["total"], 0)
        for level in ("DEBUG", "INFO", "WARNING", "ERROR", "CRITICAL"):
            self.assertEqual(summary[level], 0)

    def test_counts_per_level(self):
        """Records are counted per level; missing levels affect only the total."""
        records = [
            {"level": "INFO"},
            {"level": "ERROR"},
            {"level": "INFO"},
            {"level": "CRITICAL"},
            {"message": "no level"},
        ]
        summary = compute_summary(records)
        self.assertEqual(summary["total"], 5)
        self.assertEqual(summary["INFO"], 2)
        self.assertEqual(summary["ERROR"], 1)
        self.assertEqual(summary["CRITICAL"], 1)
        self.assertEqual(summary["DEBUG"], 0)
        self.assertEqual(summary["WARNING"], 0)


if __name__ == "__main__":
    unittest.main()
