"""PDF delle ventiquattro porte. Pagine piene solo di frasi vere."""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from studio.services import oracle_porte as P

OUT = P.ROOT / "stampa"
MM = 72.0 / 25.4
W = 148 * MM
H = 210 * MM
INNER = 15 * MM
OUTER = 12 * MM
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


def _draw(painter, family: str, point: float, x: float, y: float, text: str, color: str) -> None:
    from PySide6.QtGui import QColor

    font, _metrics = _face(family, point)
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(int(round(x)), int(round(y)), text)


def _width(family: str, point: float, text: str) -> float:
    _font, metrics = _face(family, point)
    return float(metrics.horizontalAdvance(text))


def _symbol(painter, kind: str, x: float, y: float, size: float) -> None:
    from PySide6.QtGui import QColor, QPen

    pen = QPen(QColor("#242424"))
    pen.setWidthF(1.2)
    painter.setPen(pen)
    if kind == "SQUARE":
        painter.drawRect(int(x), int(y - size), int(size), int(size))
    elif kind == "CIRCLE":
        painter.drawEllipse(int(x), int(y - size), int(size), int(size))
    else:
        from PySide6.QtGui import QPainterPath

        path = QPainterPath()
        path.moveTo(x + size / 2, y - size)
        path.lineTo(x + size, y)
        path.lineTo(x, y)
        path.closeSubpath()
        painter.drawPath(path)


def _wrap(family: str, point: float, text: str, width: float) -> list[str]:
    lines: list[str] = []
    current = ""
    for word in text.split():
        trial = word if not current else current + " " + word
        if current and _width(family, point, trial) > width:
            lines.append(current)
            current = word
        else:
            current = trial
    if current:
        lines.append(current)
    return lines or [""]


def _begin(path: Path):
    from PySide6.QtCore import QMarginsF
    from PySide6.QtGui import QPageLayout, QPageSize, QPdfWriter, QPainter

    _app()
    writer = QPdfWriter(str(path))
    writer.setPageSize(QPageSize(QPageSize.PageSizeId.A5))
    writer.setPageMargins(QMarginsF(0, 0, 0, 0), QPageLayout.Unit.Point)
    writer.setResolution(72)
    painter = QPainter(writer)
    return writer, painter


def _paper(painter, writer) -> None:
    from PySide6.QtGui import QColor

    painter.fillRect(0, 0, int(writer.width()), int(writer.height()), QColor("#F7F1E6"))


def _margin(painter, page: int, letter: str, role: str) -> None:
    outer = W - OUTER - 18 if page % 2 else OUTER
    _draw(painter, TEXT, 16, outer, H - 16 * MM, letter, "#242424")
    _symbol(painter, role, outer, H - 22 * MM, 10)


def write_book(dest: Path | None = None) -> dict[str, Any]:
    folder = dest or OUT
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "Oracolo_Porte_24_A5.pdf"
    writer, painter = _begin(path)
    if not painter.isActive():
        return {"ok": False, "reason": "painter_inactive"}
    _bind(painter)
    manifest: list[dict[str, Any]] = []
    pages = [
        ("Il gesto", [
            "Apri una porta: una lettera, senza I e senza O.",
            "Scegli un numero nel quadrato, uno nel triangolo e uno nel cerchio.",
            "Resta nella stessa porta. Non sommare e non scrivere i numeri.",
            "Leggi i tre pezzi nell'ordine dei simboli: sono una frase sola.",
        ]),
        ("Come si uniscono", [
            "La maiuscola e il punto stanno già nel pezzo.",
            "Tra un pezzo e l'altro c'è solo uno spazio.",
            "Il tema della porta non è scritto: si sceglie senza sapere l'argomento.",
            "Questa è una prova. Non è la regola del libro.",
        ]),
        ("Pagine piene e pagine vuote", [
            "Solo tre porte hanno pezzi scritti. Le altre dicono che non sono scritte.",
            "Le liste sono corte perché ogni terzetto di quella porta deve poter formare la frase.",
            "Non ho aggiunto varianti per riempire fino a cento numeri.",
        ]),
        ("Che cosa non è garantito", [
            "Il programma controlla l'accordo e la reggenza che sa formalizzare.",
            "Non certifica che ogni frase sia un pensiero profondo.",
            "Dove una scheda non ha il dato, il dato resta sconosciuto.",
        ]),
    ]
    for index, (title, lines) in enumerate(pages, start=1):
        if index > 1:
            writer.newPage()
        _paper(painter, writer)
        _draw(painter, TEXT, 18, INNER, 28 * MM, title, "#242424")
        y = 42 * MM
        for line in lines:
            for piece in _wrap(TEXT, 11, line, W - INNER - OUTER):
                _draw(painter, TEXT, 11, INNER, y, piece, "#242424")
                y += 16
        manifest.append({"page": index, "kind": "service"})
    book = P.load()
    for offset, letter in enumerate(P.LETTERS):
        writer.newPage()
        page = 5 + offset
        _paper(painter, writer)
        _margin(painter, page, letter, "SQUARE")
        _draw(painter, TEXT, 22, INNER, 24 * MM, letter, "#242424")
        written = letter in P.authored_letters()
        for zone, role in enumerate(P.ROLES):
            origin = INNER + zone * ((W - INNER - OUTER) / 3)
            _symbol(painter, role, origin, 40 * MM, 12)
            _draw(painter, NUMBER, 9, origin + 16, 40 * MM, P.BEAT[role], "#333333")
            target = 29 + offset * 3 + zone
            _draw(painter, NUMBER, 8, origin, 46 * MM, f"pagina {target}", "#666666")
            y = 56 * MM
            numbers = P.shuffled(letter, role) if written else []
            if not numbers:
                _draw(painter, TEXT, 11, origin, y, "non scritta", "#666666")
            for number in numbers:
                _draw(painter, NUMBER, 14, origin, y, str(number), "#242424")
                y += 16
        manifest.append({"page": page, "kind": "choice", "letter": letter, "authored": written})
    for offset, letter in enumerate(P.LETTERS):
        for role_index, role in enumerate(P.ROLES):
            writer.newPage()
            page = 29 + offset * 3 + role_index
            _paper(painter, writer)
            _margin(painter, page, letter, role)
            _draw(painter, TEXT, 16, INNER, 22 * MM, f"{letter}  {P.BEAT[role]}", "#242424")
            rows = [row for row in book["rows"] if row["letter"] == letter and row["role"] == role]
            rows.sort(key=lambda row: int(row["number"]))
            y = 36 * MM
            if not rows:
                _draw(painter, TEXT, 12, INNER, y, "Porta non scritta.", "#666666")
            for row in rows:
                _draw(painter, NUMBER, 11, INNER, y, str(int(row["number"])), "#444444")
                pieces = _wrap(TEXT, 11, str(row["text"]), W - INNER - OUTER - 28)
                for piece_index, piece in enumerate(pieces):
                    _draw(painter, TEXT, 11, INNER + 22, y, piece, "#141414")
                    y += 15
                y += 6
            manifest.append({
                "page": page,
                "kind": "text",
                "letter": letter,
                "role": role,
                "ids": [int(row["number"]) for row in rows],
            })
    painter.end()
    manifest_path = folder / "page_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    return {
        "ok": path.is_file() and len(manifest) == 100,
        "path": str(path),
        "manifest": str(manifest_path),
        "pages": len(manifest),
        "certified": False,
        "adopted": False,
        "plain": "Ho scritto 100 pagine. Solo tre porte hanno frasi. Il tema non è stampato.",
    }
