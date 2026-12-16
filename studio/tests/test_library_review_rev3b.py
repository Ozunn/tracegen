"""REV.3b: revisione intera libreria; no demo; lock/diritti in apply; meccanica vs pertinenza."""
from __future__ import annotations

import unittest
from unittest import mock

from studio.services import library_review as LR
from studio.services import sanify_service as SS


class TestLibraryReviewRev3b(unittest.TestCase):
    def test_no_demo_fixtures(self) -> None:
        # Misura su progetto live: non devono apparire phrase_id demo_*
        m = LR.measure_library(limit=20, label="t_no_demo", prefer_defects=True)
        self.assertTrue(m.get("ok"))
        self.assertFalse(m.get("demo_fixtures"))
        for r in (LR.load_review(m["session_id"]).get("rows") or []):
            self.assertFalse(str(r.get("phrase_id") or "").startswith("demo_"))

    def test_limit_zero_means_full_flag(self) -> None:
        m = LR.measure_library(limit=0, label="t_full", prefer_defects=True)
        self.assertTrue(m.get("ok"))
        self.assertTrue(m.get("full_library"))
        self.assertEqual(m.get("n"), m.get("project_phrase_n"))

    def test_pertinence_vs_mechanical_fields(self) -> None:
        row = {
            "id": "x1",
            "text": "Frammento … [testo interrotto]",
            "screen": {"ok_mechanical": True, "rights": "ADMISSIBLE"},
        }
        snap = LR._phrase_snapshot("x1", row)
        self.assertTrue(snap.get("mechanical_ok"))
        self.assertIn(snap.get("message_pertinence"), ("truncated", "non_autonomous"))
        self.assertEqual(snap.get("proposal"), "VERIFICA_CONTESTO")

    def test_apply_blocks_locked_correct(self) -> None:
        # Costruisce sessione minima in memoria via file STAGE
        sid = "unit_lock_apply"
        STAGE = LR.STAGE
        STAGE.mkdir(parents=True, exist_ok=True)
        doc = {
            "session_id": sid,
            "status": "APPROVED_PARTIAL",
            "rows": [
                {
                    "phrase_id": "locked_pid",
                    "text": "abc",
                    "text_sha256": LR._sha("abc"),
                    "proposal": "CORREGGI",
                    "decision": "CORREGGI",
                    "apply_text": "ABC",
                    "locked": False,
                    "rights": "ADMISSIBLE",
                    "stale": False,
                }
            ],
        }
        import json

        (STAGE / f"{sid}.json").write_text(
            json.dumps(doc), encoding="utf-8"
        )
        with mock.patch.object(LR, "load_review", return_value={**doc, "ok": True}):
            with mock.patch.object(LR.LL, "library_locked_ids", return_value={"locked_pid"}):
                with mock.patch.object(LR, "load_project", return_value={
                    "phrases": [{"id": "locked_pid", "text": "abc", "screen": {"rights": "ADMISSIBLE"}}]
                }):
                    with mock.patch.object(LR, "save_project"):
                        out = LR.apply_review(sid)
        self.assertTrue(out.get("ok"))
        self.assertEqual(out.get("blocked"), 1)
        self.assertEqual(out.get("applied"), 0)

    def test_punct_guard_keeps_question(self) -> None:
        r = SS.propose_sanify("Chi sei? pe7sona.")
        self.assertIn("?", r["proposed_text"])


if __name__ == "__main__":
    unittest.main()
