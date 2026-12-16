"""PDF A5 reali dell'edizione congelata. Carta chiara. Non e' una regola."""
from __future__ import annotations

import os
from pathlib import Path
from typing import Any

from studio.services import oracle_edition as OD

OUT = OD.PACK.parent / "stampa"
INK = "#242d2a"
MUTED = "#62756c"


def _app():
    os.environ.pop("QT_QPA_PLATFORM", None)
    from PySide6.QtCore import QCoreApplication
    from PySide6.QtGui import QGuiApplication

    app = QCoreApplication.instance()
    if app is None:
        app = QGuiApplication([])
    return app


def _metrics(point: int):
    from PySide6.QtGui import QFont, QFontMetrics

    font = QFont("Segoe UI", point)
    fm = QFontMetrics(font)
    scale = 72.0 / float(fm.fontDpi() or 96)
    return font, fm, scale


def _width(fm, scale: float, text: str) -> float:
    return float(fm.horizontalAdvance(text)) * scale


def _fit(text: str, budget: float, lo: int = 7, hi: int = 11) -> tuple[int, float]:
    best = lo
    for point in range(hi, lo - 1, -1):
        _font, fm, scale = _metrics(point)
        if _width(fm, scale, text) <= budget:
            return point, _width(fm, scale, text)
        best = point
    _font, fm, scale = _metrics(best)
    return best, _width(fm, scale, text)


def _begin(path: Path, title: str):
    from PySide6.QtCore import QMarginsF
    from PySide6.QtGui import QPageLayout, QPageSize, QPainter, QPdfWriter

    _app()
    writer = QPdfWriter(str(path))
    writer.setResolution(72)
    writer.setTitle(title)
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


def _paper(painter, writer) -> tuple[float, float]:
    from PySide6.QtGui import QColor

    w = float(writer.width())
    h = float(writer.height())
    painter.fillRect(0, 0, int(w), int(h), QColor("white"))
    return w, h


def _text(painter, point: int, x: float, y: float, text: str, color: str = INK) -> None:
    from PySide6.QtGui import QColor

    font, _fm, _scale = _metrics(point)
    painter.setFont(font)
    painter.setPen(QColor(color))
    painter.drawText(int(x), int(y), text)


def _footer(painter, writer, label: str) -> None:
    _w, h = float(writer.width()), float(writer.height())
    _text(painter, 8, 28, h - 18, label, MUTED)


def _header(painter, writer, kicker: str, title: str, sub: str) -> None:
    _text(painter, 9, 28, 36, kicker, MUTED)
    _text(painter, 16, 28, 58, title)
    _text(painter, 9, 28, 76, sub, MUTED)


def write_d1(path: Path) -> dict[str, Any]:
    ed = OD.load()
    writer, painter = _begin(path, "Oracolo numerico D1 — prova")
    if not painter.isActive():
        return {"ok": False, "reason": "painter_inactive"}
    pages = 0
    min_point = 11

    def page() -> tuple[float, float]:
        nonlocal pages
        if pages:
            writer.newPage()
        pages += 1
        return _paper(painter, writer)

    page()
    _header(painter, writer, "PROVA D1", "Scegli prima di leggere", "Edizione " + OD.EDITION)
    lines = [
        "1. Scegli un numero di due cifre, poi una cifra.",
        "2. Accostali. 74 e 2 fanno 742. Gli zeri restano.",
        "3. Cerca 0 e la chiave, poi 1 e la stessa chiave.",
        "4. Leggi i due pezzi in quest'ordine. Non sommarli.",
        "5. Non mescolare due chiavi. Non e' una previsione.",
    ]
    y = 110
    for line in lines:
        _text(painter, 11, 28, y, line)
        y += 28
    _footer(painter, writer, "Prova. Non e' la regola del libro.")

    w, _h = page()
    _header(painter, writer, "SCELTA I", "Il primo numero", "Due cifre, in disordine.")
    for i, number in enumerate(ed["selection_a"]):
        col, row = i % 10, i // 10
        x = 28 + col * ((w - 56) / 10) + 8
        _text(painter, 12, x, 110 + row * 42, number)
    _footer(painter, writer, "Annota il primo numero.")

    w, _h = page()
    _header(painter, writer, "SCELTA II", "Il secondo numero", "Una cifra. Accostala alle due precedenti.")
    for i, number in enumerate(ed["selection_b"]):
        col, row = i % 5, i // 5
        x = 28 + col * ((w - 56) / 5) + 16
        _text(painter, 22, x, 180 + row * 90, number)
    _text(painter, 14, 28, 420, "Chiave:  __ __ __")
    _footer(painter, writer, "Poi cerca 0 + chiave e 1 + chiave.")

    for prefix, field, title in (("0", "a", "Prima parte"), ("1", "b", "Seconda parte")):
        for start in range(0, 1000, 50):
            w, _h = page()
            left = 28.0
            right = w / 2 + 10
            budget = right - left - 46
            section = f"{prefix}{start:03d} - {prefix}{start + 49:03d}"
            _header(painter, writer, "DIZIONARIO", title, section)
            for i, entry in enumerate(ed["entries"][start : start + 50]):
                col, row = i // 25, i % 25
                x = left if col == 0 else right
                code = prefix + entry["code"]
                fragment = entry[field]
                point, _adv = _fit(fragment, budget)
                min_point = min(min_point, point)
                baseline = 108 + row * 18
                _text(painter, 8, x, baseline, code, MUTED)
                _text(painter, point, x + 34, baseline, fragment)
            _footer(painter, writer, section)
    painter.end()
    return {"ok": path.is_file(), "path": str(path), "pages": pages, "min_point": min_point}


def write_d3(path: Path) -> dict[str, Any]:
    ed = OD.load()
    cards, digits_a, digits_b = OD.blind_d3()
    writer, painter = _begin(path, "Oracolo numerico D3 — prova")
    if not painter.isActive():
        return {"ok": False, "reason": "painter_inactive"}
    pages = 0

    def page() -> tuple[float, float]:
        nonlocal pages
        if pages:
            writer.newPage()
        pages += 1
        return _paper(painter, writer)

    page()
    _header(painter, writer, "PROVA D3", "Tre numeri, un pensiero", "Scegli prima di aprire la scheda.")
    for i, line in enumerate(
        [
            "1. Scegli la scheda, poi una cifra A e una cifra B.",
            "2. Solo dopo apri quella scheda.",
            "3. Metti le due parole al posto di A e di B.",
            "4. Le altre parole restano, nello stesso ordine.",
        ]
    ):
        _text(painter, 11, 28, 120 + i * 32, line)
    _footer(painter, writer, "Prova. Non e' la regola del libro.")

    w, _h = page()
    _header(painter, writer, "SCELTA ALLA CIECA", "La combinazione", "Nessuna parola su questa pagina.")
    for i, number in enumerate(cards):
        col, row = i % 8, i // 8
        x = 28 + col * ((w - 56) / 8)
        _text(painter, 12, x, 120 + row * 36, number)
    _text(painter, 11, 28, 360, "A")
    for i, number in enumerate(digits_a):
        _text(painter, 16, 70 + i * 50, 390, number)
    _text(painter, 11, 28, 440, "B")
    for i, number in enumerate(digits_b):
        _text(painter, 16, 70 + i * 50, 470, number)
    _footer(painter, writer, "Annota scheda, A e B. Poi apri solo quella scheda.")

    words = ed["dictionary"]
    for start in range(0, 40, 2):
        page()
        _header(painter, writer, "DECODIFICA", f"Schede {start:02d} – {start + 1:02d}", "Solo la scheda scelta.")
        for j, block in enumerate(ed["blocks"][start : start + 2]):
            y = 108 + j * 240
            _text(painter, 14, 28, y, block["code"])
            _text(painter, 10, 28, y + 18, "Pensiero da completare", MUTED)
            domains = block["domains"]
            labels = iter(("[A]", "[B]"))
            parts = [next(labels) if len(domain) > 1 else words[domain[0]] for domain in domains]
            raw = " ".join(parts)
            template = raw[0].upper() + raw[1:] + "."
            _text(painter, 11, 28, y + 38, template)
            variable = [domain for domain in domains if len(domain) > 1]
            for v, domain in enumerate(variable):
                x = 28 + v * 190
                _text(painter, 11, x, y + 60, "AB"[v])
                for idx, code in enumerate(domain):
                    _text(painter, 9, x, y + 80 + idx * 16, str(idx + 1), MUTED)
                    _text(painter, 11, x + 16, y + 80 + idx * 16, words[code])
        _footer(painter, writer, "Mantieni l'ordine delle parole.")
    painter.end()
    return {"ok": path.is_file(), "path": str(path), "pages": pages}


def write_sample(path: Path, n_lines: int = 50) -> dict[str, Any]:
    """Una pagina di etichette sintetiche, per vedere se la riga entra ancora."""
    writer, painter = _begin(path, "Campione di densita")
    if not painter.isActive():
        return {"ok": False, "reason": "painter_inactive"}
    w, _h = _paper(painter, writer)
    _header(painter, writer, "CAMPIONE", "Etichette, non parole", "Non e' un corpus.")
    budget = (w - 56) / 2 - 40
    min_point = 11
    for i in range(n_lines):
        col, row = i // 25, i % 25
        x = 28 + col * ((w - 56) / 2)
        label = f"a{i:05d}"
        point, _adv = _fit(label, budget)
        min_point = min(min_point, point)
        baseline = 108 + row * 18
        _text(painter, 8, x, baseline, f"0{i:03d}", MUTED)
        _text(painter, point, x + 36, baseline, label)
    _footer(painter, writer, "Fixture strutturale.")
    painter.end()
    return {"ok": path.is_file(), "path": str(path), "pages": 1, "min_point": min_point}


def write_books(dest: Path | None = None) -> dict[str, Any]:
    folder = dest or OUT
    folder.mkdir(parents=True, exist_ok=True)
    d1 = write_d1(folder / "Oracolo_D1_Tracegen_A5.pdf")
    d3 = write_d3(folder / "Oracolo_D3_Tracegen_A5.pdf")
    sample = write_sample(folder / "Oracolo_campione_etichette_A5.pdf")
    return {
        "ok": bool(d1.get("ok") and d3.get("ok") and sample.get("ok")),
        "d1": d1,
        "d3": d3,
        "sample": sample,
        "certified": False,
        "definitive": False,
        "plain": "Ho scritto due PDF di prova e una pagina di etichette. Non sono la regola del libro.",
    }
