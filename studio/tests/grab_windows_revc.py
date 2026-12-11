"""Screenshot Windows reali REV.C — Book workflow distinti + stazioni."""
from __future__ import annotations

import hashlib
import json
import os
import sys
import time
from pathlib import Path

os.environ.pop("QT_QPA_PLATFORM", None)

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QMetaObject, QUrl, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from PySide6.QtQuickControls2 import QQuickStyle

from studio.bridge import StudioBridge
from studio.services import book_service as BS
from studio.services import mix_service as MX
from studio.services import quality_service as QS
from studio.services.project_store import load_snapshot
from studio.theme_colors import ThemeColors

OUT = ROOT / "studio" / "out" / "screens_revc"
META: dict = {
    "revision": "035_REV_C",
    "environment": "Windows native Qt",
    "platform": sys.platform,
    "shots": [],
    "hashes": {},
}


def _find(obj, pred, depth: int = 0):
    if depth > 12:
        return None
    try:
        if pred(obj):
            return obj
    except Exception:
        pass
    for c in obj.children():
        r = _find(c, pred, depth + 1)
        if r is not None:
            return r
    return None


def _save(win: QQuickWindow, name: str, w: int, h: int, note: str = "") -> Path:
    win.setWidth(w)
    win.setHeight(h)
    QGuiApplication.processEvents()
    time.sleep(0.3)
    QGuiApplication.processEvents()
    img = win.grabWindow()
    path = OUT / name
    img.save(str(path))
    digest = hashlib.sha256(path.read_bytes()).hexdigest().upper() if path.is_file() else ""
    META["hashes"][name] = digest
    META["shots"].append(
        {
            "file": name,
            "note": note,
            "resolution": f"{w}x{h}",
            "bytes": path.stat().st_size if path.is_file() else 0,
            "sha256": digest,
        }
    )
    return path


def _refresh_named(win, class_substr: str) -> None:
    page = _find(win, lambda o: class_substr in o.metaObject().className())
    if page is None:
        return
    QMetaObject.invokeMethod(page, "refresh", Qt.ConnectionType.DirectConnection)
    QGuiApplication.processEvents()


def _set_book_state(win, seq: list, feedback: str, spread: int = 0) -> None:
    book = _find(win, lambda o: "BookPage" in o.metaObject().className())
    if book is None:
        return
    book.setProperty("seq", seq)
    book.setProperty("feedback", feedback)
    book.setProperty("spread", spread)
    QGuiApplication.processEvents()
    time.sleep(0.2)


def main() -> int:
    QQuickStyle.setStyle("Basic")
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QGuiApplication(sys.argv)
    bridge = StudioBridge()
    theme = ThemeColors()
    engine = QQmlApplicationEngine()
    qml = ROOT / "studio" / "qml"
    engine.addImportPath(str(qml))
    engine.rootContext().setContextProperty("bridge", bridge)
    engine.rootContext().setContextProperty("Theme", theme)
    engine.load(QUrl.fromLocalFile(str(qml / "main.qml")))
    if not engine.rootObjects():
        print("QML load failed", file=sys.stderr)
        return 2
    win = engine.rootObjects()[0]
    if not isinstance(win, QQuickWindow):
        return 3
    OUT.mkdir(parents=True, exist_ok=True)
    win.show()
    app.processEvents()

    def go() -> None:
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        snap = MX.build_snapshot(35) if MX.preview_feasibility().get("possible") else {}
        if snap.get("ok"):
            QS.run_quality()
        pages = []
        if snap.get("ok"):
            pages = list((load_snapshot(snap["snapshot_id"]) or {}).get("pages") or [])

        win.setProperty("station", 0)
        app.processEvents()
        _refresh_named(win, "LibraryPage")
        _save(win, "01_LIBRARY_POPULATED.png", 1920, 1080, "libreria popolata")

        win.setProperty("station", 1)
        app.processEvents()
        _refresh_named(win, "AliasPage")
        _save(win, "02_ALIAS_COMPARISON.png", 1920, 1080, "confronto originale/alias")

        win.setProperty("station", 2)
        app.processEvents()
        _refresh_named(win, "SplitPage")
        _save(win, "03_SPLIT_CONTEXT.png", 1920, 1080, "spezza contesto")

        win.setProperty("station", 3)
        app.processEvents()
        mixp = _find(win, lambda o: "MixPage" in o.metaObject().className())
        if mixp:
            QMetaObject.invokeMethod(mixp, "hydrate", Qt.ConnectionType.DirectConnection)
        _save(win, "04_MIX_FEASIBLE.png", 1920, 1080, "mix fattibile 8/2/50")

        MX.update_mix(n_pages=16, density=2, family_balance=50)
        if mixp:
            QMetaObject.invokeMethod(mixp, "hydrate", Qt.ConnectionType.DirectConnection)
        app.processEvents()
        _save(win, "05_MIX_IMPOSSIBLE.png", 1920, 1080, "mix BLOCKED 16 pagine")

        MX.update_mix(n_pages=8, density=2, family_balance=50)
        win.setProperty("station", 4)
        app.processEvents()
        qp = _find(win, lambda o: "QualityPage" in o.metaObject().className())
        if qp:
            QMetaObject.invokeMethod(qp, "loadCached", Qt.ConnectionType.DirectConnection)
        _save(win, "06_QUALITY_RESULTS.png", 1920, 1080, "tabella qualita'")

        # Book workflow: open -> first choice -> progress -> complete -> undo -> restart
        win.setProperty("station", 5)
        app.processEvents()
        _refresh_named(win, "BookPage")
        _set_book_state(win, [], "Apertura libro — traccia vuota", 0)
        _save(win, "07_BOOK_OPEN.png", 1920, 1080, "apertura")

        seq: list = []
        if pages:
            p0 = pages[0]
            form0 = (p0.get("forms") or ["?"])[0]
            v0 = BS.validate_choice([], p0, form0)
            if v0.get("ok"):
                seq = [{
                    "family_id": p0["family_id"],
                    "symbol": p0["symbol"],
                    "form": form0,
                    "page_id": p0["page_id"],
                }]
                _set_book_state(win, seq, "Scelta iniziale: " + form0, 0)
        _save(win, "08_BOOK_FIRST_CHOICE.png", 1920, 1080, "scelta iniziale")

        # avanzamento: continua lungo path se possibile
        if pages and seq:
            path = list(pages[0].get("path") or [])
            for step in range(1, min(3, len(path))):
                target_sym = path[step]
                cand = next(
                    (p for p in pages
                     if p.get("family_id") == seq[0]["family_id"]
                     and p.get("symbol") == target_sym),
                    None,
                )
                if not cand:
                    break
                form = (cand.get("forms") or [None])[0]
                if not form:
                    break
                vr = BS.validate_choice(seq, cand, form)
                if not vr.get("ok"):
                    break
                seq = seq + [{
                    "family_id": cand["family_id"],
                    "symbol": cand["symbol"],
                    "form": form,
                    "page_id": cand["page_id"],
                }]
            _set_book_state(
                win, seq, "Avanzamento traccia (" + str(len(seq)) + " passi)", 1
            )
        _save(win, "09_BOOK_PROGRESS.png", 1920, 1080, "avanzamento")

        if pages and seq:
            # completa fino a fine path famiglia
            path = list(pages[0].get("path") or [])
            fam = seq[0]["family_id"]
            while len(seq) < len(path):
                target_sym = path[len(seq)]
                cand = next(
                    (p for p in pages
                     if p.get("family_id") == fam and p.get("symbol") == target_sym),
                    None,
                )
                if not cand:
                    break
                form = (cand.get("forms") or [None])[0]
                if not form:
                    break
                vr = BS.validate_choice(seq, cand, form)
                if not vr.get("ok"):
                    break
                seq = seq + [{
                    "family_id": cand["family_id"],
                    "symbol": cand["symbol"],
                    "form": form,
                    "page_id": cand["page_id"],
                }]
            _set_book_state(win, seq, "Traccia completa", max(0, (len(pages) - 1) // 2))
        _save(win, "10_BOOK_TRACE_COMPLETE.png", 1920, 1080, "traccia completa")

        if seq:
            undone = seq[:-1]
            _set_book_state(win, undone, "Ultima scelta annullata", 0)
        _save(win, "11_BOOK_UNDO.png", 1920, 1080, "annullamento")

        _set_book_state(win, [], "Traccia vuota — ripartenza", 0)
        _save(win, "12_BOOK_RESTART.png", 1920, 1080, "ripartenza")

        win.setProperty("station", 0)
        _refresh_named(win, "LibraryPage")
        _save(win, "13_RESPONSIVE_SMALL.png", 1280, 720, "responsive 720p")

        win.setProperty("station", 3)
        if mixp:
            QMetaObject.invokeMethod(mixp, "hydrate", Qt.ConnectionType.DirectConnection)
        _save(win, "14_DPI_MIX.png", 1600, 900, "mix 1600x900")

        # prova anti-identici 07 vs 10
        h7 = META["hashes"].get("07_BOOK_OPEN.png", "")
        h10 = META["hashes"].get("10_BOOK_TRACE_COMPLETE.png", "")
        META["book_open_vs_complete_distinct"] = bool(h7 and h10 and h7 != h10)

        (OUT / "META.json").write_text(
            json.dumps(META, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps({
            "ok": True,
            "n_shots": len(META["shots"]),
            "book_distinct": META["book_open_vs_complete_distinct"],
            "out": str(OUT),
        }, ensure_ascii=False))
        app.quit()

    from PySide6.QtCore import QTimer
    QTimer.singleShot(400, go)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
