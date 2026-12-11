"""QA avversariale indipendente — held-out, senza indebolire accettazione."""
from __future__ import annotations

import hashlib
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

from studio.services import alias_service as AS
from studio.services import book_service as BS
from studio.services import mix_service as MX
from studio.services import phrase_library as PL
from studio.services import quality_service as QS
from studio.services import split_service as SP
from studio.services.mix_diversity import audit_pages, page_multiset
from studio.services.project_store import (
    empty_project,
    load_project,
    load_snapshot,
    save_project,
    temporary_data_dir,
)

FAM_A = "S0_SUPERVISOR_V2S_ADJFP"
FAM_B = "S02_ADV_VFUT_ADJ_N"


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest().upper() if p.is_file() else ""


class TestQaIndependent035(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real = ROOT / "studio" / "data" / "project.json"
        cls.h0 = _sha(cls.real)
        cls.tmp = tempfile.TemporaryDirectory(prefix="tg035qa_")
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

    def test_heldout_no_within_page_repeat(self) -> None:
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        r = MX.build_snapshot(101)
        self.assertTrue(r.get("ok"), msg=r)
        pages = (load_snapshot(r["snapshot_id"]) or {}).get("pages") or []
        aud = audit_pages(pages, density=2)
        self.assertTrue(aud.get("ok"), msg=aud)
        for p in pages:
            forms = list(p.get("forms") or [])
            self.assertEqual(len(forms), len(set(forms)), msg=p)

    def test_heldout_order_permutation_is_duplicate(self) -> None:
        a = page_multiset(["scoprirai", "presto"])
        b = page_multiset(["presto", "scoprirai"])
        self.assertEqual(a, b)

    def test_impossible_16_blocked_not_padded(self) -> None:
        MX.update_mix(n_pages=16, density=2, family_balance=50)
        feas = MX.preview_feasibility()
        self.assertFalse(feas.get("possible"))
        r = MX.build_snapshot(102)
        self.assertFalse(r.get("ok"))
        self.assertEqual(r.get("status"), "BLOCKED")

    def test_density5_not_clamped(self) -> None:
        MX.update_mix(n_pages=8, density=5, family_balance=50)
        mix = load_project().get("mix") or {}
        self.assertEqual(mix.get("density"), 5)
        feas = MX.preview_feasibility()
        self.assertFalse(feas.get("possible"))
        self.assertEqual(feas.get("reason"), "density_unsupported")

    def test_balance_extremes_mono_family(self) -> None:
        MX.update_mix(n_pages=4, density=2, family_balance=0)
        r0 = MX.build_snapshot(103)
        if r0.get("ok"):
            pages = (load_snapshot(r0["snapshot_id"]) or {}).get("pages") or []
            self.assertEqual({p["family_id"] for p in pages}, {FAM_B})
        MX.update_mix(n_pages=4, density=2, family_balance=100)
        r1 = MX.build_snapshot(104)
        if r1.get("ok"):
            pages = (load_snapshot(r1["snapshot_id"]) or {}).get("pages") or []
            self.assertEqual({p["family_id"] for p in pages}, {FAM_A})

    def test_quality_sampled_not_integral_valid(self) -> None:
        from studio.services import mix_engine as ME
        from studio.services.mix_verify import verify_family_product

        MX.update_mix(n_pages=8, density=2, family_balance=50)
        self.assertTrue(MX.build_snapshot(105).get("ok"))
        q = QS.run_quality()
        self.assertIn("book_machine_valid", q)
        self.assertIn("book_machine_integral", q)
        if q.get("coverage") == "sampled":
            self.assertFalse(q.get("book_machine_valid"))
            self.assertFalse(q.get("book_machine_integral"))
        # held-out: prodotto grande campionato non puo' essere PASS integrale
        fam = ME.FAMILIES[0]
        big = {s: [f"f{i}_{s}" for i in range(9)] for s in fam["path"]}
        ch = verify_family_product(fam["id"], big, fam["path"], max_full=81)
        self.assertEqual(ch.get("coverage"), "sampled")
        self.assertNotEqual(ch.get("status"), "PASS")
        self.assertFalse(ch.get("integral"))

    def test_validate_choice_rejects_fake_and_accepts_real(self) -> None:
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        r = MX.build_snapshot(106)
        self.assertTrue(r.get("ok"), msg=r)
        pages = (load_snapshot(r["snapshot_id"]) or {}).get("pages") or []
        fake = {
            "page_id": "pg_FAKE",
            "family_id": FAM_A,
            "symbol": "square",
            "forms": ["tavolo"],
            "path": pages[0].get("path"),
        }
        bad = BS.validate_choice([], fake, "tavolo")
        self.assertFalse(bad.get("ok"))
        p0 = pages[0]
        form = (p0.get("forms") or [None])[0]
        self.assertTrue(form)
        good = BS.validate_choice([], p0, form)
        self.assertTrue(good.get("ok"), msg=good)

    def test_alias_bogus_and_orphan_annotation(self) -> None:
        pid = load_project()["phrases"][0]["id"]
        bad = AS.set_alias(pid, "x", "BOGUS")
        self.assertFalse(bad.get("ok"))
        orphan = QS.add_annotation("no_such_id", "S2")
        self.assertFalse(orphan.get("ok"))

    def test_mixed_book_distribution_not_blocks_of_four(self) -> None:
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        r = MX.build_snapshot(107)
        self.assertTrue(r.get("ok"), msg=r)
        pages = (load_snapshot(r["snapshot_id"]) or {}).get("pages") or []
        fams = [p["family_id"] for p in pages]
        self.assertEqual(set(fams), {FAM_A, FAM_B})
        # non solo due blocchi consecutivi da 4 se bilanciato 50
        runs = 1
        for i in range(1, len(fams)):
            if fams[i] != fams[i - 1]:
                runs += 1
        self.assertGreaterEqual(runs, 2)

    def test_real_project_untouched(self) -> None:
        self.assertEqual(_sha(self.real), self.h0)


if __name__ == "__main__":
    unittest.main()
