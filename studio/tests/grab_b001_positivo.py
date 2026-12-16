"""Cattura le cinque stazioni del ponte diagnostico. Non preme Mescola."""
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

OUT = ROOT / "Esperimenti" / "alias_b001_01" / "prova_positiva" / "evidence"


def settle(app: QGuiApplication, loops: int = 25) -> None:
    for _ in range(loops):
        app.processEvents()
        time.sleep(0.1)


def shot(win: QQuickWindow, name: str) -> None:
    win.grabWindow().save(str(OUT / name))
    print("SAVED", name)


def main() -> int:
    prefs = prefs_path()
    before = prefs.read_bytes() if prefs.is_file() else None
    update_prefs({
        "station": 1,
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
        win.setWidth(1366)
        win.setHeight(860)
        bridge.setStation(1)
        settle(app, 30)
        shot(win, "libreria_diagnostica.png")
        bridge.setStation(3)
        settle(app, 25)
        shot(win, "spezza_banche.png")
        bridge.setStation(4)
        settle(app, 25)
        shot(win, "mix_porte.png")
        bridge.setStation(5)
        settle(app, 25)
        shot(win, "qualita_giudizi.png")
        bridge.setStation(6)
        settle(app, 40)
        shot(win, "libro_diagnostico.png")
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
