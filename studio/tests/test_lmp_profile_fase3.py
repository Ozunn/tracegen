"""Prove scheda profilo lite (fase 3 iniziale)."""
from __future__ import annotations

import unittest

from studio.services import lmp_profile_card as LPC
from studio.services import vocab_service as VS


class TestLmpProfileFase3(unittest.TestCase):
    def test_cane_gender_observed(self) -> None:
        snap = LPC.profile_from_tags("cane", ["NOUN-M:s"], ["cane"])
        by = {d["field_id"]: d for d in snap["doors"]}
        self.assertEqual(by["morphology.gender"]["status"], "OBSERVED")
        self.assertEqual(by["morphology.gender"]["value"], "Masc")
        self.assertEqual(by["morphology.number"]["value"], "Sing")
        self.assertGreaterEqual(snap["observed_n"], 3)

    def test_card_exposes_lmp_doors(self) -> None:
        card = VS._card_from_rows(
            "cane", [("cane", "cane", "NOUN-M:s")], bl=set()
        )
        self.assertIn("lmp_doors", card)
        self.assertGreaterEqual(card.get("lmp_observed_n") or 0, 3)
        genders = [
            d for d in card["lmp_doors"] if d["field_id"] == "morphology.gender"
        ]
        self.assertEqual(genders[0]["value"], "Masc")

    def test_syntax_unknown_not_invented(self) -> None:
        snap = LPC.profile_from_tags("cane", ["NOUN-M:s"], ["cane"])
        by = {d["field_id"]: d for d in snap["doors"]}
        self.assertIn("syntax.argument_slots", by)
        self.assertEqual(by["syntax.argument_slots"]["status"], "UNKNOWN")
        self.assertIsNone(by["syntax.argument_slots"]["value"])
        self.assertGreaterEqual(snap.get("doors_n") or 0, 20)

    def test_profile_form_ok(self) -> None:
        raw = LPC.profile_form("cane")
        self.assertTrue(raw.get("ok"), raw)
        self.assertGreaterEqual(raw.get("observed_n") or 0, 2)


if __name__ == "__main__":
    unittest.main()
