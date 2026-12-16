"""Prove categorie strutturali: NPR con tag; lettere isolate; niente LIMIT cieco."""
from __future__ import annotations

import unittest

from studio.services import exclusion_registry as EX
from studio.services import rastrello_service as RST
from studio.services import vocab_blacklist as VB
from studio.services import vocab_service as VS


class TestVocabStructuralCategories(unittest.TestCase):
    def test_classify_single_letters(self) -> None:
        self.assertIn("italian_word", VB.classify_form("a", ["PRE"]))
        self.assertIn("italian_word", VB.classify_form("e", ["CON"]))
        self.assertIn("symbols", VB.classify_form("B"))
        self.assertIn("symbols", VB.classify_form("c"))
        self.assertIn("proper_names", VB.classify_form("B", ["NPR"]))

    def test_proper_names_not_empty(self) -> None:
        pn = VB.forms_for_category("proper_names", limit=50000)
        self.assertGreater(len(pn), 2000)
        cf = {x.casefold() for x in pn}
        self.assertIn("b", cf)
        self.assertIn("mario", cf)

    def test_symbols_include_consonant_letters(self) -> None:
        sym = {x.casefold() for x in VB.forms_for_category("symbols", limit=50000)}
        self.assertIn("b", sym)
        self.assertIn("x", sym)
        self.assertNotIn("a", sym)
        self.assertNotIn("e", sym)

class TestStructuralAppliedMirror(unittest.TestCase):
    def test_single_consonants_black_if_filters_on(self) -> None:
        en = set(RST.get_saved_enabled())
        if "structural_symbols" not in en and "proper_names" not in en:
            self.skipTest("filtri strutturali non ON nel progetto")
        bl = EX.active_form_keys()
        # Dopo apply corretto queste devono essere fuori
        for ch in ("b", "c", "f", "g", "s", "v", "x"):
            self.assertIn(
                ch,
                bl,
                msg=f"consonante {ch!r} ancora fuori blacklist",
            )
        for ch in ("a", "e", "i", "o"):
            page = VS.list_cards(
                "",
                ch,
                limit=20,
                offset=0,
                bl_filter="allowed",
                kind="italian_word",
            )
            forms = {
                (r.get("form") or "").casefold()
                for r in (page.get("rows") or [])
                if len(str(r.get("form") or "")) == 1
            }
            self.assertIn(ch, forms)


if __name__ == "__main__":
    unittest.main()
