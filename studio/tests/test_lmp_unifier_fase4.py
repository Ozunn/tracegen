"""Unifier Studio: multi-lettura; conflitto elimina solo la lettura."""
from __future__ import annotations

import unittest

from studio.services import lmp_unifier as UNI


class TestLmpUnifierFase4(unittest.TestCase):
    def test_cura_noun_vs_verb(self) -> None:
        tags = ["NOUN-F:s", "VER:impr+pres+2+s"]
        rs = UNI.readings_from_tags(tags, ["cura"])
        as_n = UNI.transition({"require_upos": "NOUN"}, "cura", rs)
        as_v = UNI.transition({"require_upos": "VERB", "require_mood": "Imp"}, "cura", rs)
        self.assertTrue(as_n.get("ok"))
        self.assertTrue(as_v.get("ok"))
        self.assertGreaterEqual(len(as_n.get("excluded_readings") or []), 1)

    def test_token_fits_role(self) -> None:
        tok = {
            "form": "cane",
            "tags": ["NOUN-M:s"],
            "lemmas": ["cane"],
            "lmp_ready": True,
            "lmp_upos": ["NOUN"],
        }
        self.assertTrue(UNI.token_fits_role(tok, "NOUN"))
        self.assertFalse(UNI.token_fits_role(tok, "VERB"))


if __name__ == "__main__":
    unittest.main()
