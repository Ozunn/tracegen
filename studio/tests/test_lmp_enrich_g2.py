"""Prove arricchimento G2 da fonti acquisite (mandato autore interno)."""
from __future__ import annotations

import unittest

from studio.services import lmp_enrich as ENR
from studio.services import lmp_profile_card as LPC


class TestLmpEnrichG2(unittest.TestCase):
    def test_index_ready(self) -> None:
        self.assertTrue(ENR.db_ready(), "manca lmp_sources.sqlite — lancia lmp_build_index")
        st = ENR.source_status()
        self.assertTrue(st.get("ok"), st)
        names = {s["source"] for s in st.get("sources") or []}
        self.assertIn("tpas_sketch", names)
        self.assertIn("unimorph_ita", names)

    def test_cane_gets_wordnet_or_wiki(self) -> None:
        snap = LPC.profile_form("cane")
        self.assertTrue(snap.get("ok"), snap)
        en = snap.get("enrichment") or {}
        self.assertTrue(en.get("ok"), en)
        self.assertGreaterEqual((en.get("hits") or {}).get("omw_n") or 0, 1)
        by = {d["field_id"]: d for d in snap.get("doors") or []}
        self.assertEqual(by["semantics.synset_ids"]["status"], "VALIDATED_SOURCE")
        self.assertTrue(by["semantics.synset_ids"]["value"])

    def test_cercare_gets_tpas_slots(self) -> None:
        snap = LPC.profile_form("cercare")
        by = {d["field_id"]: d for d in snap.get("doors") or []}
        self.assertEqual(by["syntax.argument_slots"]["status"], "VALIDATED_SOURCE")
        self.assertTrue(by["syntax.argument_slots"]["value"])
        self.assertEqual(by["syntax.argument_slots"].get("source"), "tpas_sketch")

    def test_complit_and_ud_present(self) -> None:
        st = ENR.source_status()
        names = {s["source"] for s in st.get("sources") or []}
        self.assertIn("complit_v1", names)
        self.assertIn("ud_isdt_lexit_proxy", names)


if __name__ == "__main__":
    unittest.main()
