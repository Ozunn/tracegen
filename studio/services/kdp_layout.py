"""Preset Amazon KDP (trim + margini) e stima parole/pagina."""
from __future__ import annotations

from typing import Any

# Fonte: KDP Help — Set Trim Size, Bleed, and Margins (no bleed, outside >= 0.25")
# Gutter dipende dal page count.

_PRESETS: list[dict[str, Any]] = [
    # A5 ISO 148x210 mm = 5.83" x 8.27" (mandato 036 / contratto pipeline)
    {
        "id": "kdp_a5",
        "label": "A5 148 x 210 mm (5.83\" x 8.27\")",
        "w_in": 5.83,
        "h_in": 8.27,
    },
    {"id": "kdp_5x8", "label": "5\" x 8\" (12.7 x 20.3 cm)", "w_in": 5.0, "h_in": 8.0},
    {"id": "kdp_5_06x7_81", "label": "5.06\" x 7.81\"", "w_in": 5.06, "h_in": 7.81},
    {"id": "kdp_5_25x8", "label": "5.25\" x 8\"", "w_in": 5.25, "h_in": 8.0},
    {"id": "kdp_5_5x8_5", "label": "5.5\" x 8.5\"", "w_in": 5.5, "h_in": 8.5},
    {"id": "kdp_6x9", "label": "6\" x 9\" (standard)", "w_in": 6.0, "h_in": 9.0},
    {"id": "kdp_6_14x9_21", "label": "6.14\" x 9.21\"", "w_in": 6.14, "h_in": 9.21},
    {"id": "kdp_7x10", "label": "7\" x 10\"", "w_in": 7.0, "h_in": 10.0},
    {"id": "kdp_8_5x11", "label": "8.5\" x 11\"", "w_in": 8.5, "h_in": 11.0},
]


def list_presets() -> dict[str, Any]:
    return {"ok": True, "presets": _PRESETS, "source": "Amazon KDP trim sizes (paperback)"}


def gutter_in(page_count: int) -> float:
    n = max(24, int(page_count or 24))
    if n <= 150:
        return 0.375
    if n <= 300:
        return 0.5
    if n <= 500:
        return 0.625
    if n <= 700:
        return 0.75
    return 0.875


def outside_margin_in(*, bleed: bool = False) -> float:
    return 0.375 if bleed else 0.25


def estimate_budget(
    preset_id: str,
    n_pages: int,
    *,
    font_pt: float = 11.0,
    line_spacing: float = 1.15,
    bleed: bool = False,
) -> dict[str, Any]:
    pid = (preset_id or "kdp_a5").strip() or "kdp_a5"
    preset = next((p for p in _PRESETS if p["id"] == pid), None)
    if not preset:
        return {"ok": False, "reason": "unknown_preset", "allowed": [p["id"] for p in _PRESETS]}
    pages = max(4, min(200, int(n_pages or 4)))
    # KDP min paperback body often 24; segnaliamo ma non blocchiamo sotto 24 in studio
    out_m = outside_margin_in(bleed=bleed)
    gut = gutter_in(pages)
    usable_w = max(0.5, float(preset["w_in"]) - out_m - gut)
    usable_h = max(0.5, float(preset["h_in"]) - 2 * out_m)
    # stima grezza: ~ chars per inch * area / word length
    chars_per_inch = 72.0 / max(6.0, font_pt) * 1.6
    lines = int(usable_h / ((font_pt / 72.0) * line_spacing * 1.35))
    chars_line = int(usable_w * chars_per_inch)
    chars_page = max(80, lines * chars_line)
    words_page = max(40, int(chars_page / 5.2))
    words_book = words_page * pages
    warn: list[str] = []
    if pages < 24:
        warn.append("KDP paperback: sotto 24 pagine il formato stampa puo' non essere accettato.")
    return {
        "ok": True,
        "preset_id": preset_id,
        "label": preset["label"],
        "trim_in": {"w": preset["w_in"], "h": preset["h_in"]},
        "margins_in": {
            "outside": out_m,
            "gutter": gut,
            "bleed": bleed,
            "fixed": True,
            "note": "Margini KDP fissi; gli altri cursori devono adattarsi al budget.",
        },
        "n_pages": pages,
        "font_pt": font_pt,
        "words_per_page_est": words_page,
        "words_book_est": words_book,
        "chars_per_page_est": chars_page,
        "warnings": warn,
        "source": "https://kdp.amazon.com/help/topic/GVBQ3CMEQW3W2VL6",
    }
