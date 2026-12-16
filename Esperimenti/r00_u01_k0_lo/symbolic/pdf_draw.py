"""Primitive vettoriali A6 per simboli geometrici + testo Unicode via Qt."""
from __future__ import annotations

from pathlib import Path

from PySide6.QtCore import QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QPainter, QPainterPath, QPdfWriter, QPen

# A6 mm
A6_MM = (105.0, 148.0)
FONT_CANDIDATES = [
    Path(r"C:\Windows\Fonts\arial.ttf"),
    Path(r"C:\Windows\Fonts\calibri.ttf"),
    Path(r"C:\Windows\Fonts\segoeui.ttf"),
    Path(r"C:\Windows\Fonts\DejaVuSans.ttf"),
]


def pick_font_family() -> str:
    for p in FONT_CANDIDATES:
        if p.is_file():
            from PySide6.QtGui import QFontDatabase

            fid = QFontDatabase.addApplicationFont(str(p))
            fams = QFontDatabase.applicationFontFamilies(fid) if fid >= 0 else []
            if fams:
                return fams[0]
    return "Arial"


def draw_square(p: QPainter, cx: float, cy: float, s: float) -> None:
    half = s / 2
    p.drawRect(QRectF(cx - half, cy - half, s, s))


def draw_triangle(p: QPainter, cx: float, cy: float, s: float) -> None:
    h = s * 0.866
    path = QPainterPath()
    path.moveTo(QPointF(cx, cy - h / 2))
    path.lineTo(QPointF(cx + s / 2, cy + h / 2))
    path.lineTo(QPointF(cx - s / 2, cy + h / 2))
    path.closeSubpath()
    p.drawPath(path)


def draw_rhombus(p: QPainter, cx: float, cy: float, s: float) -> None:
    path = QPainterPath()
    path.moveTo(QPointF(cx, cy - s / 2))
    path.lineTo(QPointF(cx + s / 2, cy))
    path.lineTo(QPointF(cx, cy + s / 2))
    path.lineTo(QPointF(cx - s / 2, cy))
    path.closeSubpath()
    p.drawPath(path)


def draw_circle(p: QPainter, cx: float, cy: float, s: float) -> None:
    p.drawEllipse(QRectF(cx - s / 2, cy - s / 2, s, s))


DRAW = {
    "square": draw_square,
    "triangle": draw_triangle,
    "rhombus": draw_rhombus,
    "circle": draw_circle,
}


def draw_symbol(p: QPainter, sym: str, cx: float, cy: float, size: float) -> None:
    pen = QPen(QColor("#111111"))
    pen.setWidthF(1.6)
    p.setPen(pen)
    p.setBrush(Qt.BrushStyle.NoBrush)
    fn = DRAW.get(sym)
    if fn:
        fn(p, cx, cy, size)


def draw_miniature(p: QPainter, symbols: list[str], y: float, page_w: float) -> None:
    n = max(1, len(symbols))
    gap = page_w / (n + 1)
    for i, sym in enumerate(symbols):
        draw_symbol(p, sym, gap * (i + 1), y, max(14.0, page_w * 0.04))


def make_writer(path: Path) -> QPdfWriter:
    writer = QPdfWriter(str(path))
    writer.setPageSize(writer.pageLayout().pageSize())  # placeholder
    from PySide6.QtGui import QPageSize, QPageLayout
    from PySide6.QtCore import QMarginsF

    writer.setPageSize(QPageSize(QPageSize.PageSizeId.A6))
    writer.setPageMargins(QMarginsF(12, 12, 12, 12), QPageLayout.Unit.Millimeter)
    writer.setTitle("Micro-oracolo S00")
    return writer
