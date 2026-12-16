"""I simboli sulle pagine devono seguire il preset carta (scura/chiara)."""
from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))


def main() -> int:
    from PySide6.QtWidgets import QApplication

    from app.theme import tokens as T
    from app.widgets.book_spread import BookSpread

    app = QApplication.instance() or QApplication(sys.argv)
    book = BookSpread()
    page = {
        "symbol": "square",
        "sequence_miniature": ["square", "triangle", "rhombus", "circle"],
        "occurrences": [{"occ_id": "o1", "form": "meriti"}],
    }
    book.set_spread(page, page, 1, 2, {"o1"}, set())

    scura = T.PAPER_PRESETS["scura"]
    chiara = T.PAPER_PRESETS["chiara"]

    book.set_paper_preset("scura")
    sym_dark = book.left.sym.styleSheet()
    assert scura["ink"] in sym_dark, sym_dark
    assert "#2a2620" not in sym_dark.lower()
    assert scura["dim"] in book.left.head.styleSheet()

    book.set_paper_preset("chiara")
    sym_light = book.left.sym.styleSheet()
    assert chiara["ink"] in sym_light, sym_light
    assert chiara["dim"] in book.left.head.styleSheet()

    print("PASS paper_symbol_contrast")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
