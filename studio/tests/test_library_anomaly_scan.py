"""Prove empiriche scansione anomale Libreria (sola lettura)."""
from __future__ import annotations

import unittest

from studio.services import library_anomaly_scan as LAS
from studio.services.library_qa_scan import flag_text


class TestAnomalyScan(unittest.TestCase):
    def test_flag_text_empty(self) -> None:
        self.assertIn("empty", flag_text(""))

    def test_scan_shape(self) -> None:
        r = LAS.scan_library_anomalies(persist=False)
        self.assertTrue(r.get("ok"))
        self.assertIn("n_anomalies", r)
        self.assertIn("rows", r)
        self.assertIsInstance(r["rows"], list)
        if r["rows"]:
            row = r["rows"][0]
            self.assertIn("id", row)
            self.assertIn("kind", row)
            self.assertIn("flags", row)

    def test_kind_helper(self) -> None:
        self.assertEqual(LAS._kind(["empty"], True, [], False), "vuota")
        self.assertEqual(LAS._kind(["ocr_residue"], True, [], False), "ocr")
        self.assertEqual(LAS._kind([], False, [], False), "screen")


if __name__ == "__main__":
    unittest.main()
