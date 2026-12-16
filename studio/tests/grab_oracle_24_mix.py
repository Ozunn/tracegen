"""Apre Mix e misura i candidati delle ventiquattro porte."""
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


def _click(root: QQuickItem, label: str) -> bool:
    found: list[QQuickItem] = []

    def walk(item: QQuickItem) -> None:
        if str(item.property("text") or "") == label and item.width() > 2:
            found.append(item)
        for child in item.childItems():
            walk(child)

    walk(root)
    if not found or getattr(found[0], "clicked", None) is None:
        return False
    found[0].clicked.emit()
    return True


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
    bridge.setStation(4)
    for _ in range(15):
        QGuiApplication.processEvents()
        time.sleep(0.1)
    clicked = _click(win.contentItem(), "Misura")
    print("CLICK", clicked)
    for _ in range(12):
        QGuiApplication.processEvents()
        time.sleep(0.05)
    mixed = _click(win.contentItem(), "Mescola")
    print("MIX", mixed)
    for _ in range(12):
        QGuiApplication.processEvents()
        time.sleep(0.05)
    win.grabWindow().save(str(OUT / "mix_candidati.png"))
    _click(win.contentItem(), "Ripristina")
    print("SAVED", OUT)
    win.close()
    if before is not None:
        prefs.write_bytes(before)
    return 0 if clicked else 4


if __name__ == "__main__":
    raise SystemExit(main())
