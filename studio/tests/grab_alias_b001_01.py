"""Apre Libreria e Spezza sui 122 candidati e salva le schermate."""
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
from studio.services.ui_prefs import prefs_path, update_prefs
from studio.theme_colors import ThemeColors

OUT = ROOT / "Esperimenti" / "alias_b001_01" / "evidence"


def main() -> int:
    prefs = prefs_path()
    before = prefs.read_bytes() if prefs.is_file() else None
    update_prefs({
        "library": {"search": "alias_b001_01", "visibility_mode": "active", "main_tab": 1},
        "split": {"query": "alias_b001_01", "only_approved": False, "experimental": False},
    })
    code = 1
    try:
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
        bridge.setStation(1)
        for _ in range(30):
            QGuiApplication.processEvents()
            time.sleep(0.1)
        win.grabWindow().save(str(OUT / "libreria_candidati.png"))
        bridge.setStation(3)
        for _ in range(30):
            QGuiApplication.processEvents()
            time.sleep(0.1)
        win.grabWindow().save(str(OUT / "spezza_proposta.png"))
        print("SAVED", OUT)
        win.close()
        code = 0
    finally:
        if before is not None:
            prefs.write_bytes(before)
        elif prefs.is_file():
            prefs.unlink()
    return code


if __name__ == "__main__":
    raise SystemExit(main())
