"""Gate REV.3: apostrofi, Lock≠eleggibilità, entry sanify esterno."""
from __future__ import annotations

import unittest

from studio.services.identity_pool import alias_eligible_for_productive_pool
from studio.services.rastrello_cascade import text_hits, tokenize
from studio.services.sanify_service import propose_sanify


class TestFase7Rev3Gates(unittest.TestCase):
    def test_apostrophe_curly_vs_straight(self) -> None:
        black = {"l'anima"}
        t1 = "L'anima resta quieta."
        t2 = "L\u2019anima resta quieta."
        self.assertEqual(tokenize(t1)[0].casefold().replace("\u2019", "'"), "l'anima")
        h1 = text_hits(t1, black)
        h2 = text_hits(t2, black)
        self.assertTrue(h1)
        self.assertTrue(h2)

    def test_lock_rejected_not_eligible(self) -> None:
        row = {
            "locked": True,
            "status": "REJECTED",
            "identity_status": "",
        }
        self.assertFalse(alias_eligible_for_productive_pool(row))

    def test_lock_ok_still_eligible(self) -> None:
        row = {"locked": True, "status": "BOZZA", "identity_status": ""}
        self.assertTrue(alias_eligible_for_productive_pool(row))

    def test_pipeline_dispatch(self) -> None:
        # Usa bridge_fase7 (leggero), non bridge_ops gonfio — anche per replay ZIP.
        from studio import bridge_fase7 as BF7

        r = BF7.run(
            "f7_sanify_propose",
            {"text": "Nel 2026 pe7sona ascolta.", "id": "gate1"},
        )
        self.assertIn("2026", r.get("proposed_text") or "")
        self.assertIn("persona", (r.get("proposed_text") or "").lower())


if __name__ == "__main__":
    unittest.main()
