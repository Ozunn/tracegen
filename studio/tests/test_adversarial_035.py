"""Audit avversariale 035 REV.B — controesempi e falsi PASS."""
from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services import alias_service as AS
from studio.services import mix_service as MX
from studio.services import phrase_library as PL
from studio.services import quality_service as QS
from studio.services import split_service as SP
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
)


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper() if p.is_file() else "MISSING"


class TestAdversarial035(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real = ROOT / "studio" / "data" / "project.json"
        cls.h0 = _sha(cls.real)
        cls.tmp = tempfile.TemporaryDirectory(prefix="tg035a_")
        cls.cm = temporary_data_dir(Path(cls.tmp.name))
        cls.cm.__enter__()
        save_project(empty_project())
        PL.import_paths([str(ROOT / "studio" / "data" / "sample_phrases.txt")])
        AS.auto_draft_missing(80)
        SP.rebuild_tokens(only_approved=False)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.cm.__exit__(None, None, None)
        cls.tmp.cleanup()
        assert _sha(cls.real) == cls.h0

    def test_pages_n_equals_requested_not_ge8(self) -> None:
        # 16 pagine con sample e densita' 2 e' insufficiente: BLOCKED onesto
        MX.update_mix(n_pages=16, density=2, family_balance=50)
        blocked = MX.build_snapshot(70)
        self.assertFalse(blocked.get("ok"))
        self.assertEqual(blocked.get("status"), "BLOCKED")
        # configurazione fattibile: pagine == richieste esatte
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        r = MX.build_snapshot(71)
        self.assertTrue(r.get("ok"), msg=r)
        self.assertEqual(r.get("pages_n"), 8)

    def test_quality_ok_not_enough_without_book_machine_valid(self) -> None:
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        self.assertTrue(MX.build_snapshot(71).get("ok"))
        q = QS.run_quality()
        self.assertTrue(q.get("ok"))
        self.assertIn("book_machine_valid", q)
        self.assertIn("fail", q)
        # ok non implica certificazione
        self.assertFalse(q.get("CERTIFIED_BOOK"))

    def test_only_approved_excludes_bozza_silent(self) -> None:
        proj = load_project()
        for p in proj["phrases"]:
            a = proj["aliases"].get(p["id"]) or {}
            AS.set_alias(p["id"], a.get("alias") or "x", "BOZZA")
        r = SP.rebuild_tokens(only_approved=True)
        self.assertEqual(r.get("n_tokens"), 0)
        self.assertGreater(r.get("skipped_non_approved") or 0, 0)
        # ripristina pool per gli altri test della classe
        SP.rebuild_tokens(only_approved=False)

    def test_impossible_mix_has_alternatives(self) -> None:
        MX.update_mix(n_pages=12, density=2, family_balance=50)
        f = MX.preview_feasibility()
        self.assertFalse(f.get("possible"))
        self.assertTrue(f.get("alternatives"))

    def test_no_noun_fallback_on_verb_page(self) -> None:
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        r = MX.build_snapshot(72)
        self.assertTrue(r.get("ok"), msg=r)
        from studio.services.project_store import load_snapshot

        pages = (load_snapshot(r["snapshot_id"]) or {}).get("pages") or []
        for p in pages:
            if p.get("symbol") == "square" and p.get("family_id", "").startswith("S0_"):
                # forme devono passare lock VERB, non essere sostantivi random
                for form in p.get("forms") or []:
                    self.assertNotIn(form, {"memorie", "parole", "tracce", "radici"})


if __name__ == "__main__":
    unittest.main()
