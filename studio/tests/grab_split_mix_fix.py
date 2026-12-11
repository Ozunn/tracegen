"""Screenshot empirici Spezza 2-colonne + Mix cursori lunghi."""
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
from studio.services import alias_service as AS
from studio.services import phrase_library as PL
from studio.services import split_service as SP
from studio.services.project_store import temporary_data_dir
from studio.theme_colors import ThemeColors

OUT = ROOT / "studio" / "out" / "screens_split_mix"
META: dict = {"shots": [], "ok": False}


def _find(obj, pred, depth: int = 0):
    if depth > 16:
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


def _save(win: QQuickWindow, name: str) -> None:
    win.setWidth(1366)
    win.setHeight(800)
    QGuiApplication.processEvents()
    time.sleep(0.3)
    path = OUT / name
    win.grabWindow().save(str(path))
    META["shots"].append({"file": name, "bytes": path.stat().st_size if path.is_file() else 0})


def main() -> int:
    real = ROOT / "studio" / "data" / "project.json"
    tmp = tempfile.TemporaryDirectory(prefix="tgsm_")
    tdir = Path(tmp.name)
    if real.is_file():
        shutil.copy2(real, tdir / "project.json")
    cm = temporary_data_dir(tdir)
    cm.__enter__()
    try:
        return _run()
    finally:
        cm.__exit__(None, None, None)
        tmp.cleanup()


def _run() -> int:
    QQuickStyle.setStyle("Basic")
    app = QGuiApplication(sys.argv)
    bridge = StudioBridge()
    # assicura token per Spezza
    try:
        PL.import_paths([str(ROOT / "studio" / "data" / "sample_phrases.txt")])
        AS.auto_draft_missing(40, refresh_similar=True)
        for p in AS.pairs("")[:15]:
            if (p.get("alias") or "").strip():
                AS.set_alias(p["id"], p["alias"], "APPROVATO_AUTORE")
        SP.rebuild_tokens(only_approved=False, experimental_drafts=True)
    except Exception as ex:
        META["prep_err"] = str(ex)

    theme = ThemeColors()
    engine = QQmlApplicationEngine()
    qml = ROOT / "studio" / "qml"
    engine.addImportPath(str(qml))
    engine.rootContext().setContextProperty("bridge", bridge)
    engine.rootContext().setContextProperty("Theme", theme)
    engine.load(QUrl.fromLocalFile(str(qml / "main.qml")))
    if not engine.rootObjects():
        return 2
    win = engine.rootObjects()[0]
    if not isinstance(win, QQuickWindow):
        return 3
    OUT.mkdir(parents=True, exist_ok=True)
    win.show()
    app.processEvents()

    def go() -> None:
        win.setProperty("settingsOpen", False)
        win.setProperty("station", 3)
        app.processEvents()
        time.sleep(0.35)
        sp = _find(win, lambda o: "SplitPage" in o.metaObject().className())
        if sp is not None:
            QMetaObject.invokeMethod(sp, "refresh", Qt.ConnectionType.DirectConnection)
        app.processEvents()
        _save(win, "01_SPLIT_TWO_COLS.png")

        win.setProperty("station", 4)
        app.processEvents()
        time.sleep(0.35)
        mp = _find(win, lambda o: "MixPage" in o.metaObject().className())
        if mp is not None:
            QMetaObject.invokeMethod(mp, "hydrate", Qt.ConnectionType.DirectConnection)
            QMetaObject.invokeMethod(mp, "pushMix", Qt.ConnectionType.DirectConnection)
        app.processEvents()
        time.sleep(0.25)
        _save(win, "02_MIX_SLIDERS.png")

        META["ok"] = len(META["shots"]) == 2 and all(s["bytes"] > 1000 for s in META["shots"])
        (OUT / "META.json").write_text(json.dumps(META, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(META, ensure_ascii=False))
        app.quit()

    QTimer.singleShot(900, go)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
