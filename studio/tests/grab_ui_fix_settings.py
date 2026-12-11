"""Screenshot empirici: Vocab 1 icona BL, Alias frase, Impostazioni."""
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

OUT = ROOT / "studio" / "out" / "screens_fix"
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
    QGuiApplication.processEvents()
    path = OUT / name
    win.grabWindow().save(str(path))
    META["shots"].append({"file": name, "bytes": path.stat().st_size if path.is_file() else 0})


def main() -> int:
    real = ROOT / "studio" / "data" / "project.json"
    tmp = tempfile.TemporaryDirectory(prefix="tfix_")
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
        # Vocab
        win.setProperty("station", 0)
        win.setProperty("settingsOpen", False)
        app.processEvents()
        time.sleep(0.3)
        vp = _find(win, lambda o: "VocabularyPage" in o.metaObject().className())
        if vp is not None:
            vp.setProperty("panelOpen", False)
            vp.setProperty("offset", 0)
            QMetaObject.invokeMethod(vp, "refresh", Qt.ConnectionType.DirectConnection)
            vp.setProperty("selected", 0)
        app.processEvents()
        _save(win, "01_VOCAB_ONE_ICON.png")
        if vp is not None:
            vp.setProperty("panelOpen", True)
            app.processEvents()
            time.sleep(0.35)
            _save(win, "01b_VOCAB_HANDLE_OPEN.png")
            vp.setProperty("panelOpen", False)

        # Alias: seleziona riga Da rivedere se presente
        win.setProperty("station", 2)
        app.processEvents()
        time.sleep(0.3)
        ap = _find(win, lambda o: "AliasPage" in o.metaObject().className())
        if ap is not None:
            QMetaObject.invokeMethod(ap, "refresh", Qt.ConnectionType.DirectConnection)
            app.processEvents()
            pick = 0
            body_expect = ""
            try:
                pairs = json.loads(bridge.listPairs(""))
                for i, r in enumerate(pairs.get("rows") or []):
                    alias = (r.get("alias") or "").strip()
                    if r.get("status") == "DA_RIVEDERE" and not alias:
                        pick = i
                        body_expect = r.get("original") or ""
                        break
            except Exception as ex:
                META["alias_pick_err"] = str(ex)
            ap.setProperty("selected", pick)
            ap.setProperty("editMode", False)
            QMetaObject.invokeMethod(ap, "syncPreview", Qt.ConnectionType.DirectConnection)
            app.processEvents()
            body = str(ap.property("previewBody") or "")
            META["alias_preview_body"] = body[:160]
            META["alias_expect_prefix"] = body_expect[:40]
            META["alias_preview_ok"] = (
                len(body) > 20
                and "nessuna bozza" not in body.lower()
                and (not body_expect or body.startswith(body_expect[:24]))
            )
        app.processEvents()
        _save(win, "02_ALIAS_PREVIEW_PHRASE.png")

        # Settings
        win.setProperty("settingsOpen", True)
        app.processEvents()
        time.sleep(0.3)
        _save(win, "03_SETTINGS.png")
        win.setProperty("settingsOpen", False)

        META["ok"] = (
            len(META["shots"]) >= 3
            and all(s["bytes"] > 1000 for s in META["shots"])
            and META.get("alias_preview_ok") is True
        )
        (OUT / "META.json").write_text(json.dumps(META, indent=2, ensure_ascii=False), encoding="utf-8")
        print(json.dumps(META, ensure_ascii=False))
        app.quit()

    QTimer.singleShot(800, go)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
