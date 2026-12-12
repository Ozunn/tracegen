"""Prove scheda profilo LMP (fase 3 + polish UNKNOWN)."""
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

    def test_verb_doors_na_on_noun(self) -> None:
        snap = LPC.profile_from_tags("cane", ["NOUN-M:s"], ["cane"])
        by = {d["field_id"]: d for d in snap["doors"]}
        self.assertEqual(by["syntax.argument_slots"]["status"], "NOT_APPLICABLE")
        self.assertIsNone(by["syntax.argument_slots"]["value"])
        self.assertEqual(by["morphology.person"]["status"], "NOT_APPLICABLE")
        self.assertEqual(by["identity.language"]["status"], "OBSERVED")
        self.assertEqual(by["identity.language"]["value"], "it")
        self.assertGreaterEqual(snap.get("not_applicable_n") or 0, 5)
        self.assertLess(snap.get("unknown_n") or 999, 55)

    def test_profile_form_ok(self) -> None:
        raw = LPC.profile_form("cane")
        self.assertTrue(raw.get("ok"), raw)
        self.assertGreaterEqual(raw.get("observed_n") or 0, 2)
        self.assertIn("not_applicable_n", raw)


if __name__ == "__main__":
    unittest.main()
