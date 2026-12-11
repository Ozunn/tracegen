"""Screenshot empirici GUI UX follow-up (ordine Vocab-first, Mix KDP, Libro dark)."""
from __future__ import annotations

import json
import os
import shutil
import sys
import tempfile
import time
from pathlib import Path

os.environ.pop("QT_QPA_PLATFORM", None)
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QMetaObject, QTimer, QUrl, Qt
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from PySide6.QtQuickControls2 import QQuickStyle

from studio.bridge import StudioBridge
from studio.services import source_catalog as SC
from studio.services.project_store import temporary_data_dir
from studio.theme_colors import ThemeColors

OUT = ROOT / "studio" / "out" / "screens_ux"
META: dict = {"shots": [], "ok": False}


def _find(obj, pred, depth: int = 0):
    if depth > 14:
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


def _save(win: QQuickWindow, name: str, *, w: int = 1440, h: int = 900) -> None:
    win.setWidth(w)
    win.setHeight(h)
    QGuiApplication.processEvents()
    time.sleep(0.25)
    QGuiApplication.processEvents()
    path = OUT / name
    win.grabWindow().save(str(path))
    META["shots"].append({"file": name, "bytes": path.stat().st_size if path.is_file() else 0, "w": w, "h": h})


def _pick_long_index(rows) -> int:
    best_i, best_n = 0, 0
    for i, r in enumerate(list(rows or [])):
        try:
            t = str(r.get("text") or r.get("alias") or r.get("original") or r.get("display") or "")
        except Exception:
            t = ""
        if len(t) > best_n:
            best_n = len(t)
            best_i = i
    return best_i


def main() -> int:
    real = ROOT / "studio" / "data" / "project.json"
    tmp = tempfile.TemporaryDirectory(prefix="tgrab_")
    tdir = Path(tmp.name)
    if real.is_file():
        shutil.copy2(real, tdir / "project.json")
    cm = temporary_data_dir(tdir)
    cm.__enter__()
    try:
        return _run_app()
    finally:
        cm.__exit__(None, None, None)
        tmp.cleanup()


def _run_app() -> int:
    QQuickStyle.setStyle("Basic")
    app = QGuiApplication(sys.argv)
    bridge = StudioBridge()
    SC.import_all_validated()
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
        names = [
            "01_VOCAB.png",
            "02_LIBRARY.png",
            "03_ALIAS.png",
            "04_SPLIT.png",
            "05_MIX.png",
            "06_QUALITY.png",
            "07_BOOK.png",
        ]
        page_names = [
            "VocabularyPage",
            "LibraryPage",
            "AliasPage",
            "SplitPage",
            "MixPage",
            "QualityPage",
            "BookPage",
        ]
        for i, name in enumerate(names):
            win.setProperty("station", i)
            app.processEvents()
            time.sleep(0.25)
            p = _find(win, lambda o, n=page_names[i]: n in o.metaObject().className())
            if p is not None:
                for meth in ("refresh", "hydrate", "loadCached"):
                    try:
                        QMetaObject.invokeMethod(p, meth, Qt.ConnectionType.DirectConnection)
                    except Exception:
                        pass
                if i == 0:
                    try:
                        p.setProperty("panelOpen", False)
                        p.setProperty("offset", 0)
                        p.setProperty("selected", 0)
                        QMetaObject.invokeMethod(p, "refresh", Qt.ConnectionType.DirectConnection)
                    except Exception:
                        pass
                if i in (1, 2):
                    try:
                        rows = p.property("rows")
                        idx = _pick_long_index(rows)
                        p.setProperty("selected", idx)
                        if i == 2:
                            p.setProperty("editMode", False)
                    except Exception:
                        pass
            app.processEvents()
            # finestra stretta = prova wrap reale
            _save(win, name, w=1100 if i in (1, 2) else 1440, h=900)
            if i == 0 and p is not None:
                try:
                    p.setProperty("panelOpen", True)
                    app.processEvents()
                    time.sleep(0.35)
                    _save(win, "01b_VOCAB_BL_OPEN.png")
                    p.setProperty("panelOpen", False)
                except Exception as ex:
                    META["panel_open_err"] = str(ex)
            if i == 2 and p is not None:
                try:
                    p.setProperty("draftInfo", "Bozze 12: da rivedere 4, troppo simili senza bozza 3, bloccati 1.")
                    app.processEvents()
                    time.sleep(0.2)
                    _save(win, "03b_ALIAS_DRAFT_INFO.png", w=1100, h=900)
                except Exception as ex:
                    META["draft_info_err"] = str(ex)
        META["ok"] = len(META["shots"]) >= 7 and all(s["bytes"] > 1000 for s in META["shots"])
        META["n_stations"] = 7
        META["order"] = "vocab_first"
        META["sandbox"] = True
        (OUT / "META.json").write_text(json.dumps(META, indent=2), encoding="utf-8")
        print(json.dumps(META, ensure_ascii=False))
        app.quit()

    QTimer.singleShot(700, go)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
