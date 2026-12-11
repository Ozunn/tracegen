"""Verifica servizi GUI follow-up: catalogo, vocab, prefs, seed, KDP, alias."""
from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

from studio.services import alias_service as AS
from studio.services import kdp_layout as KDP
from studio.services import mix_service as MX
from studio.services import source_catalog as SC
from studio.services import split_service as SP
from studio.services import ui_prefs as UP
from studio.services import vocab_service as VS
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper() if p.is_file() else ""


class TestGuiUxFollowup(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real = ROOT / "studio" / "data" / "project.json"
        cls.h0 = _sha(cls.real)
        cls.tmp = tempfile.TemporaryDirectory(prefix="tgux_")
        cls.cm = temporary_data_dir(Path(cls.tmp.name))
        cls.cm.__enter__()
        save_project(empty_project())

    @classmethod
    def tearDownClass(cls) -> None:
        cls.cm.__exit__(None, None, None)
        cls.tmp.cleanup()
        assert _sha(cls.real) == cls.h0

    def test_catalog_and_seed(self) -> None:
        cat = SC.list_sources()
        self.assertTrue(cat.get("ok"))
        self.assertGreaterEqual(len(cat.get("rows") or []), 1)
        row = (cat.get("rows") or [])[0]
        self.assertIn("path", row)
        self.assertIn("provenance", row)
        seeded = SC.ensure_seeded_if_empty()
        self.assertTrue(seeded.get("ok"))
        phrases = load_project().get("phrases") or []
        self.assertGreater(len(phrases), 0)
        self.assertTrue(phrases[0].get("source_path") or phrases[0].get("provenance"))

    def test_ui_prefs_persist_and_reset(self) -> None:
        UP.update_prefs({"library": {"search": "ciao", "selected_id": "x"}})
        prefs = UP.get_prefs()
        self.assertEqual(prefs["library"]["search"], "ciao")
        UP.reset_prefs()
        prefs2 = UP.get_prefs()
        self.assertEqual(prefs2["library"]["search"], "")

    def test_vocab_morphit_paginated(self) -> None:
        st = VS.stats()
        self.assertTrue(st.get("ok"), st)
        self.assertGreater(int(st.get("forms_distinct") or 0), 1000)
        page = VS.list_cards("", "a", limit=40, offset=0)
        self.assertTrue(page.get("ok"))
        self.assertGreater(len(page.get("rows") or []), 0)
        self.assertLessEqual(len(page["rows"]), 40)

    def test_vocab_blacklist_filters_split(self) -> None:
        SC.import_all_validated()
        AS.auto_draft_missing(80)
        SP.rebuild_tokens(only_approved=False)
        toks = load_project().get("tokens") or []
        if not toks:
            self.skipTest("no tokens")
        form = toks[0].get("form") or ""
        self.assertTrue(form)
        VS.set_list_membership(form, black=True)
        SP.rebuild_tokens(only_approved=False)
        forms = {t.get("form", "").lower() for t in load_project().get("tokens") or []}
        self.assertNotIn(form.lower(), forms)

    def test_alias_too_similar_flag(self) -> None:
        SC.import_all_validated()
        r = AS.auto_draft_missing(30, refresh_similar=True)
        self.assertTrue(r.get("ok"))
        pairs = AS.pairs("")
        self.assertGreater(len(pairs), 0)
        for p in pairs:
            self.assertIn("too_similar", p)
            self.assertIn("source_path", p)

    def test_kdp_presets_and_budget(self) -> None:
        presets = KDP.list_presets()
        self.assertTrue(presets.get("ok"))
        self.assertGreaterEqual(len(presets.get("presets") or []), 5)
        b = KDP.estimate_budget("kdp_6x9", 100)
        self.assertTrue(b.get("ok"))
        self.assertEqual(b["margins_in"]["outside"], 0.25)
        self.assertEqual(b["margins_in"]["gutter"], 0.375)
        b2 = KDP.estimate_budget("kdp_6x9", 200)
        self.assertEqual(b2["margins_in"]["gutter"], 0.5)

    def test_mix_limits_200_and_density_8(self) -> None:
        SC.import_all_validated()
        AS.auto_draft_missing(200)
        SP.rebuild_tokens(only_approved=False)
        MX.update_mix(
            n_pages=200,
            density=8,
            verb_bias=25,
            adv_bias=25,
            adj_bias=25,
            noun_bias=25,
            family_balance=50,
        )
        feas = MX.preview_feasibility()
        # densita' 8 ammessa dal motore (pool insufficiente = BLOCKED onesto, non density_unsupported)
        self.assertNotEqual(feas.get("reason"), "density_unsupported")
        self.assertNotEqual(feas.get("reason"), "n_pages_max")
        MX.update_mix(
            n_pages=8,
            density=2,
            verb_bias=25,
            adv_bias=25,
            adj_bias=25,
            noun_bias=25,
            family_balance=50,
        )

    def test_real_untouched(self) -> None:
        self.assertEqual(_sha(self.real), self.h0)


if __name__ == "__main__":
    unittest.main()
