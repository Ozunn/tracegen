"""Quante voci corte entrano davvero in una pagina A5.

La prova usa parole del dizionario D4 solo come sagome. Non sono frasi nuove.
"""
from __future__ import annotations

from typing import Any

from studio.services.oracle_d4 import load as load_d4

MM = 72.0 / 25.4
W = 148 * MM
H = 210 * MM
INNER = 15 * MM
OUTER = 12 * MM
TOP = 18 * MM
BOTTOM = 16 * MM
WIDTH = W - INNER - OUTER
ROOM = H - TOP - BOTTOM
TEXT = "Times New Roman"


def sample_forms(count: int = 300) -> list[str]:
    seen: list[str] = []
    bag: set[str] = set()
    for row in load_d4()["rows"]:
        for token in str(row["text"]).split():
            key = token.casefold().strip(".,:;!?")
            if len(key) > 2 and key not in bag:
                bag.add(key)
                seen.append(token.strip(".,:;!?"))
            if len(seen) >= count:
                return seen
    return seen


def _face(painter, point: float):
    from PySide6.QtGui import QFont

    font = QFont(TEXT)
    font.setPointSizeF(point)
    painter.setFont(font)
    return painter.fontMetrics()


def _lines_for(painter, labels: list[str], point: float) -> tuple[int, int]:
    metrics = _face(painter, point)
    leading = max(point * 1.22, float(metrics.lineSpacing()))
    space = float(metrics.horizontalAdvance(" "))
    gap = space * 2.2
    lines = 1
    cursor = 0.0
    fitted = 0
    for label in labels:
        width = float(metrics.horizontalAdvance(label))
        if cursor and cursor + gap + width > WIDTH:
            lines += 1
            cursor = 0.0
        elif cursor:
            cursor += gap
        cursor += width
        if (lines - 1) * leading + point <= ROOM:
            fitted += 1
    available = int(ROOM // leading)
    return lines, available if available else fitted


def measure(painter) -> dict[str, Any]:
    forms = sample_forms(300)
    triples = [f"{forms[i]} {forms[i + 1]} {forms[i + 2]}" for i in range(0, 300, 3)]
    sizes = []
    for point in (10.5, 10.0, 9.5):
        word_lines, word_room = _lines_for(painter, forms, point)
        triple_lines, triple_room = _lines_for(painter, triples, point)
        labeled = [f"A{index + 1} {word}" for index, word in enumerate(forms)]
        label_lines, label_room = _lines_for(painter, labeled, point)
        sizes.append({
            "font_pt": point,
            "forms": len(forms),
            "word_lines": word_lines,
            "word_lines_available": word_room,
            "words_fit_one_page": word_lines <= word_room,
            "triple_lines": triple_lines,
            "triple_lines_available": triple_room,
            "triples_fit_one_page": triple_lines <= triple_room,
            "labeled_lines": label_lines,
            "labeled_fit_one_page": label_lines <= label_room,
            "diagnostic_only": True,
        })
    return {"ok": True, "sizes": sizes, "distinct_forms_sampled": len(forms), "not_a_corpus": True}
