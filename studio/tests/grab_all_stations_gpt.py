"""Screenshot di tutte le stazioni + Settings per Must Review GPT."""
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

OUT = ROOT / "studio" / "out" / "screens_gpt"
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
    time.sleep(0.28)
    QGuiApplication.processEvents()
    path = OUT / name
    win.grabWindow().save(str(path))
    META["shots"].append({"file": name, "bytes": path.stat().st_size if path.is_file() else 0})


def main() -> int:
    real = ROOT / "studio" / "data" / "project.json"
    tmp = tempfile.TemporaryDirectory(prefix="tgpt_")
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
    try:
        SC.import_all_validated()
    except Exception:
        pass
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
            ("01_VOCABOLARIO.png", 0, "VocabularyPage"),
            ("02_LIBRERIA.png", 1, "LibraryPage"),
            ("03_ALIAS.png", 2, "AliasPage"),
            ("04_SPEZZA.png", 3, "SplitPage"),
            ("05_MIX.png", 4, "MixPage"),
            ("06_QUALITA.png", 5, "QualityPage"),
            ("07_LIBRO.png", 6, "BookPage"),
        ]
        win.setProperty("settingsOpen", False)
        for fname, idx, cls in names:
            win.setProperty("station", idx)
            app.processEvents()
            time.sleep(0.3)
            p = _find(win, lambda o, c=cls: c in o.metaObject().className())
            if p is not None:
                for meth in ("refresh", "hydrate", "pushMix", "syncPreview"):
                    try:
                        QMetaObject.invokeMethod(p, meth, Qt.ConnectionType.DirectConnection)
                    except Exception:
                        pass
            app.processEvents()
            _save(win, fname)
            if idx == 0 and p is not None:
                try:
                    p.setProperty("panelOpen", True)
                    app.processEvents()
                    time.sleep(0.3)
                    _save(win, "01b_VOCAB_BLACKLIST.png")
                    p.setProperty("panelOpen", False)
                except Exception:
                    pass
        win.setProperty("settingsOpen", True)
        app.processEvents()
        time.sleep(0.3)
        _save(win, "08_IMPOSTAZIONI.png")
        win.setProperty("settingsOpen", False)
        META["ok"] = len(META["shots"]) >= 8 and all(s["bytes"] > 1000 for s in META["shots"])
        (OUT / "META.json").write_text(json.dumps(META, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(META, ensure_ascii=False))
        app.quit()

    QTimer.singleShot(800, go)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
