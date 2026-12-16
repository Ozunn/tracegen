"""Le pagine a schermo sono il raster dello stesso PDF."""
from __future__ import annotations

from pathlib import Path

import fitz

from studio.services.oracle_24_view import DPI, copy_pdf, ensure_sheets, libro_payload


def test_screen_pages_match_the_pdf_and_stay_diagnostic(tmp_path: Path):
    sheets = ensure_sheets()
    assert sheets["ok"] is True
    assert len(sheets["paths"]) == 100
    with fitz.open(sheets["pdf"]) as doc:
        assert len(doc) == 100
        fresh = doc[28].get_pixmap(dpi=DPI, alpha=False)
    shown = fitz.Pixmap(str(sheets["paths"][28]))
    assert shown.samples == fresh.samples
    book = libro_payload()
    assert book["ok"] is True
    assert book["diagnostic"] is True
    assert book["approved"] is False
    assert book["certified"] is False
    assert book["pages_n"] == 100
    assert book["pdf_sha256"] == sheets["sha256"]
    copied = copy_pdf(str(tmp_path / "libro.pdf"))
    assert copied["ok"] is True
    assert copied["pdf_sha256"] == sheets["sha256"]
    assert Path(copied["path"]).read_bytes() == sheets["pdf"].read_bytes()
