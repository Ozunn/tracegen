"""Test sanificazione REV.3: 2026 protetto, digit OCR, KEEP chiusi, sessione."""
from __future__ import annotations

import unittest

from studio.services import sanify_service as SS
from studio.services import sanify_session as SES


class TestSanifyServiceRev3(unittest.TestCase):
    def test_year_2026_not_letterized(self) -> None:
        r = SS.propose_sanify("Nel 2026 l'Oracolo resta offline.")
        self.assertNotIn("2o26", r["proposed_text"])
        self.assertIn("2026", r["proposed_text"])

    def test_digit_in_word_propose(self) -> None:
        r = SS.propose_sanify(
            "Una pe7sona anziana non ha più nulla da insegnare."
        )
        self.assertEqual(r["proposed_text"].split()[1].lower(), "persona")
        self.assertEqual(r["action"], "PROPOSE_REPAIR")

    def test_una_volta_keep_no_false_join(self) -> None:
        raw = "Una volta imparato ad ascoltare, lascia spazio."
        r = SS.propose_sanify(raw)
        words = r["proposed_text"].split()
        self.assertIn("Una", words)
        self.assertIn("volta", words)
        self.assertNotIn("Unavolta", words)

    def test_split_do_nne(self) -> None:
        r = SS.propose_sanify(
            "Le do nne non dovrebbero avere opinioni sulle decisioni comuni."
        )
        self.assertIn("donne", r["proposed_text"].lower())
        self.assertEqual(r["action"], "PROPOSE_REPAIR")

    def test_truncated_needs_context(self) -> None:
        r = SS.propose_sanify("Talvolta una certezza … [testo interrotto]")
        self.assertEqual(r["action"], "NEEDS_CONTEXT")

    def test_session_measure_approve_apply_revert(self) -> None:
        c = SES.create_session(
            [{"id": "t1", "text": "Una pe7sona sapiente ascolta."}],
            label="rev3_test",
        )
        self.assertTrue(c["ok"])
        sid = c["session_id"]
        doc = SES.load_session(sid)
        self.assertEqual(doc["status"], "MEASURED")
        a = SES.approve_rows(
            sid,
            [
                {
                    "unit_id": "t1",
                    "decision": "APPROVE",
                    "text": doc["rows"][0]["proposed_text"],
                }
            ],
        )
        self.assertTrue(a["ok"])
        ap = SES.apply_session(sid)
        self.assertTrue(ap["ok"])
        self.assertEqual(ap["n_applied"], 1)
        rv = SES.revert_session(sid)
        self.assertEqual(rv["status"], "MEASURED")


if __name__ == "__main__":
    unittest.main()
