"""Cento pagine della mappa Rev.B. Solo le famiglie scritte hanno frasi."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from studio.services import oracle_d4_revb as B
from studio.services import oracle_d4_revb_layout as Lay

OUT = B.PACK.parent / "stampa"
MM = 72.0 / 25.4
W = 148 * MM
H = 210 * MM
INNER = 15 * MM
OUTER = 12 * MM
TOP = 18 * MM
TEXT = "Times New Roman"
NUMBER = "Segoe UI"
_PAINTER = None
_FACE: dict[tuple[str, float], tuple] = {}


def _app():
    os.environ.pop("QT_QPA_PLATFORM", None)
    from PySide6.QtCore import QCoreApplication
    from PySide6.QtGui import QGuiApplication

    app = QCoreApplication.instance()
    if app is None:
        app = QGuiApplication([])
    return app


def _bind(painter) -> None:
    global _PAINTER
    _PAINTER = painter
    _FACE.clear()


def _face(family: str, point: float):
    from PySide6.QtGui import QFont

    key = (family, round(float(point), 2))
    cached = _FACE.get(key)
    if cached is not None:
        return cached
    font = QFont(family)
    font.setPointSizeF(point)
    _PAINTER.setFont(font)
    cached = (font, _PAINTER.fontMetrics())
    _FACE[key] = cached
    return cached


def _width(family: str, point: float, text: str) -> float:
    _font, metrics = _face(family, point)
    return float(metrics.horizontalAdvance(text))


def _draw(painter, family: str, point: float, x: float, y: float, text: str, color: str) -> None:
    from PySide6.QtGui import QColor

    font, _metrics = _face(family, point)
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(int(round(x)), int(round(y)), text)


def _symbol(painter, kind: str, x: float, y: float, size: float) -> None:
    from PySide6.QtGui import QColor, QPainterPath, QPen

    pen = QPen(QColor("#242424"))
    pen.setWidthF(1.2)
    painter.setPen(pen)
    if kind == "SQUARE":
        painter.drawRect(int(x), int(y - size), int(size), int(size))
    elif kind == "CIRCLE":
        painter.drawEllipse(int(x), int(y - size), int(size), int(size))
    else:
        path = QPainterPath()
        path.moveTo(x + size / 2, y - size)
        path.lineTo(x + size, y)
        path.lineTo(x, y)
        path.closeSubpath()
        painter.drawPath(path)


def _begin(path: Path):
    from PySide6.QtCore import QMarginsF
    from PySide6.QtGui import QPageLayout, QPageSize, QPainter, QPdfWriter

    _app()
    writer = QPdfWriter(str(path))
    writer.setResolution(72)
    writer.setTitle("Oracolo D4 Rev.B — mappa 100 pagine")
    writer.setCreator("Tracegen Editorial Studio")
    layout = QPageLayout(
        QPageSize(QPageSize.PageSizeId.A5),
        QPageLayout.Orientation.Portrait,
        QMarginsF(0, 0, 0, 0),
        QPageLayout.Unit.Millimeter,
    )
    writer.setPageLayout(layout)
    painter = QPainter(writer)
    return writer, painter


def _paper(painter, writer) -> None:
    from PySide6.QtGui import QColor

    painter.fillRect(0, 0, int(writer.width()), int(writer.height()), QColor("white"))


def _margin(page: int) -> float:
    return INNER if page % 2 else OUTER


def _header(painter, page: int, title: str) -> float:
    x = _margin(page)
    _draw(painter, NUMBER, 8, x, 12 * MM, title, "#333333")
    _draw(painter, NUMBER, 8, W / 2 - 8, H - 9 * MM, str(page), "#333333")
    return x


def _paragraphs(painter, x: float, y: float, paragraphs: list[str]) -> None:
    width = W - INNER - OUTER
    for para in paragraphs:
        line = ""
        for word in para.split():
            nxt = (line + " " + word).strip()
            if _width(TEXT, 11, nxt) > width:
                _draw(painter, TEXT, 11, x, y, line, "#242424")
                y += 16
                line = word
            else:
                line = nxt
        if line:
            _draw(painter, TEXT, 11, x, y, line, "#242424")
            y += 16
        y += 8


def write_book(dest: Path | None = None) -> dict[str, Any]:
    folder = dest or OUT
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "Oracolo_D4_RevB_mappa_100p_A5.pdf"
    writer, painter = _begin(path)
    if not painter.isActive():
        return {"ok": False, "reason": "painter_inactive"}
    _bind(painter)
    geometry = Lay.measure(painter)
    book = B.load()
    manifest: list[dict[str, Any]] = []
    intros = [
        ("La lettera", [
            "Scegli una lettera. Su quella pagina ci sono tre simboli: quadrato, triangolo, cerchio.",
            "In ogni simbolo scegli un numero. Non sommarli.",
            "Questa mappa ha 100 pagine. Solo cinque lettere hanno frasi scritte.",
        ]),
        ("Il gesto", [
            "Puoi scegliere i tre numeri prima di girare pagina, e tenerli a mente per un momento.",
            "Oppure ne segui uno alla volta. Sono due modi di consultare, non due regole.",
            "Non serve un appunto. La frase si legge e il libro si chiude.",
        ]),
        ("Dove sono le parole", [
            "I numeri della pagina di scelta sono mescolati.",
            "Sulla pagina del simbolo gli stessi numeri tornano in ordine crescente.",
            "La lettera e il simbolo stanno sul margine, grandi.",
        ]),
        ("Cosa non è", [
            "Non è la regola del libro. La famiglia visibile è una proposta.",
            "Le altre diciannove lettere sono pagine vuote di proposito: non ho inventato frasi per riempirle.",
            "Il senso delle frasi scritte non è certificato.",
        ]),
    ]
    for index, (title, paragraphs) in enumerate(intros, start=1):
        if index > 1:
            writer.newPage()
        _paper(painter, writer)
        x = _header(painter, index, "MAPPA REVB")
        _draw(painter, TEXT, 18, x, 36 * MM, title, "#242424")
        _paragraphs(painter, x, 52 * MM, paragraphs)
        manifest.append({"page": index, "kind": "service"})
    letters = list(B.LETTERS)
    for offset, letter in enumerate(letters):
        page = 5 + offset
        writer.newPage()
        _paper(painter, writer)
        x = _header(painter, page, f"SCELTA {letter}")
        _draw(painter, TEXT, 28, x, 32 * MM, letter, "#242424")
        authored = letter in B.families_present()
        ids: dict[str, list[int]] = {}
        for zone, role in enumerate(B.ROLES):
            origin = x + zone * ((W - INNER - OUTER) / 3)
            _symbol(painter, role, origin, 48 * MM, 14)
            _draw(painter, NUMBER, 9, origin, 54 * MM, B.SYMBOL[role], "#333333")
            numbers = B.shuffled(letter, role) if authored else []
            ids[role] = numbers
            for pos, number in enumerate(numbers):
                _draw(painter, NUMBER, 14, origin, 64 * MM + pos * 18, str(number), "#242424")
            if not authored:
                _draw(painter, TEXT, 10, origin, 64 * MM, "non scritta", "#666666")
        manifest.append({"page": page, "kind": "choice", "letter": letter, "authored": authored, "ids": ids})
    for offset, letter in enumerate(letters):
        for role_index, role in enumerate(B.ROLES):
            page = 29 + offset * 3 + role_index
            writer.newPage()
            _paper(painter, writer)
            x = _header(painter, page, f"{letter} {B.SYMBOL[role]}")
            outer = W - OUTER - 28 if page % 2 else OUTER
            _draw(painter, TEXT, 22, outer, 40 * MM, letter, "#242424")
            _symbol(painter, role, outer, 52 * MM, 16)
            rows = [
                row for row in book["rows"]
                if row["family"] == letter and row["role"] == role
            ]
            rows.sort(key=lambda row: int(row["number"]))
            y = 40 * MM
            if not rows:
                _draw(painter, TEXT, 12, x, y, "Famiglia non scritta.", "#666666")
            for row in rows:
                label = f"{int(row['number'])}"
                _draw(painter, NUMBER, 11, x, y, label, "#444444")
                _draw(painter, TEXT, 12, x + 22, y, str(row["text"]), "#141414")
                y += 18
            manifest.append({
                "page": page,
                "kind": "text",
                "letter": letter,
                "role": role,
                "ids": [int(row["number"]) for row in rows],
                "words": sum(len(str(row["text"]).split()) for row in rows),
            })
    painter.end()
    manifest_path = folder / "page_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    (folder / "layout_measure.json").write_text(
        json.dumps(geometry, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "ok": path.is_file() and len(manifest) == 100,
        "path": str(path),
        "manifest": str(manifest_path),
        "pages": len(manifest),
        "geometry": geometry,
        "certified": False,
        "adopted": False,
        "plain": "Ho scritto la mappa di 100 pagine. Solo cinque lettere hanno frasi.",
    }
