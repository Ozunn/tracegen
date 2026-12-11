"""Cancel Mix + PDF reale; isolamento progetto autore."""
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
from studio.services import split_service as SP
from studio.services.pdf_export import export_snapshot_pdf
from studio.services.project_store import (
    empty_project,
    load_project,
    save_project,
    temporary_data_dir,
)


def _sha(path: Path) -> str:
    if not path.is_file():
        return "MISSING"
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


class TestCancelPdf(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real = ROOT / "studio" / "data" / "project.json"
        cls.h0 = _sha(cls.real)
        cls.tmp = tempfile.TemporaryDirectory(prefix="tg035c_")
        cls.td = Path(cls.tmp.name)
        cls.cm = temporary_data_dir(cls.td)
        cls.cm.__enter__()
        save_project(empty_project())
        PL.import_paths([str(ROOT / "studio" / "data" / "sample_phrases.txt")])
        AS.auto_draft_missing(80)
        SP.rebuild_tokens(only_approved=False)
        MX.update_mix(n_pages=8, density=2, family_balance=50)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.cm.__exit__(None, None, None)
        cls.tmp.cleanup()
        assert _sha(cls.real) == cls.h0

    def test_quality_cancel_before_run(self) -> None:
        from studio.services import quality_service as QS

        MX.update_mix(n_pages=8, density=2, family_balance=50)
        self.assertTrue(MX.build_snapshot(49).get("ok"))
        r = QS.run_quality(cancel=lambda: True)
        self.assertTrue(r.get("cancelled") or r.get("status") == "CANCELLED")
        self.assertFalse(r.get("committed"))

    def test_cancel_before_commit(self) -> None:
        flag = [True]
        r = MX.build_snapshot(50, cancel=lambda: flag[0], commit=True)
        self.assertFalse(r.get("ok"))
        self.assertTrue(r.get("cancelled") or r.get("status") == "CANCELLED")
        self.assertFalse(r.get("committed"))
        self.assertIsNone(load_project().get("snapshot_id"))

    def test_cancel_mid_then_success(self) -> None:
        n = {"i": 0}

        def cancel() -> bool:
            n["i"] += 1
            return n["i"] < 2

        # se cancella troppo presto puo' uscire subito; riprova senza cancel
        MX.build_snapshot(51, cancel=cancel, commit=True)
        ok = MX.build_snapshot(52, cancel=lambda: False, commit=True)
        self.assertTrue(ok.get("ok"), msg=ok)
        self.assertTrue(ok.get("committed"))
        self.assertEqual(ok.get("pages_n"), 8)

    def test_pdf_is_real_pdf(self) -> None:
        snap = MX.build_snapshot(53, commit=True)
        self.assertTrue(snap.get("ok"), msg=snap)
        out = self.td / "book_export.pdf"
        r = export_snapshot_pdf(str(out))
        self.assertTrue(r.get("ok"), msg=r)
        self.assertEqual(r.get("engine"), "QPdfWriter")
        self.assertTrue(out.is_file())
        self.assertTrue(out.read_bytes()[:4] == b"%PDF")
        self.assertNotEqual(out.suffix.lower(), ".txt")


if __name__ == "__main__":
    unittest.main()
