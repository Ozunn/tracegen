"""Test pipeline Editorial Studio 035 (isolamento totale dal progetto autore)."""
from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from studio.services import alias_service as AS
from studio.services import book_service as BS
from studio.services import mix_service as MX
from studio.services import phrase_library as PL
from studio.services import quality_service as QS
from studio.services import split_service as SP
from studio.services.project_store import (
    empty_project,
    load_project,
    project_path,
    save_project,
    temporary_data_dir,
)


def _sha_file(path: Path) -> str:
    if not path.is_file():
        return "MISSING"
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


class TestPipeline035(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls._real_project = ROOT / "studio" / "data" / "project.json"
        cls._hash_before = _sha_file(cls._real_project)
        cls._tmpdir = tempfile.TemporaryDirectory(prefix="tg035_")
        cls._td = Path(cls._tmpdir.name)
        cls._cm = temporary_data_dir(cls._td)
        cls._cm.__enter__()
        save_project(empty_project())
        sample = ROOT / "studio" / "data" / "sample_phrases.txt"
        cls.imp = PL.import_paths([str(sample)])

    @classmethod
    def tearDownClass(cls) -> None:
        cls._cm.__exit__(None, None, None)
        cls._tmpdir.cleanup()
        after = _sha_file(cls._real_project)
        assert after == cls._hash_before, "test ha alterato project.json reale"

    def test_p1_import(self) -> None:
        self.assertTrue(self.imp.get("ok"))
        self.assertGreaterEqual(self.imp.get("added") or 0, 15)
        rows = PL.list_phrases("")
        self.assertGreaterEqual(len(rows), 15)
        self.assertTrue(all(r.get("id") for r in rows))
        self.assertNotEqual(project_path(), ROOT / "studio" / "data" / "project.json")

    def test_p2_alias_batch_roundtrip(self) -> None:
        d = AS.auto_draft_missing(40)
        self.assertTrue(d.get("ok"))
        out = self._td / "alias_batch.jsonl"
        AS.export_batch_jsonl(str(out))
        r = AS.import_batch_jsonl(str(out))
        self.assertTrue(r.get("ok"))
        pairs = AS.pairs("")
        self.assertTrue(any(p.get("linked") for p in pairs))

    def test_p3_split_only_approved_excludes_bozza(self) -> None:
        AS.auto_draft_missing(40)
        proj = load_project()
        # approva solo 2 alias
        approved_ids = []
        for i, p in enumerate(proj["phrases"][:2]):
            AS.set_alias(p["id"], (proj["aliases"].get(p["id"]) or {}).get("alias") or "prova", "APPROVATO_AUTORE")
            approved_ids.append(p["id"])
        r_all = SP.rebuild_tokens(only_approved=False)
        r_appr = SP.rebuild_tokens(only_approved=True)
        self.assertTrue(r_appr.get("ok"))
        self.assertLess(r_appr.get("n_tokens") or 0, r_all.get("n_tokens") or 0)
        tokens = SP.list_tokens()
        self.assertTrue(all(t.get("alias_status") in {"APPROVATO_AUTORE", "APPROVATO"} for t in tokens))
        # ripristina pool per mix: usa bozze in modo sperimentale
        SP.rebuild_tokens(only_approved=False)

    def test_p4_mix_pages_and_density(self) -> None:
        AS.auto_draft_missing(80)
        SP.rebuild_tokens(only_approved=False)
        # A: due configurazioni fattibili con pagine diverse
        from studio.services.project_store import load_snapshot
        from studio.services.mix_diversity import audit_pages

        # A: due configurazioni fattibili con pagine diverse (8 vs 4 monofamiglia)
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        f8 = MX.preview_feasibility()
        self.assertTrue(f8.get("possible"), msg=f8)
        s8 = MX.build_snapshot(35)
        self.assertTrue(s8.get("ok"), msg=s8)
        self.assertEqual(s8.get("pages_n"), 8)

        MX.update_mix(n_pages=4, density=2, family_balance=0)
        f4 = MX.preview_feasibility()
        self.assertTrue(f4.get("possible"), msg=f4)
        s4 = MX.build_snapshot(36)
        self.assertTrue(s4.get("ok"), msg=s4)
        self.assertEqual(s4.get("pages_n"), 4)

        # B: densita' cambia parole/pagina (1 vs 2) senza padding
        MX.update_mix(n_pages=8, density=1, family_balance=50)
        s1 = MX.build_snapshot(37)
        self.assertTrue(s1.get("ok"), msg=s1)
        pages1 = (load_snapshot(s1["snapshot_id"]) or {}).get("pages") or []
        self.assertEqual({len(p.get("forms") or []) for p in pages1}, {1})
        self.assertTrue(audit_pages(pages1, density=1).get("ok"))

        MX.update_mix(n_pages=8, density=2, family_balance=50)
        s2 = MX.build_snapshot(38)
        self.assertTrue(s2.get("ok"), msg=s2)
        pages2 = (load_snapshot(s2["snapshot_id"]) or {}).get("pages") or []
        self.assertEqual({len(p.get("forms") or []) for p in pages2}, {2})

        # C: bilanciamento 0 vs 100 cambia famiglia
        MX.update_mix(n_pages=4, density=2, family_balance=100)
        s_a = MX.build_snapshot(39)
        pages_a = (load_snapshot(s_a["snapshot_id"]) or {}).get("pages") or []
        self.assertEqual({p["family_id"] for p in pages_a}, {"S0_SUPERVISOR_V2S_ADJFP"})

        # D: impossibile onesto (16 pagine; densita' 5 = pool; densita' 9 = fuori range)
        MX.update_mix(n_pages=16, density=2, family_balance=50)
        bad16 = MX.preview_feasibility()
        self.assertFalse(bad16.get("possible"))
        self.assertTrue(bad16.get("alternatives") or bad16.get("bottlenecks"))
        MX.update_mix(n_pages=8, density=5, family_balance=50)
        bad5 = MX.preview_feasibility()
        self.assertFalse(bad5.get("possible"))
        self.assertNotEqual(bad5.get("reason"), "density_unsupported")
        MX.update_mix(n_pages=8, density=9, family_balance=50)
        bad9 = MX.preview_feasibility()
        self.assertFalse(bad9.get("possible"))
        self.assertEqual(bad9.get("reason"), "density_unsupported")

        # E: seed riproducibile
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        a = MX.build_snapshot(41)
        b = MX.build_snapshot(41)
        pa = (load_snapshot(a["snapshot_id"]) or {}).get("pages")
        pb = (load_snapshot(b["snapshot_id"]) or {}).get("pages")
        self.assertEqual(
            [(p["symbol"], tuple(p["forms"])) for p in pa],
            [(p["symbol"], tuple(p["forms"])) for p in pb],
        )
        fams = {p["family_id"] for p in pa}
        self.assertEqual(len(fams), 2)
        self.assertTrue(s8.get("CURRENT_UNCHANGED"))
        self.assertTrue(audit_pages(pa, density=2).get("ok"))

    def test_p5_quality(self) -> None:
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        if not MX.preview_feasibility().get("possible"):
            self.skipTest("need mix")
        snap = MX.build_snapshot(35)
        if not snap.get("ok"):
            self.skipTest("snapshot fail")
        q = QS.run_quality()
        self.assertTrue(q.get("ok"), msg=q)
        self.assertFalse(q.get("CERTIFIED_BOOK"))
        self.assertIn("checks", q)
        self.assertIn("pass_machine", q)
        self.assertIn("book_machine_valid", q)
        # quality.ok non implica libro valido: campo dedicato
        self.assertIsInstance(q.get("book_machine_valid"), bool)

    def test_p6_book_and_current(self) -> None:
        h0 = BS.current_hash()
        book = BS.load_book_pages()
        self.assertEqual(h0, BS.current_hash())
        if book.get("ok"):
            pages = book["pages"]
            self.assertGreaterEqual(len(pages), 4)
            p0 = next(p for p in pages if p["symbol"] == p["path"][0])
            ok = BS.validate_choice([], p0, p0["forms"][0])
            self.assertTrue(ok.get("ok"), msg=ok)
        promo = BS.promote_current_blocked()
        self.assertTrue(promo.get("blocked"))
        self.assertEqual(h0, BS.current_hash())

    def test_real_project_untouched(self) -> None:
        self.assertEqual(_sha_file(self._real_project), self._hash_before)

    def test_no_legacy_main_import(self) -> None:
        main_txt = (ROOT / "app" / "main.py").read_text(encoding="utf-8")
        self.assertNotIn("SymbolicLabView", main_txt)
        self.assertNotIn("from app.shell", main_txt)
        self.assertIn("studio.main", main_txt)


if __name__ == "__main__":
    unittest.main()
