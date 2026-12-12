"""Prove UD aux + modifier nomi + allomorfi Morph."""
from __future__ import annotations

import unittest

from studio.services import lmp_enrich as ENR
from studio.services import lmp_profile_card as LPC


class TestLmpUdAuxNoun(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        ENR._con.cache_clear()

    def test_andare_essere_aux(self) -> None:
        by = {d["field_id"]: d for d in LPC.profile_form("andare")["doors"]}
        self.assertEqual(by["morphology.auxiliary_selection"]["status"], "VALIDATED_SOURCE")
        self.assertEqual(by["morphology.auxiliary_selection"]["value"], "essere")

    def test_mangiare_avere_aux(self) -> None:
        by = {d["field_id"]: d for d in LPC.profile_form("mangiare")["doors"]}
        self.assertEqual(by["morphology.auxiliary_selection"]["value"], "avere")

    def test_cane_noun_modifiers(self) -> None:
        snap = LPC.profile_form("cane")
        by = {d["field_id"]: d for d in snap["doors"]}
        self.assertEqual(by["syntax.modifier_slots"]["status"], "VALIDATED_SOURCE")
        self.assertEqual(by["syntax.modifier_slots"]["source"], "ud_isdt_noun_mods")
        self.assertLessEqual(snap.get("unknown_n") or 99, 2)

    def test_order_exhausted_note(self) -> None:
        by = {d["field_id"]: d for d in LPC.profile_form("cane")["doors"]}
        self.assertEqual(by["syntax.order_constraints"]["status"], "UNKNOWN")
        self.assertIn("sources_exhausted", by["syntax.order_constraints"].get("note") or "")


if __name__ == "__main__":
    unittest.main()
