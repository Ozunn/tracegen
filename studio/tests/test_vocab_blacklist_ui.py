"""Blacklist-only, seed rumore, esclusione Spezza, conflitto Mix."""
from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

from studio.services import alias_service as AS
from studio.services import mix_service as MX
from studio.services import phrase_library as PL
from studio.services import source_catalog as SC
from studio.services import split_service as SP
from studio.services import vocab_blacklist as VB
from studio.services import vocab_service as VS
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper() if p.is_file() else ""


class TestVocabBlacklist(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real = ROOT / "studio" / "data" / "project.json"
        cls.h0 = _sha(cls.real)
        cls.tmp = tempfile.TemporaryDirectory(prefix="tgbl_")
        cls.cm = temporary_data_dir(Path(cls.tmp.name))
        cls.cm.__enter__()
        save_project(empty_project())

    @classmethod
    def tearDownClass(cls) -> None:
        cls.cm.__exit__(None, None, None)
        cls.tmp.cleanup()
        assert _sha(cls.real) == cls.h0

    def test_morphit_not_only_italian_book_words(self) -> None:
        st = VS.stats()
        self.assertTrue(st.get("ok"), st)
        self.assertIn("italian_note", st)
        self.assertGreater(int(st.get("npr_forms") or 0), 100)
        page = VS.list_cards("", "!", limit=40, offset=0)
        self.assertTrue(page.get("ok"))
        # simboli presenti nel lessico Morph-it
        kinds = []
        for r in page.get("rows") or []:
            kinds.extend(r.get("kinds") or [])
        self.assertTrue(
            any(k in kinds for k in ("symbols", "emoticons", "special")),
            msg=kinds[:20],
        )

    def test_seed_and_category_blacklist(self) -> None:
        VS.clear_lists()
        r = VS.ensure_seeded_blacklist()
        self.assertTrue(r.get("ok"), r)
        self.assertTrue(r.get("seeded"), r)
        n0 = len(load_project()["vocabulary"]["blacklist"])
        self.assertGreater(n0, 10)
        cat = VB.apply_category("symbols", enable=True)
        self.assertTrue(cat.get("ok"), cat)
        page = VS.list_cards("", "", limit=40, offset=0, bl_filter="blacklisted")
        self.assertGreater(len(page.get("rows") or []), 0)
        self.assertEqual(int(page.get("filter_n") or 0), len(load_project()["vocabulary"]["blacklist"]))
        # anche con kind italiano il filtro Blacklist non deve svuotarsi del tutto
        # (seed contiene simboli/NPR: senza bypass resterebbe vuoto)
        page_it = VS.list_cards(
            "", "", limit=40, offset=0, bl_filter="blacklisted", kind="italian_word"
        )
        page_all = VS.list_cards(
            "", "", limit=40, offset=0, bl_filter="blacklisted", kind=""
        )
        self.assertGreater(len(page_all.get("rows") or []), 0)
        self.assertGreaterEqual(int(page_all.get("filter_n") or 0), int(page_it.get("filter_n") or 0))

    def test_blacklist_excludes_from_split(self) -> None:
        PL.import_paths([str(ROOT / "studio" / "data" / "sample_phrases.txt")])
        AS.auto_draft_missing(40)
        VS.clear_lists()
        SP.rebuild_tokens(only_approved=False)
        toks = load_project().get("tokens") or []
        self.assertTrue(toks)
        form = toks[0]["form"]
        VS.set_list_membership(form, black=True)
        r = SP.rebuild_tokens(only_approved=False)
        self.assertGreaterEqual(int(r.get("skipped_blacklist") or 0), 1)
        forms = {t.get("form", "").lower() for t in load_project().get("tokens") or []}
        self.assertNotIn(form.lower(), forms)

    def test_whitelist_disabled(self) -> None:
        r = VS.set_list_membership("prova", white=True)
        self.assertEqual(load_project()["vocabulary"].get("whitelist"), [])
        self.assertTrue(r.get("ok"))

    def test_icons_present(self) -> None:
        icons = ROOT / "studio" / "qml" / "icons"
        needed = ["ban", "folder", "play", "refresh-cw", "panel-right-open", "trash-2"]
        for n in needed:
            self.assertTrue((icons / f"{n}.svg").is_file(), n)

    def test_real_untouched(self) -> None:
        self.assertEqual(_sha(self.real), self.h0)


if __name__ == "__main__":
    unittest.main()
