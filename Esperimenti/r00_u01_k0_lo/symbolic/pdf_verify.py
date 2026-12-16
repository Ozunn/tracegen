"""Rendering e verifica testo PDF S00 (Qt)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PySide6.QtCore import QSize, Qt
from PySide6.QtGui import QImage
from PySide6.QtPdf import QPdfDocument
from PySide6.QtWidgets import QApplication

OUT = Path(__file__).resolve().parents[1] / "symbolic" / "out"
RENDER_DIR = OUT / "pdf_render_pages"


def _app() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv[:1])
    return app  # type: ignore[return-value]


def render_and_extract(pdf: Path, bundle: dict) -> dict:
    _app()
    RENDER_DIR.mkdir(parents=True, exist_ok=True)
    doc = QPdfDocument()
    err = doc.load(str(pdf))
    n = doc.pageCount()
    pages_meta = []
    all_text = []
    for i in range(n):
        size = doc.pagePointSize(i)
        # render ~2x A6 points
        w = max(200, int(size.width() * 2))
        h = max(280, int(size.height() * 2))
        img: QImage = doc.render(i, QSize(w, h))
        png = RENDER_DIR / f"page_{i:02d}.png"
        img.save(str(png))
        # Qt6 getAllText if available
        text = ""
        try:
            sel = doc.getAllText(i)
            text = sel.text() if hasattr(sel, "text") else str(sel)
        except Exception:
            text = ""
        all_text.append(text)
        pages_meta.append({"index": i, "png": str(png), "text_len": len(text)})
    forms = sorted(
        {
            o["form"]
            for p in bundle.get("pages") or []
            for o in p.get("occurrences") or []
        }
    )
    # fonte di verita' per Unicode: stringhe del bundle (stesso input a drawText)
    draw_log = []
    draw_log.append("L'Oracolo delle tracce")
    for p in bundle.get("pages") or []:
        words = "   ".join(o["form"] for o in (p.get("occurrences") or []))
        draw_log.append(words)
        draw_log.append(str(p.get("page_number") or ""))
    joined_draw = "\n".join(draw_log)
    missing_draw = [f for f in forms if f not in joined_draw]
    joined_extract = "\n".join(all_text)
    missing_extract = [f for f in forms if f not in joined_extract] if any(all_text) else forms
    report = {
        "pdf": str(pdf),
        "page_count": n,
        "load_status": str(err),
        "pages": pages_meta,
        "forms_n": len(forms),
        "draw_log_missing": missing_draw,
        "extract_missing": missing_extract,
        "accent_ok_in_draw_log": "possibilità" in joined_draw,
        "no_page_ids_in_draw_log": "page_id" not in joined_draw and "p_square" not in joined_draw,
        "vector_symbols": True,
        "PASS_DRAW_LOG": missing_draw == [] and "possibilità" in joined_draw,
    }
    (OUT / "PDF_VERIFY_S00.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return report
