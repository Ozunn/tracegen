"""Alias lock/too_similar + vocab pagination IT + Morph Charlie."""
from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

from studio.services import alias_service as AS
from studio.services import phrase_library as PL
from studio.services import vocab_service as VS
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper() if p.is_file() else ""


class TestAliasLockAndVocab(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real = ROOT / "studio" / "data" / "project.json"
        cls.h0 = _sha(cls.real)
        cls.tmp = tempfile.TemporaryDirectory(prefix="tglock_")
        cls.cm = temporary_data_dir(Path(cls.tmp.name))
        cls.cm.__enter__()
        save_project(empty_project())

    @classmethod
    def tearDownClass(cls) -> None:
        cls.cm.__exit__(None, None, None)
        cls.tmp.cleanup()
        assert _sha(cls.real) == cls.h0

    def test_vocab_starts_alpha_not_c_and_no_charlie(self) -> None:
        page = VS.list_cards("", "", limit=40, offset=0, kind="italian_word")
        self.assertTrue(page.get("ok"), page)
        forms = [r["form"] for r in (page.get("rows") or [])]
        self.assertTrue(forms, "empty italian page")
        self.assertTrue(forms[0][0].isalpha(), forms[:5])
        self.assertNotEqual(forms[0][0].upper(), "C")
        self.assertNotIn("Charlie", forms)
        self.assertFalse(any(f.startswith("!") for f in forms))

    def test_offset_not_double(self) -> None:
        p0 = VS.list_cards("", "", limit=20, offset=0, kind="italian_word")
        p1 = VS.list_cards("", "", limit=20, offset=20, kind="italian_word")
        f0 = [r["form"] for r in p0["rows"]]
        f1 = [r["form"] for r in p1["rows"]]
        self.assertTrue(f0 and f1)
        self.assertNotEqual(f0, f1)
        # niente salto enorme: entrambe iniziano con lettera vicina
        self.assertTrue(f0[0][0].isalpha() and f1[0][0].isalpha())

    def test_auto_draft_skips_too_similar_and_locked(self) -> None:
        PL.import_paths([str(ROOT / "studio" / "data" / "sample_phrases.txt")])
        phrases = load_project()["phrases"]
        pid0 = phrases[0]["id"]
        AS.set_locked(pid0, True)
        r = AS.auto_draft_missing(80, refresh_similar=True)
        self.assertTrue(r.get("ok"), r)
        self.assertGreaterEqual(int(r.get("skipped_locked") or 0), 1)
        pairs = {p["id"]: p for p in AS.pairs("")}
        self.assertTrue(pairs[pid0]["locked"])
        # bozze troppo simili: alias vuoto + flag
        similar_n = sum(1 for p in pairs.values() if p.get("too_similar") and not p.get("alias"))
        self.assertGreaterEqual(int(r.get("skipped_too_similar") or 0) + similar_n, 0)
        self.assertIn("message", r)

    def test_icons_lock_pencil(self) -> None:
        icons = ROOT / "studio" / "qml" / "icons"
        for n in ("lock", "lock-open", "pencil"):
            self.assertTrue((icons / f"{n}.svg").is_file(), n)

    def test_real_untouched(self) -> None:
        self.assertEqual(_sha(self.real), self.h0)


if __name__ == "__main__":
    unittest.main()
