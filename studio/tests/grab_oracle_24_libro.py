"""Apre la finestra Libro e salva il bifoglio del PDF diagnostico."""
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
from PySide6.QtQuick import QQuickItem, QQuickWindow
from PySide6.QtQuickControls2 import QQuickStyle

from studio.bridge import StudioBridge
from studio.services.ui_prefs import prefs_path
from studio.theme_colors import ThemeColors

OUT = ROOT / "Esperimenti" / "oracolo_24" / "evidence"


def _book(root: QQuickItem) -> QQuickItem | None:
    if root.property("stationIndex") == 6:
        return root
    for child in root.childItems():
        found = _book(child)
        if found is not None:
            return found
    return None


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
    bridge.setStation(6)
    for _ in range(20):
        QGuiApplication.processEvents()
        time.sleep(0.1)
    book = _book(win.contentItem())
    if book is None:
        print("BOOK_MISSING")
        return 4
    print("FEEDBACK", book.property("feedback"))
    win.grabWindow().save(str(OUT / "libro_copertina.png"))
    book.setProperty("spread", 1)
    for _ in range(8):
        QGuiApplication.processEvents()
        time.sleep(0.05)
    win.grabWindow().save(str(OUT / "libro_richiesta.png"))
    book.setProperty("spread", 2)
    for _ in range(8):
        QGuiApplication.processEvents()
        time.sleep(0.05)
    win.grabWindow().save(str(OUT / "libro_porte.png"))
    book.setProperty("spread", 14)
    for _ in range(10):
        QGuiApplication.processEvents()
        time.sleep(0.1)
    win.grabWindow().save(str(OUT / "libro_testo.png"))
    print("SAVED", OUT)
    win.close()
    if before is not None:
        prefs.write_bytes(before)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
