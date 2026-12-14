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


def _draw_plain_text(painter, font, x: float, y_baseline: float, text: str) -> None:
    """Testo senza QRect: QPdfWriter + drawText(rect) rompe l'estrazione PyMuPDF/Poppler."""
    painter.setFont(font)
    painter.drawText(int(x), int(y_baseline), text)


def _flow_rows(forms: list[str], fm, max_w: float, gap: float) -> list[list[str]]:
    rows: list[list[str]] = []
    row: list[str] = []
    row_w = 0.0
    for raw in forms:
        form = str(raw)
        w = float(fm.horizontalAdvance(form))
        extra = gap if row else 0.0
        if row and row_w + extra + w > max_w:
            rows.append(row)
            row = [form]
            row_w = w
        else:
            row.append(form)
            row_w += extra + w
    if row:
        rows.append(row)
    return rows


def _draw_centered_words(
    painter,
    font,
    forms: list[str],
    pw: float,
    y_top: float,
    max_w: float,
    max_h: float,
    *,
    gap: float = 36.0,
    resolution: int = 1200,
) -> None:
    if not forms:
        return
    fm, scale = _pdf_scale(font, resolution)
    gap_screen = gap / scale if scale else gap
    rows = _flow_rows(forms, fm, max_w / scale if scale else max_w, gap_screen)
    y = y_top
    lh = fm.lineSpacing() * scale
    for row in rows:
        if y + lh > y_top + max_h + 1:
            break
        advances = [fm.horizontalAdvance(f) * scale for f in row]
        row_w = sum(advances) + gap * max(0, len(row) - 1)
        x = (pw - row_w) / 2.0
        baseline = y + fm.ascent() * scale
        for form, adv in zip(row, advances):
            _draw_plain_text(painter, font, x, baseline, form)
            x += adv + gap
        y += lh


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


def _pdf_scale(font, resolution: int) -> tuple:
    """Metriche a schermo portate sui pixel del PDF, senza interrogare il writer."""
    from PySide6.QtGui import QFontMetrics

    fm = QFontMetrics(font)
    dpi = fm.fontDpi() or 96
    return fm, float(resolution) / float(dpi)


def _fit_point_size(max_w: float, max_h: float, avg_chars: float, resolution: int, target: int = 300) -> int:
    """Corpo che fa stare `target` parole nel riquadro. Non tocca il painter."""
    from PySide6.QtGui import QFont

    chars = max(4, int(round(avg_chars or 8)))
    sample = "n" * chars
    best = 6
    lo, hi = 6, 14
    while lo <= hi:
        mid = (lo + hi) // 2
        fm, scale = _pdf_scale(QFont("Segoe UI", mid), resolution)
        gap = max(1.0, fm.height() * scale * 0.28)
        word_w = max(fm.horizontalAdvance(sample), fm.horizontalAdvance("nn")) * scale
        per = max(1, int((max_w + gap) / (word_w + gap)))
        lines = max(1, int(max_h / max(1.0, fm.lineSpacing() * scale)))
        if per * lines >= target:
            best = mid
            lo = mid + 1
        else:
            hi = mid - 1
    return best


def export_snapshot_pdf(path: str, *, symbol_size: float = 28.0, stroke: float = 1.6) -> dict[str, Any]:
    book = load_book_pages()
    if not book.get("ok"):
        return {**book, "engine": None}
    dest = Path(path)
    if dest.suffix.lower() != ".pdf":
        dest = dest.with_suffix(".pdf")
    dest.parent.mkdir(parents=True, exist_ok=True)

    from PySide6.QtCore import QCoreApplication, QMarginsF
    from PySide6.QtGui import QFont, QFontMetrics, QGuiApplication, QPageLayout, QPageSize, QPainter, QPdfWriter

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

        # parole: corpo a misura di 300 nel riquadro, non 16 pt fissi
        text_top = ph * 0.40
        text_h = max(80.0, (ph - 90) - text_top)
        text_w = pw - 80
        avg = (sum(len(str(f)) for f in forms) / len(forms)) if forms else 8
        point = _fit_point_size(
            text_w, text_h, avg, writer.resolution(), max(len(forms), 300)
        )
        font_page = QFont("Segoe UI", point)
        fm_page, scale_page = _pdf_scale(font_page, writer.resolution())
        gap = max(1.0, fm_page.height() * scale_page * 0.28)
        _draw_centered_words(
            painter,
            font_page,
            forms,
            pw,
            text_top,
            text_w,
            text_h,
            gap=gap,
            resolution=writer.resolution(),
        )

        # simbolo angolo esterno (pari=destra libro → basso-destra; dispari=sinistra → basso-sinistra)
        # in PDF singola pagina: pagine dispari indice 0,2,... = destra tipografica
        corner_y = ph - 70
        corner_x = pw - 70 if (i % 2 == 0) else 70
        _draw_symbol(painter, kind, corner_x, corner_y, symbol_size * 0.7, stroke)

        meta = f"snap {book.get('snapshot_id')} · sperimentale · non certificato"
        fm_meta = QFontMetrics(font_meta)
        _draw_plain_text(painter, font_meta, 40, ph - 36 + fm_meta.ascent(), meta)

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
