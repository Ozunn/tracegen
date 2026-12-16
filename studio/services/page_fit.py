"""Capienza della pagina. Stessi numeri del renderer ufficiale.

Non e' un secondo impaginatore e non giudica le frasi.
Un frammento sta tutto su una riga: se e' piu' largo della colonna, non entra.
Piu' frammenti possono stare sulla stessa riga.
"""
from __future__ import annotations

from typing import Any

from reportlab.lib.pagesizes import A5
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont

from studio.services.oracle_24_render import GARAMOND, NOTO

GAP = 8
TOP = 506.0
FLOOR = 52.0
SIZES = (10.5, 10.25, 10, 9.75, 9.5, 9.25, 9)
CHOICE_RULE = 137.0
_READY = False


def content_width() -> float:
    """Margine interno 35 e margine esterno 25, su ogni pagina."""
    return float(A5[0]) - 60.0


def ensure_fonts() -> None:
    global _READY
    if _READY:
        return
    for name, filename in (
        ("Body", "EBGaramond12-Regular.ttf"),
        ("Bold", "EBGaramond12-Bold.ttf"),
        ("Italic", "EBGaramond12-Italic.ttf"),
    ):
        pdfmetrics.registerFont(TTFont(name, str(GARAMOND / filename)))
    for name, filename in (("Num", "NotoSans-Regular.ttf"), ("NumBold", "NotoSans-Bold.ttf")):
        pdfmetrics.registerFont(TTFont(name, str(NOTO / filename)))
    _READY = True


def pack_lines(bank: list[str], width: float, size: float) -> list[list[tuple[int, str, float, float]]]:
    """Copia del calcolo in render_book.py: numero + testo + 8 punti di aria."""
    lines: list[list[tuple[int, str, float, float]]] = []
    line: list[tuple[int, str, float, float]] = []
    used = 0.0
    for number, frag in enumerate(bank, 1):
        label_w = pdfmetrics.stringWidth(str(number), "NumBold", size * 0.78) + 4
        text_w = pdfmetrics.stringWidth(frag, "Body", size)
        total = label_w + text_w
        if total > width:
            raise ValueError("frammento_piu_largo_della_riga")
        if line and used + GAP + total > width:
            lines.append(line)
            line = []
            used = 0.0
        if line:
            used += GAP
        line.append((number, frag, label_w, text_w))
        used += total
    if line:
        lines.append(line)
    return lines


def text_fit(bank: list[str]) -> dict[str, Any]:
    ensure_fonts()
    width = content_width()
    last_lines = 0
    for size in SIZES:
        try:
            lines = pack_lines(bank, width, size)
        except ValueError:
            return {"ok": False, "reason": "frammento_piu_largo_della_riga", "width": round(width, 2)}
        leading = max(11.5, size * 1.25)
        last_lines = len(lines)
        if TOP - (len(lines) - 1) * leading >= FLOOR:
            return {
                "ok": True,
                "fragments": len(bank),
                "lines": len(lines),
                "font_pt": size,
                "leading": round(leading, 3),
                "width": round(width, 2),
                "floor": FLOOR,
            }
    return {
        "ok": False,
        "reason": "overflow_verticale",
        "fragments": len(bank),
        "lines": last_lines,
        "width": round(width, 2),
        "floor": FLOOR,
    }


def choice_fit(count: int) -> dict[str, Any]:
    """I numeri della porta stanno in righe da 10. La riga di chiusura e' a 137 punti dal titolo."""
    rows = (count + 9) // 10 if count else 0
    last = 0.0 if rows == 0 else 22 + (rows - 1) * 11.8
    return {
        "ok": last + 2 < CHOICE_RULE,
        "count": count,
        "rows": rows,
        "last_baseline_offset": round(last, 2),
        "rule_offset": CHOICE_RULE,
    }
