"""PDF A6 da CURRENT: simboli vettoriali + Unicode (accenti)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PySide6.QtCore import QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPdfWriter, QPageSize, QPageLayout
from PySide6.QtCore import QMarginsF
from PySide6.QtWidgets import QApplication

from symbolic.pdf_draw import draw_miniature, draw_symbol, pick_font_family

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "symbolic" / "out"
BUNDLE = ROOT / "book_studio" / "bundles" / "CURRENT_BOOK.json"
SYM_ORDER = ("square", "triangle", "rhombus", "circle")


def _ensure_app() -> QApplication:
    app = QApplication.instance()
    if app is None:
        app = QApplication(sys.argv[:1])
    return app  # type: ignore[return-value]


def _font(family: str, page_h: float, ratio: float) -> QFont:
    f = QFont(family)
    f.setPixelSize(max(10, int(page_h * ratio)))
    return f


def _paint_service(painter: QPainter, page_w: float, page_h: float, family: str) -> None:
    painter.fillRect(QRectF(0, 0, page_w, page_h), QColor("#ffffff"))
    painter.setPen(QColor("#111111"))
    painter.setFont(_font(family, page_h, 0.045))
    painter.drawText(
        QRectF(page_w * 0.08, page_h * 0.08, page_w * 0.84, page_h * 0.08),
        Qt.AlignmentFlag.AlignLeft,
        "L'Oracolo delle tracce",
    )
    painter.setFont(_font(family, page_h, 0.032))
    lines = [
        "Istruzioni (pagina di servizio)",
        "1. Parti dal quadrato.",
        "2. Poi triangolo, rombo, cerchio.",
        "3. Una parola per simbolo.",
        "4. Nessuna app necessaria.",
        "Stato: CANDIDATE — non certificato.",
    ]
    y = page_h * 0.20
    for line in lines:
        painter.drawText(
            QRectF(page_w * 0.08, y, page_w * 0.84, page_h * 0.05),
            Qt.AlignmentFlag.AlignLeft,
            line,
        )
        y += page_h * 0.055
    draw_miniature(painter, list(SYM_ORDER), page_h * 0.88, page_w)


def _paint_book_page(
    painter: QPainter,
    page: dict,
    page_w: float,
    page_h: float,
    family: str,
) -> None:
    painter.fillRect(QRectF(0, 0, page_w, page_h), QColor("#ffffff"))
    mini = page.get("sequence_miniature") or list(SYM_ORDER)
    draw_miniature(painter, list(mini), page_h * 0.10, page_w)
    sym = page.get("symbol") or "square"
    draw_symbol(painter, sym, page_w / 2, page_h * 0.36, max(56.0, page_w * 0.18))
    words = "   ".join(o["form"] for o in (page.get("occurrences") or []))
    painter.setFont(_font(family, page_h, 0.048))
    painter.setPen(QColor("#111111"))
    painter.drawText(
        QRectF(page_w * 0.08, page_h * 0.55, page_w * 0.84, page_h * 0.18),
        Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop,
        words,
    )
    painter.setFont(_font(family, page_h, 0.028))
    painter.drawText(
        QRectF(page_w * 0.08, page_h * 0.90, page_w * 0.84, page_h * 0.06),
        Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter,
        str(page.get("page_number") or ""),
    )


def build_pdf(bundle: dict, path: Path) -> Path:
    _ensure_app()
    family = pick_font_family()
    path.parent.mkdir(parents=True, exist_ok=True)
    writer = QPdfWriter(str(path))
    writer.setPageSize(QPageSize(QPageSize.PageSizeId.A6))
    writer.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Millimeter)
    writer.setTitle(str(bundle.get("title") or "S00"))
    painter = QPainter(writer)
    page_w = writer.width()
    page_h = writer.height()
    _paint_service(painter, page_w, page_h, family)
    for page in bundle.get("pages") or []:
        writer.newPage()
        _paint_book_page(painter, page, page_w, page_h, family)
    painter.end()
    return path


def write_pdf(path: Path | None = None) -> Path:
    bundle = json.loads(BUNDLE.read_text(encoding="utf-8"))
    path = path or (OUT / "MICRO_ORACOLO_S00_A6.pdf")
    return build_pdf(bundle, path)


def extract_pdf_text(path: Path) -> list[str]:
    """Estrazione testo per verifica accenti (pypdf se presente, altrimenti metadati Qt non disponibili)."""
    try:
        from pypdf import PdfReader  # type: ignore
    except Exception:
        try:
            from PyPDF2 import PdfReader  # type: ignore
        except Exception:
            return []
    reader = PdfReader(str(path))
    return [(page.extract_text() or "") for page in reader.pages]
