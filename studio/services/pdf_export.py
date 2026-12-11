"""Export PDF sperimentale reale dallo snapshot Book Studio (PySide6 QPdfWriter)."""
from __future__ import annotations

from pathlib import Path
from typing import Any

from studio.services.book_service import load_book_pages

_SYMBOL_DRAW = {
    "square": "rect",
    "triangle": "tri",
    "rhombus": "dia",
    "circle": "circ",
}


def _draw_symbol(painter, kind: str, cx: float, cy: float, size: float, pen_w: float) -> None:
    from PySide6.QtCore import QPointF, Qt
    from PySide6.QtGui import QPen, QPolygonF

    pen = QPen(painter.pen())
    pen.setWidthF(pen_w)
    painter.setPen(pen)
    painter.setBrush(Qt.BrushStyle.NoBrush)
    half = size / 2.0
    if kind == "rect":
        painter.drawRect(int(cx - half), int(cy - half), int(size), int(size))
    elif kind == "circ":
        painter.drawEllipse(int(cx - half), int(cy - half), int(size), int(size))
    elif kind == "tri":
        poly = QPolygonF(
            [
                QPointF(cx, cy - half),
                QPointF(cx + half, cy + half),
                QPointF(cx - half, cy + half),
            ]
        )
        painter.drawPolygon(poly)
    elif kind == "dia":
        poly = QPolygonF(
            [
                QPointF(cx, cy - half),
                QPointF(cx + half, cy),
                QPointF(cx, cy + half),
                QPointF(cx - half, cy),
            ]
        )
        painter.drawPolygon(poly)


def export_snapshot_pdf(path: str, *, symbol_size: float = 28.0, stroke: float = 1.6) -> dict[str, Any]:
    book = load_book_pages()
    if not book.get("ok"):
        return {**book, "engine": None}
    dest = Path(path)
    if dest.suffix.lower() != ".pdf":
        dest = dest.with_suffix(".pdf")
    dest.parent.mkdir(parents=True, exist_ok=True)

    from PySide6.QtCore import QCoreApplication, QMarginsF, Qt
    from PySide6.QtGui import QFont, QGuiApplication, QPageLayout, QPageSize, QPainter, QPdfWriter

    # QPdfWriter richiede un'applicazione Qt attiva
    app = QCoreApplication.instance()
    if app is None:
        app = QGuiApplication([])

    writer = QPdfWriter(str(dest))
    writer.setTitle("Tracegen snapshot sperimentale")
    writer.setCreator("Tracegen Editorial Studio")
    layout = QPageLayout(
        QPageSize(QPageSize.PageSizeId.A5),
        QPageLayout.Orientation.Portrait,
        QMarginsF(18, 18, 18, 18),
        QPageLayout.Unit.Millimeter,
    )
    writer.setPageLayout(layout)

    painter = QPainter(writer)
    if not painter.isActive():
        return {"ok": False, "reason": "painter_inactive", "path": str(dest)}

    pages = list(book.get("pages") or [])
    font_word = QFont("Segoe UI", 16)
    font_meta = QFont("Segoe UI", 8)
    pw = writer.width()
    ph = writer.height()

    for i, p in enumerate(pages):
        if i > 0:
            writer.newPage()
        sym = str(p.get("symbol") or "")
        kind = _SYMBOL_DRAW.get(sym, "circ")
        forms = list(p.get("forms") or [])
        path_syms = list(p.get("path") or [])

        # sequenza geometrica superiore (miniatura percorso)
        seq_y = 90
        seq_x0 = pw / 2 - (len(path_syms) - 1) * 36 / 2
        for j, s in enumerate(path_syms):
            _draw_symbol(painter, _SYMBOL_DRAW.get(s, "circ"), seq_x0 + j * 36, seq_y, 14, 1.2)

        # simbolo principale
        _draw_symbol(painter, kind, pw / 2, ph * 0.28, symbol_size * 1.4, stroke)

        # parole
        painter.setFont(font_word)
        text = "   ".join(forms)
        painter.drawText(
            40,
            int(ph * 0.48),
            pw - 80,
            120,
            int(Qt.AlignmentFlag.AlignHCenter | Qt.AlignmentFlag.AlignTop),
            text,
        )

        # simbolo angolo esterno (pari=destra libro → basso-destra; dispari=sinistra → basso-sinistra)
        # in PDF singola pagina: pagine dispari indice 0,2,... = destra tipografica
        corner_y = ph - 70
        corner_x = pw - 70 if (i % 2 == 0) else 70
        _draw_symbol(painter, kind, corner_x, corner_y, symbol_size * 0.7, stroke)

        painter.setFont(font_meta)
        painter.drawText(
            40,
            ph - 36,
            pw - 80,
            24,
            int(Qt.AlignmentFlag.AlignLeft),
            f"snap {book.get('snapshot_id')} · sperimentale · non certificato",
        )

    painter.end()
    if not dest.is_file() or dest.stat().st_size < 64:
        return {"ok": False, "reason": "pdf_not_written", "path": str(dest)}
    # smoke: non e' TXT
    head = dest.read_bytes()[:8]
    if not head.startswith(b"%PDF"):
        return {"ok": False, "reason": "not_pdf_magic", "path": str(dest)}
    return {
        "ok": True,
        "path": str(dest),
        "engine": "QPdfWriter",
        "pages_n": len(pages),
        "snapshot_id": book.get("snapshot_id"),
        "experimental": True,
        "CERTIFIED": False,
        "unicode_text": True,
        "note": "PDF reale dallo stesso snapshot Book Studio",
    }
