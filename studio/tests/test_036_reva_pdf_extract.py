"""PDF A5: estrazione Unicode completa (PyMuPDF) dopo export QPdfWriter."""
from __future__ import annotations

import hashlib
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

try:
    import fitz
except ImportError:
    fitz = None

from studio.services.pdf_export import export_snapshot_pdf
from studio.services.project_store import empty_project, load_project, save_project, temporary_data_dir, write_snapshot


def _sha(path: Path) -> str:
    if not path.is_file():
        return "MISSING"
    return hashlib.sha256(path.read_bytes()).hexdigest().upper()


def _page_words(pdf: Path, page_idx: int) -> list[str]:
    assert fitz is not None
    page = fitz.open(pdf)[page_idx]
    return [w[4] for w in page.get_text("words")]


@unittest.skipIf(fitz is None, "pymupdf non installato")
class Test036RevaPdfExtract(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.real = ROOT / "studio" / "data" / "project.json"
        cls.h0 = _sha(cls.real)
        cls.tmp = tempfile.TemporaryDirectory(prefix="tg036pdf_")
        cls.td = Path(cls.tmp.name)
        cls.cm = temporary_data_dir(cls.td)
        cls.cm.__enter__()
        save_project(empty_project())
        forms_a = ["metti", "senti", "così", "però"]
        forms_b = ["indifferenti", "grammaticali", "vacuità", "trinità"]
        pages = []
        for i in range(8):
            pages.append(
                {
                    "page_id": f"p{i + 1}",
                    "symbol": "square",
                    "path": ["square", "circle", "triangle"],
                    "forms": forms_a if i % 2 == 0 else forms_b,
                }
            )
        wr = write_snapshot({"pages": pages, "pages_n": len(pages), "book_valid": True, "status": "EXPERIMENTAL"})
        proj = load_project()
        proj["snapshot_id"] = wr["snapshot_id"]
        save_project(proj)

    @classmethod
    def tearDownClass(cls) -> None:
        cls.cm.__exit__(None, None, None)
        cls.tmp.cleanup()
        assert _sha(cls.real) == cls.h0

    def test_pymupdf_extracts_all_forms_density_ge2(self) -> None:
        out = self.td / "density4.pdf"
        r = export_snapshot_pdf(str(out))
        self.assertTrue(r.get("ok"), msg=r)
        snap = load_project()
        sid = snap.get("snapshot_id")
        self.assertTrue(sid)
        from studio.services.project_store import load_snapshot

        pages = load_snapshot(sid).get("pages") or []
        for i, page in enumerate(pages):
            words = _page_words(out, i)
            joined = " ".join(words)
            for form in page.get("forms") or []:
                self.assertIn(
                    form,
                    joined,
                    msg=f"pagina {i + 1} manca {form!r}; words={words!r}",
                )


if __name__ == "__main__":
    unittest.main()