"""Apre Spezza e salva il divieto di liberare i pezzi dei semi."""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

os.environ.pop("QT_QPA_PLATFORM", None)
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from PySide6.QtQuickControls2 import QQuickStyle

from studio.bridge import StudioBridge
from studio.services.ui_prefs import prefs_path
from studio.theme_colors import ThemeColors

OUT = ROOT / "Esperimenti" / "oracolo_24" / "evidence"


def main() -> int:
    prefs = prefs_path()
    before = prefs.read_bytes() if prefs.is_file() else None
    QQuickStyle.setStyle("Basic")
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
        print("QML_FAIL")
        return 2
    win = engine.rootObjects()[0]
    if not isinstance(win, QQuickWindow):
        return 3
    OUT.mkdir(parents=True, exist_ok=True)
    win.show()
    win.setWidth(1280)
    win.setHeight(800)
    bridge.setStation(3)
    for _ in range(25):
        QGuiApplication.processEvents()
        time.sleep(0.1)
    win.grabWindow().save(str(OUT / "spezza_semi.png"))
    print("SAVED", OUT)
    win.close()
    if before is not None:
        prefs.write_bytes(before)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
