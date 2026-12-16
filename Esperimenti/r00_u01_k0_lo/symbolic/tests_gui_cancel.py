"""GATE 0 — prova GUI: JobWorker cancel effettivo (non solo callable)."""
from __future__ import annotations

import sys
import time
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TRACE = ROOT.parents[1]
sys.path[:0] = [str(ROOT), str(TRACE)]

from PySide6.QtCore import QCoreApplication
from app.views.symbolic_lab_jobs import JobWorker
from app.services.symbolic_experiment import current_book_hash


class TestGuiCancel(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.app = QCoreApplication.instance() or QCoreApplication([])

    def test_cancel_method_sets_flag(self) -> None:
        w = JobWorker("gate")
        self.assertTrue(callable(w.cancel))
        w.cancel()
        self.assertTrue(w.cancel_flag[0])

    def test_worker_gate_cancel_before_start_emits_cancelled(self) -> None:
        """Annullamento prima/durante: CANCELLED, no crash, CURRENT intatto."""
        h0 = current_book_hash()
        out = ROOT / "symbolic" / "out"
        report = out / "S01_EXPANSION_REPORT.json"
        before = report.read_bytes() if report.is_file() else None
        done: list[dict] = []
        failed: list[str] = []

        w = JobWorker("gate")
        w.cancel_flag[0] = True  # annullamento anticipato reale
        w.done.connect(done.append)
        w.failed.connect(failed.append)
        w.start()
        deadline = time.time() + 30
        while w.isRunning() and time.time() < deadline:
            self.app.processEvents()
            time.sleep(0.05)
        w.wait(5000)
        self.app.processEvents()
        self.assertEqual(failed, [])
        self.assertTrue(done, msg="worker non ha emesso done")
        payload = done[0]
        self.assertTrue(payload.get("cancelled") or payload.get("status") == "CANCELLED")
        self.assertFalse(payload.get("committed", False))
        after = report.read_bytes() if report.is_file() else None
        self.assertEqual(before, after)
        self.assertEqual(h0, current_book_hash())

    def test_worker_search_cancel_no_write(self) -> None:
        h0 = current_book_hash()
        out = ROOT / "symbolic" / "out"
        cand = out / "S01_CANDIDATES.json"
        before = cand.read_bytes() if cand.is_file() else None
        done: list[dict] = []
        w = JobWorker("search", mode="autonomous", symbol="square")
        w.cancel_flag[0] = True
        w.done.connect(done.append)
        w.start()
        deadline = time.time() + 30
        while w.isRunning() and time.time() < deadline:
            self.app.processEvents()
            time.sleep(0.05)
        w.wait(5000)
        self.app.processEvents()
        self.assertTrue(done)
        self.assertTrue(done[0].get("cancelled") or done[0].get("status") == "CANCELLED")
        after = cand.read_bytes() if cand.is_file() else None
        self.assertEqual(before, after)
        self.assertEqual(h0, current_book_hash())


if __name__ == "__main__":
    unittest.main()
