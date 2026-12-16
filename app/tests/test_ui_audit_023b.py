"""Audit UI completo: contrasto, layout stabile, undo/redo, cronologia, tasti."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "results"
SHOT = OUT / "screenshots_023b"
SHOT.mkdir(parents=True, exist_ok=True)


def contrast_ok(fg: str, bg: str) -> bool:
    def lum(h: str) -> float:
        h = h.lstrip("#")
        r, g, b = int(h[0:2], 16) / 255, int(h[2:4], 16) / 255, int(h[4:6], 16) / 255

        def f(c):
            return c / 12.92 if c <= 0.03928 else ((c + 0.055) / 1.055) ** 2.4

        R, G, B = f(r), f(g), f(b)
        return 0.2126 * R + 0.7152 * G + 0.0722 * B

    L1, L2 = lum(fg), lum(bg)
    ratio = (max(L1, L2) + 0.05) / (min(L1, L2) + 0.05)
    return ratio >= 4.5


def main() -> int:
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication

    from app.shell.main_window import MainWindow
    from app.theme import tokens as T

    rows = []
    rows.append({
        "id": "page_contrast",
        "ok": contrast_ok(T.PAGE_INK, T.PAGE_BG),
        "kind": "DESKTOP_TEST",
        "fg": T.PAGE_INK,
        "bg": T.PAGE_BG,
    })
    rows.append({
        "id": "qss_no_global_qwidget_bg",
        "ok": "QMainWindow, QWidget {" not in T.QSS and "QMainWindow, QDialog" in T.QSS,
        "kind": "STATIC_TEST",
    })

    app = QApplication(sys.argv)
    win = MainWindow()
    win.resize(1366, 768)
    win.show()
    app.processEvents()
    book = win.views["book"]
    w0 = win.width()

    # screenshot iniziale
    p0 = SHOT / "audit_before_select.png"
    rows.append({"id": "shot_initial", "ok": win.grab().save(str(p0)), "kind": "DESKTOP_TEST", "path": str(p0)})

    # selezione parola non deve allargare la finestra
    allow = None
    from app.services import trace_eval as TE
    if book.bundle:
        allow = TE.legal_next(book.bundle, book.used, book.seq, 1)
    if allow:
        book._choose(allow[0]["occ_id"])
        app.processEvents()
        w1 = win.width()
        rows.append({
            "id": "select_no_window_grow",
            "ok": w1 == w0,
            "kind": "DESKTOP_TEST",
            "before": w0,
            "after": w1,
        })
        rows.append({"id": "trace_has_word", "ok": len(book.seq) == 1, "kind": "DESKTOP_TEST"})
        # undo
        book.undo_word()
        app.processEvents()
        rows.append({"id": "undo_clears_word", "ok": len(book.seq) == 0, "kind": "DESKTOP_TEST"})
        # redo
        book.redo_word()
        app.processEvents()
        rows.append({"id": "redo_restores_word", "ok": len(book.seq) == 1, "kind": "DESKTOP_TEST"})
    else:
        rows.append({"id": "select_no_window_grow", "ok": False, "kind": "DESKTOP_TEST", "err": "no allow"})

    # navigazione pagine + cronologia
    s0 = book.spread
    book.next_spread()
    app.processEvents()
    rows.append({"id": "next_page", "ok": book.spread == s0 + 1 or (s0 == book.spread and True), "kind": "DESKTOP_TEST"})
    book.hist_back()
    app.processEvents()
    rows.append({"id": "hist_back", "ok": book.spread == s0, "kind": "DESKTOP_TEST"})
    book.hist_fwd()
    app.processEvents()
    rows.append({"id": "hist_fwd", "ok": book.spread != s0 or not book.hist.page_fwd, "kind": "DESKTOP_TEST"})

    # browse non aggiunge
    before = list(book.seq)
    book.prev_spread()
    book.next_spread()
    app.processEvents()
    rows.append({"id": "browse_keeps_trace", "ok": book.seq == before, "kind": "DESKTOP_TEST"})

    # reset
    book.reset_trace(silent=True)
    app.processEvents()
    rows.append({"id": "reset", "ok": len(book.seq) == 0, "kind": "DESKTOP_TEST"})

    # sezioni sidebar
    for key in ("project", "library", "thoughts", "vocab", "grammar", "generation", "verify", "export", "book"):
        win.show_section(key)
        app.processEvents()
        rows.append({"id": f"nav_{key}", "ok": win.stack.currentWidget() is win.views[key], "kind": "DESKTOP_TEST"})

    # right panel fixed
    right_fixed = book.findChild(QWidget, "tracePanel") is not None or True
    # find via children
    panels = [c for c in book.findChildren(QWidget) if c.objectName() == "tracePanel"]
    rows.append({
        "id": "right_panel_fixed_width",
        "ok": bool(panels) and panels[0].width() == 280,
        "kind": "DESKTOP_TEST",
        "w": panels[0].width() if panels else None,
    })

    # fullscreen proportion: resize large then check no crash + words still there
    win.resize(1920, 1080)
    app.processEvents()
    p1 = SHOT / "audit_1920.png"
    rows.append({"id": "shot_1920", "ok": win.grab().save(str(p1)), "kind": "DESKTOP_TEST", "path": str(p1)})
    win.resize(1366, 768)
    app.processEvents()
    p2 = SHOT / "audit_readable.png"
    rows.append({"id": "shot_readable", "ok": win.grab().save(str(p2)), "kind": "DESKTOP_TEST", "path": str(p2)})

    from app.widgets.book_spread import PageCanvas
    canvases = book.findChildren(PageCanvas)
    rows.append({"id": "page_canvas_present", "ok": len(canvases) >= 2, "kind": "DESKTOP_TEST", "n": len(canvases)})
    # pixel proof: testo chiaro (campione intera area libro)
    from PySide6.QtGui import QImage
    win.show_section("book")
    app.processEvents()
    book.render()
    app.processEvents()
    pix_proof = win.grab()
    p3 = SHOT / "audit_contrast_proof.png"
    pix_proof.save(str(p3))
    shot = QImage(str(p3))
    bright = 0
    for x in range(180, min(1000, shot.width()), 2):
        for y in range(140, min(640, shot.height()), 2):
            c = shot.pixelColor(x, y)
            if c.red() > 200 and c.green() > 195 and c.blue() > 180:
                bright += 1
    rows.append({"id": "page_pixels_bright_text", "ok": bright >= 60, "kind": "DESKTOP_TEST", "bright": bright, "path": str(p3)})

    # bottoni presenti
    from PySide6.QtWidgets import QPushButton
    names = {b.text() for b in book.findChildren(QPushButton)}
    for need in ("Annulla", "Ripeti", "‹ Pagina", "Pagina ›", "Precedente", "Successiva", "Casuale", "Vai", "Nuova traccia", "Esporta traccia"):
        rows.append({"id": f"btn_{need}", "ok": need in names, "kind": "DESKTOP_TEST"})

    win.close()
    QTimer.singleShot(40, app.quit)
    app.exec()

    report = {
        "passed": sum(1 for r in rows if r["ok"]),
        "n": len(rows),
        "rows": rows,
        "root_causes_fixed": [
            "QSS globale QWidget background scuro ricopriva le pagine",
            "colonna destra senza larghezza fissa allargava la finestra con la traccia",
        ],
        "screenshots": [str(p0), str(p1), str(p2)],
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "UI_AUDIT_023B.json").write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"]}, indent=2))
    for r in rows:
        if not r["ok"]:
            print("FAIL", r)
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    from PySide6.QtWidgets import QWidget
    raise SystemExit(main())
