"""Prove Flex It + morph-it-ud in scheda (niente proxy superficiali)."""
from __future__ import annotations

import unittest

from studio.services import lmp_enrich as ENR
from studio.services import lmp_profile_card as LPC


class TestLmpFlexMorphud(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        ENR._con.cache_clear()

    def test_cane_flex_class(self) -> None:
        snap = LPC.profile_form("cane")
        by = {d["field_id"]: d for d in snap["doors"]}
        self.assertEqual(by["morphology.inflection_class"]["status"], "VALIDATED_SOURCE")
        self.assertEqual(by["morphology.inflection_class"]["value"], "e_i")
        self.assertEqual(by["morphology.inflection_class"]["source"], "flex_it")
        self.assertLessEqual(snap.get("unknown_n") or 99, 5)

    def test_blu_invariance_morphud(self) -> None:
        snap = LPC.profile_form("blu")
        by = {d["field_id"]: d for d in snap["doors"]}
        self.assertEqual(by["morphology.invariance"]["status"], "VALIDATED_SOURCE")
        val = by["morphology.invariance"]["value"]
        self.assertTrue(isinstance(val, dict) and val.get("gender_underspecified"))

    def test_no_fake_unimorph_class_proxy(self) -> None:
        snap = LPC.profile_form("cercare")
        by = {d["field_id"]: d for d in snap["doors"]}
        ic = by.get("morphology.inflection_class") or {}
        if ic.get("status") == "VALIDATED_SOURCE":
            self.assertNotIn("unimorph_forms_n", str(ic.get("value")))
            self.assertIn(ic.get("source"), ("morph_lemma_conj", "flex_it"))


if __name__ == "__main__":
    unittest.main()
