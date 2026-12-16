"""Scala dei recinti visibili. Non tocca la libreria."""
from __future__ import annotations

import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services.book_service import current_hash
from studio.services.closure_scale import run_scale


class ClosureScaleTests(unittest.TestCase):
    def test_hundred_pages_stay_closed_without_reused_forms(self) -> None:
        before = current_hash()
        result = run_scale()
        self.assertTrue(result["ok"], result["plain"])
        self.assertFalse(result["definitive"])
        self.assertLessEqual(result["symbol_count"], 5)
        self.assertEqual(result["pages"], 100)
        self.assertEqual(result["forms_per_page"], 300)
        self.assertEqual(result["distinct_forms_total"], 30000)
        self.assertEqual(result["repeated_forms"], 0)
        self.assertEqual(result["fat_page"]["intruders"], 0)
        self.assertEqual(result["line_page"]["reflections"], 80)
        self.assertEqual(result["line_page"]["advice"], 20)
        self.assertFalse(result["line_page"]["cross_line_in_corpus"])
        self.assertGreater(result["bands"]["bands_on_one_page"], 4)
        self.assertFalse(result["bands"]["simple"])
        self.assertFalse(result["p001"]["can_fill_300_real_forms"])
        self.assertEqual(current_hash(), before)


if __name__ == "__main__":
    unittest.main()
