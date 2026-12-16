"""Prove rastrello v2: albero, oscenita, imperativo/imperfetto."""
from __future__ import annotations

import unittest

from studio.services import rastrello_morph as RM
from studio.services import rastrello_service as RST
from studio.services import rastrello_tree as RT


class TestRastrelloTreeV2(unittest.TestCase):
    def setUp(self) -> None:
        RST.clear_cache()
        RM.load_obscenity_forms.cache_clear()

    def test_registry_tree(self) -> None:
        gui = RST.list_filters_for_gui()
        self.assertTrue(gui.get("ok"), gui)
        self.assertGreaterEqual(gui.get("n_checkable") or 0, 15)
        roots = [t.get("label_it") for t in (gui.get("tree") or [])]
        self.assertIn("Forme verbali", roots)
        self.assertIn("Registro e decoro", roots)

    def test_search_suggest(self) -> None:
        gui = RST.list_filters_for_gui(query="oscen")
        labels = [s.get("label_it") for s in (gui.get("suggestions") or [])]
        self.assertTrue(any("Oscen" in (x or "") for x in labels), labels)

    def test_obscenity_and_imperative_engines(self) -> None:
        obs = RM.forms_obscenity()
        self.assertGreater(len(obs), 50)
        impr = RM.forms_matching_tag(
            include_substrings=["impr"],
            exclude_substrings=["impf"],
            limit=200,
        )
        self.assertGreater(len(impr), 20)
        prev = RST.preview_rastrello(["lexicon_obscenity", "morph_verb_imperative"])
        self.assertTrue(prev.get("ok"), prev)
        self.assertGreaterEqual(prev.get("filters_on") or 0, 1)

    def test_truncated_forms_engine(self) -> None:
        RM._truncated_forms_cached.cache_clear()
        trunc = {x.casefold() for x in RM.forms_truncated()}
        self.assertIn("abbondan", trunc)
        self.assertIn("mangiar", trunc)
        self.assertIn("mangeran", trunc)
        self.assertIn("andran", trunc)
        self.assertIn("consumeron", trunc)
        self.assertIn("presenton", trunc)
        self.assertNotIn("film", trunc)
        self.assertNotIn("abbondano", trunc)
        self.assertNotIn("mangeranno", trunc)
        esco = {x.casefold() for x in RM.forms_adj_esco()}
        self.assertIn("andreotteschi", esco)
        self.assertIn("andreotteschissima", esco)
        rows = {r["filter_id"]: r for r in (RST.list_filters_for_gui().get("rows") or [])}
        meta = rows.get("morph_truncated") or {}
        self.assertTrue(meta.get("implemented"))
        self.assertTrue(meta.get("default_enabled") or meta.get("enabled"))
        RST.clear_cache()
        prev = RST.preview_rastrello(["morph_truncated"])
        self.assertTrue(prev.get("ok"), prev)
        self.assertGreaterEqual(prev.get("filters_on") or 0, 1)

    def test_letters(self) -> None:
        rows = RST.list_filters_for_gui().get("rows") or []
        letters = RT.letters_available(rows)
        self.assertIn("O", letters)
        self.assertIn("I", letters)

    def test_flat_tree_no_overlap_shape(self) -> None:
        gui = RST.list_filters_for_gui()
        flat = gui.get("flat") or []
        self.assertGreater(len(flat), 10)
        kinds = {r.get("row_kind") for r in flat}
        self.assertIn("group", kinds)
        self.assertIn("leaf", kinds)
        depths = [int(r.get("depth") or 0) for r in flat]
        self.assertGreater(max(depths), 0)


if __name__ == "__main__":
    unittest.main()
