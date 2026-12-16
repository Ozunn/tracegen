"""PDF A5 di 100 pagine, generato da Tracegen. Carta chiara.

Non riusa il PDF del supervisore. Il dizionario è la stessa edizione congelata.
Il corpo è Times New Roman: su questo computer Georgia, nel PDF, spezza le parole
e il recupero non sarebbe più fedele. Le larghezze si misurano sul foglio, non
sullo schermo, perché le due misure non coincidono.
"""
from __future__ import annotations

import json
import os
from pathlib import Path
from typing import Any

from studio.services import oracle_d4 as D4

OUT = D4.PACK.parent / "stampa"
MM = 72.0 / 25.4
W = 148 * MM
H = 210 * MM
INNER = 15 * MM
OUTER = 12 * MM
TOP = 18 * MM
BOTTOM = 16 * MM
WIDTH = W - INNER - OUTER
TEXT = "Times New Roman"
NUMBER = "Segoe UI"
_PAINTER = None
_METRICS: dict[tuple[str, float], tuple] = {}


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
    _METRICS.clear()


def _face(family: str, point: float):
    from PySide6.QtGui import QFont

    if _PAINTER is None:
        raise RuntimeError("misura_prima_del_foglio")
    key = (family, round(float(point), 2))
    cached = _METRICS.get(key)
    if cached is not None:
        return cached
    font = QFont(family)
    font.setPointSizeF(point)
    _PAINTER.setFont(font)
    cached = (font, _PAINTER.fontMetrics())
    _METRICS[key] = cached
    return cached


def _width(family: str, point: float, text: str) -> float:
    _font, metrics = _face(family, point)
    return float(metrics.horizontalAdvance(text))


def _partition(rows: list[dict[str, Any]], pages: int) -> list[list[dict[str, Any]]]:
    out: list[list[dict[str, Any]]] = []
    pos = 0
    remain = sum(len(str(row["text"]).split()) for row in rows)
    for index in range(pages):
        target = remain / (pages - index)
        chunk: list[dict[str, Any]] = []
        count = 0
        while pos < len(rows):
            words = len(str(rows[pos]["text"]).split())
            if index < pages - 1 and chunk and abs(count - target) < abs(count + words - target):
                break
            chunk.append(rows[pos])
            count += words
            pos += 1
        out.append(chunk)
        remain -= count
    if pos != len(rows) or not all(out):
        raise RuntimeError("pagine_dizionario")
    return out


def _layout(rows: list[dict[str, Any]], size: float) -> tuple[list[list[tuple]], float]:
    _font, metrics = _face(TEXT, size)
    leading = max(size * 1.22, float(metrics.lineSpacing()))
    numsize = size * 0.78
    space = _width(TEXT, size, " ")
    gap = space * 2.7
    lines: list[list[tuple]] = [[]]
    cursor = 0.0
    for row in rows:
        words = str(row["text"]).split()
        label = f"{int(row['id']):04d}"
        number_w = _width(NUMBER, numsize, label)
        first = _width(TEXT, size, words[0])
        if cursor and cursor + gap + number_w + space + first > WIDTH:
            lines.append([])
            cursor = 0.0
        elif cursor:
            cursor += gap
        lines[-1].append((cursor, label, NUMBER, numsize))
        cursor += number_w + space
        for word in words:
            word_w = _width(TEXT, size, word)
            if cursor + word_w > WIDTH:
                lines.append([])
                cursor = 0.0
            lines[-1].append((cursor, word, TEXT, size))
            cursor += word_w + space
    return lines, leading


def _fit(groups: list[list[dict[str, Any]]]) -> tuple[float, list[tuple[list[list[tuple]], float]]]:
    room = H - TOP - BOTTOM
    for size in (10.5, 10.25, 10.0, 9.75, 9.5, 9.25, 9.0):
        laid = [_layout(group, size) for group in groups]
        if all((len(lines) - 1) * leading + size <= room for lines, leading in laid):
            return size, laid
    raise RuntimeError("il corpo non entra in 82 pagine")


def _begin(path: Path):
    from PySide6.QtCore import QMarginsF
    from PySide6.QtGui import QPageLayout, QPageSize, QPainter, QPdfWriter

    _app()
    writer = QPdfWriter(str(path))
    writer.setResolution(72)
    writer.setTitle("Oracolo D4 — prova 100 pagine")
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


def _draw(painter, family: str, point: float, x: float, y: float, text: str, color: str) -> None:
    from PySide6.QtGui import QColor

    font, _metrics = _face(family, point)
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(int(round(x)), int(round(y)), text)


def _header(painter, page: int, title: str, sub: str = "") -> float:
    x = INNER if page % 2 else OUTER
    _draw(painter, NUMBER, 8, x, 12 * MM, title, "#333333")
    if sub:
        sub_w = _width(NUMBER, 8, sub)
        _draw(painter, NUMBER, 8, x + WIDTH - sub_w, 12 * MM, sub, "#333333")
    _draw(painter, NUMBER, 8, W / 2 - 8, H - 9 * MM, str(page), "#333333")
    return x


def _intro(painter, writer, page: int, title: str, paragraphs: list[str]) -> None:
    if page > 1:
        writer.newPage()
    _paper(painter, writer)
    x = _header(painter, page, "L'ORACOLO DELLE TRACCE", "PROVA D4")
    _draw(painter, TEXT, 18, x, 42 * MM, title, "#242424")
    y = 58 * MM
    for para in paragraphs:
        line = ""
        for word in para.split():
            nxt = (line + " " + word).strip()
            if _width(TEXT, 11, nxt) > WIDTH:
                _draw(painter, TEXT, 11, x, y, line, "#242424")
                y += 16
                line = word
            else:
                line = nxt
        if line:
            _draw(painter, TEXT, 11, x, y, line, "#242424")
            y += 16
        y += 10


def write_book(dest: Path | None = None) -> dict[str, Any]:
    _app()
    book = D4.load()
    folder = dest or OUT
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "Oracolo_D4_Tracegen_100p_A5.pdf"
    writer, painter = _begin(path)
    if not painter.isActive():
        return {"ok": False, "reason": "painter_inactive"}
    _bind(painter)
    groups = _partition(book["rows"], 82)
    size, laid = _fit(groups)
    _intro(painter, writer, 1, "Tre numeri", [
        "Scegli un numero nella prima sezione, uno nella seconda e uno nella terza.",
        "Non sommarli e non accostarli in una chiave. Ogni numero è già una voce.",
        "Questa è una prova. I frammenti non sono un corpus approvato.",
    ])
    _intro(painter, writer, 2, "Il gesto", [
        "I numeri delle prime pagine sono mescolati. Il dizionario, dopo, segue l'ordine crescente.",
        "Cerca ciascun numero e leggi i tre frammenti nell'ordine in cui li hai scelti.",
        "Non c'è un calcolo e non c'è una previsione.",
    ])
    _intro(painter, writer, 3, "Dove guardare", [
        "Prima sezione: pagine 5-9. Seconda: pagine 10-14. Terza: pagine 15-18.",
        "Le voci stanno nelle pagine 19-100, in ordine di numero.",
        "Sul video gli stessi numeri si possono sfogliare più grandi, a gruppi di 60.",
    ])
    example = [group[0] for group in book["choices"]]
    joined = " ".join(book["lookup"][item]["text"] for item in example)
    _intro(painter, writer, 4, "Una prova", [
        "Se scegli " + ", ".join(f"{item:04d}" for item in example) + ", cerchi queste tre voci.",
        joined,
        "Serve a vedere il meccanismo. Non è una frase da considerare bella.",
    ])
    manifest: list[dict[str, Any]] = []
    page = 5
    for bank, group in enumerate(book["choices"], start=1):
        blocks = math_ceil(len(group))
        for block_index, start in enumerate(range(0, len(group), 300)):
            writer.newPage()
            _paper(painter, writer)
            chunk = group[start : start + 300]
            x = _header(painter, page, f"SCELTA {bank}", f"{block_index + 1}/{blocks}")
            for offset, number in enumerate(chunk):
                label = f"{number:04d}"
                col = offset % 10
                row = offset // 10
                label_w = _width(NUMBER, 10.5, label)
                xx = x + (col + 0.5) * WIDTH / 10 - label_w / 2
                yy = TOP + 7 * MM + row * 16.2
                _draw(painter, NUMBER, 10.5, xx, yy, label, "#242424")
            manifest.append({"page": page, "kind": "choice", "bank": bank, "ids": chunk})
            page += 1
    if page != 19:
        painter.end()
        raise RuntimeError(f"scelte_{page}")
    for group, (lines, leading) in zip(groups, laid):
        writer.newPage()
        _paper(painter, writer)
        x = _header(painter, page, "TRACCE", f"{group[0]['id']:04d} – {group[-1]['id']:04d}")
        y = TOP + size
        for line in lines:
            for xx, token, family, point in line:
                color = "#4A4A4A" if family == NUMBER else "#141414"
                _draw(painter, family, point, x + xx, y, token, color)
            y += leading
        words = [word for row in group for word in str(row["text"]).split()]
        manifest.append({
            "page": page,
            "kind": "dictionary",
            "ids": [int(row["id"]) for row in group],
            "words": len(words),
            "distinct_tokens": len({word.casefold().strip(".,:;!?") for word in words}),
            "lines": len(lines),
            "font_pt": size,
        })
        page += 1
    painter.end()
    if page != 101:
        raise RuntimeError(f"totale_{page}")
    manifest_path = folder / "page_manifest.json"
    manifest_path.write_text(json.dumps(manifest, ensure_ascii=False), encoding="utf-8")
    return {
        "ok": path.is_file(),
        "path": str(path),
        "manifest": str(manifest_path),
        "pages": 100,
        "font_pt": size,
        "certified": False,
        "definitive": False,
        "plain": "Ho scritto 100 pagine di prova. Non sono la regola del libro.",
    }


def measure_pages(page_count: int) -> dict[str, Any]:
    """Prova se N pagine di dizionario entrano, senza lasciare il PDF."""
    folder = OUT
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "_misura.pdf"
    writer, painter = _begin(path)
    if not painter.isActive():
        return {"ok": False, "reason": "painter_inactive"}
    _bind(painter)
    try:
        groups = _partition(D4.load()["rows"], page_count)
        size, laid = _fit(groups)
        return {
            "ok": True,
            "pages": page_count,
            "font_pt": size,
            "max_lines": max(len(lines) for lines, _leading in laid),
        }
    except RuntimeError as exc:
        return {"ok": False, "pages": page_count, "reason": str(exc)}
    finally:
        painter.end()
        writer.deleteLater()
        if path.is_file():
            path.unlink()


def math_ceil(count: int) -> int:
    return (count + 299) // 300
