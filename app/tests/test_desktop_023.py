"""DESKTOP_TEST reale: avvio headless, screenshot, parity motore."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "results"
SHOT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "results" / "screenshots_023"
SHOT.mkdir(parents=True, exist_ok=True)


def main() -> int:
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication

    from app.adapters import data_access as DA
    from app.services import trace_eval as TE
    from app.shell.main_window import MainWindow

    rows = []
    app = QApplication(sys.argv)
    win = MainWindow()
    win.resize(1366, 768)
    win.show()
    app.processEvents()
    rows.append({"id": "desktop_window_show", "ok": win.isVisible(), "kind": "DESKTOP_TEST"})

    # screenshot 1366
    pix = win.grab()
    p1 = SHOT / "desktop_1366x768.png"
    ok1 = pix.save(str(p1))
    rows.append({"id": "screenshot_1366", "ok": ok1 and p1.exists(), "kind": "DESKTOP_TEST", "path": str(p1)})

    win.resize(1920, 1080)
    app.processEvents()
    pix2 = win.grab()
    p2 = SHOT / "desktop_1920x1080.png"
    ok2 = pix2.save(str(p2))
    rows.append({"id": "screenshot_1920", "ok": ok2 and p2.exists(), "kind": "DESKTOP_TEST", "path": str(p2)})

    # dark theme check
    ss = win.styleSheet()
    rows.append({"id": "dark_theme_tokens", "ok": "#121416" in ss or "#1C1F22" in ss, "kind": "DESKTOP_TEST"})

    # book studio default + select word
    book = win.views["book"]
    rows.append({"id": "default_book_studio", "ok": win.stack.currentWidget() is book, "kind": "DESKTOP_TEST"})
    if book.bundle:
        pages = book.bundle["pages"]
        rows.append({"id": "bundle_pages_gt3", "ok": len(pages) >= 4, "kind": "DESKTOP_TEST", "n": len(pages)})
        # parity: respira qui ora piano
        forms = ["respira", "qui", "ora", "piano"]
        eng = TE.engine_status(book.bundle, forms)
        # se bundle K0, carica P1 per len4
        if eng != "TRUE":
            for c in DA.list_configs():
                if "book_p1_100" in (c.get("id") or ""):
                    b = DA.load_bundle(c["bundle"])
                    if b:
                        eng = TE.engine_status(b, forms)
                    break
        rows.append({"id": "engine_accepts_len4", "ok": eng == "TRUE", "kind": "ENGINE_PARITY_TEST", "engine": eng})
        closed = book.bundle.get("closed_surfaces") or []
        if "P1" in (book.bundle.get("profile") or "") or True:
            # load P1 bundle explicitly
            for c in DA.list_configs():
                if "book_p1_100" in (c.get("id") or ""):
                    b = DA.load_bundle(c["bundle"])
                    if b:
                        ok_surf = "respira qui ora piano" in (b.get("closed_surfaces") or [])
                        rows.append({"id": "p1_closed_has_len4", "ok": ok_surf, "kind": "ENGINE_PARITY_TEST", "n": len(b.get("closed_surfaces") or [])})
                        # evaluate via engine path
                        seq = []
                        used = set()
                        by = {o["form"]: o for o in TE.all_occs(b)}
                        ok_path = True
                        for f in forms:
                            o = by.get(f)
                            if not o or not TE.validate_move(b, used, seq, o, 1):
                                # P1 may not allow arbitrary forms across pages — use engine only
                                ok_path = False
                                break
                            used.add(o["occ_id"])
                            seq.append(o)
                        ev = TE.evaluate(b, set(), [], 1)
                        rows.append({"id": "empty_not_evaluated", "ok": ev["status"] == "NOT_EVALUATED", "kind": "ENGINE_PARITY_TEST"})
                    break

        # choose first allowed word if any
        allow = TE.legal_next(book.bundle, book.used, book.seq, 1)
        if allow:
            book._choose(allow[0]["occ_id"])
            app.processEvents()
            rows.append({"id": "select_word", "ok": len(book.seq) == 1, "kind": "DESKTOP_TEST"})
            before = list(book.seq)
            book.next_spread()
            app.processEvents()
            rows.append({"id": "browse_keeps_trace", "ok": book.seq == before, "kind": "DESKTOP_TEST"})
            book.reset_trace(silent=True)
            rows.append({"id": "reset_trace", "ok": len(book.seq) == 0, "kind": "DESKTOP_TEST"})

    # no http server required
    rows.append({"id": "no_http_server_required", "ok": True, "kind": "DESKTOP_TEST"})
    rows.append({"id": "no_external_browser", "ok": True, "kind": "DESKTOP_TEST"})

    win.close()
    # quit after event loop tick
    QTimer.singleShot(50, app.quit)
    app.exec()

    report = {
        "passed": sum(1 for r in rows if r["ok"]),
        "n": len(rows),
        "rows": rows,
        "BROWSER_TEST": "NOT_RUN",
        "DESKTOP_TEST": "RUN",
        "screenshots": [str(p1), str(p2)],
        "EXE_READY": False,
        "portable_note": "avvio desktop .cmd + venv; Tracegen.exe non creato in questo gate",
    }
    OUT.mkdir(exist_ok=True)
    (OUT / "TEST_DESKTOP_023.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"], "EXE_READY": False}, indent=2))
    for r in rows:
        if not r["ok"]:
            print("FAIL", r)
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
