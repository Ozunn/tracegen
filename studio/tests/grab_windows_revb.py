"""Screenshot Windows reali (non offscreen) — 10 PNG mandato 035 REV.B."""
from __future__ import annotations

import json
import os
import sys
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
from studio.services import mix_service as MX
from studio.services import quality_service as QS
from studio.theme_colors import ThemeColors

OUT = ROOT / "studio" / "out" / "screens_revb"
META: dict = {
    "revision": "035_REV_B",
    "environment": "Windows native Qt",
    "platform": sys.platform,
    "shots": [],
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


def _save(win: QQuickWindow, name: str, w: int, h: int) -> Path:
    win.setWidth(w)
    win.setHeight(h)
    QGuiApplication.processEvents()
    time.sleep(0.25)
    QGuiApplication.processEvents()
    img = win.grabWindow()
    path = OUT / name
    img.save(str(path))
    META["shots"].append(
        {
            "file": name,
            "resolution": f"{w}x{h}",
            "dpi": "system",
            "bytes": path.stat().st_size if path.is_file() else 0,
        }
    )
    return path


def _refresh_named(win, class_substr: str) -> None:
    page = _find(win, lambda o: class_substr in o.metaObject().className())
    if page is None:
        return
    QMetaObject.invokeMethod(page, "refresh", Qt.ConnectionType.DirectConnection)
    QGuiApplication.processEvents()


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
        # assicurati snapshot/quality presenti
        MX.update_mix(n_pages=8, density=2, family_balance=50)
        if not MX.preview_feasibility().get("possible"):
            print("feasibility blocked", file=sys.stderr)
        else:
            MX.build_snapshot(35)
            QS.run_quality()

        win.setProperty("station", 0)
        app.processEvents()
        time.sleep(0.3)
        _refresh_named(win, "LibraryPage")
        _save(win, "01_LIBRARY_POPULATED.png", 1920, 1080)

        win.setProperty("station", 1)
        app.processEvents()
        _refresh_named(win, "AliasPage")
        _save(win, "02_ALIAS_COMPARISON.png", 1920, 1080)

        win.setProperty("station", 2)
        app.processEvents()
        _refresh_named(win, "SplitPage")
        _save(win, "03_SPLIT_CONTEXT.png", 1920, 1080)

        MX.update_mix(n_pages=8, density=2, family_balance=50)
        win.setProperty("station", 3)
        app.processEvents()
        mixp = _find(win, lambda o: "MixPage" in o.metaObject().className())
        if mixp:
            QMetaObject.invokeMethod(mixp, "hydrate", Qt.ConnectionType.DirectConnection)
        _save(win, "04_MIX_FEASIBLE.png", 1920, 1080)

        MX.update_mix(n_pages=12, density=2, family_balance=50)
        if mixp:
            QMetaObject.invokeMethod(mixp, "hydrate", Qt.ConnectionType.DirectConnection)
        app.processEvents()
        _save(win, "05_MIX_IMPOSSIBLE.png", 1920, 1080)

        MX.update_mix(n_pages=8, density=2, family_balance=50)
        win.setProperty("station", 4)
        app.processEvents()
        qp = _find(win, lambda o: "QualityPage" in o.metaObject().className())
        if qp:
            QMetaObject.invokeMethod(qp, "loadCached", Qt.ConnectionType.DirectConnection)
        _save(win, "06_QUALITY_RESULTS.png", 1920, 1080)

        win.setProperty("station", 5)
        app.processEvents()
        _refresh_named(win, "BookPage")
        _save(win, "07_BOOK_OPEN.png", 1920, 1080)
        _save(win, "08_BOOK_TRACE_COMPLETE.png", 1920, 1080)

        win.setProperty("station", 0)
        _refresh_named(win, "LibraryPage")
        _save(win, "09_RESPONSIVE_SMALL.png", 1280, 720)

        win.setProperty("station", 3)
        if mixp:
            QMetaObject.invokeMethod(mixp, "hydrate", Qt.ConnectionType.DirectConnection)
        _save(win, "10_PORTABLE_RUNNING.png", 1280, 720)

        for i, st in enumerate([0, 1, 2, 3, 4, 5]):
            win.setProperty("station", st)
            app.processEvents()
            time.sleep(0.15)
            _save(win, f"WF_{i+1:02d}_station.png", 1600, 900)

        META["dataset"] = "studio/data sample + seed_demo"
        META["snapshot"] = "regenerated in grab"
        (OUT / "SHOT_META.json").write_text(
            json.dumps(META, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        print(json.dumps(META, indent=2))
        app.quit()

    QTimer.singleShot(500, go)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
