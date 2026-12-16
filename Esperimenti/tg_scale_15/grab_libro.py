"""Foto reale della stazione Libro sul job TG-SCALE-15-R2. Non preme Mescola."""
from __future__ import annotations

import os
import sys
import time
from pathlib import Path

os.environ.pop("QT_QPA_PLATFORM", None)
ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QTimer, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from PySide6.QtQuickControls2 import QQuickStyle

from studio.bridge import StudioBridge
from studio.theme_colors import ThemeColors

OUT = ROOT / "Esperimenti" / "tg_scale_15" / "evidence" / "libro_scale.png"


def main() -> int:
    QQuickStyle.setStyle("Basic")
    app = QGuiApplication(sys.argv)
    bridge = StudioBridge()
    engine = QQmlApplicationEngine()
    qml = ROOT / "studio" / "qml"
    engine.addImportPath(str(qml))
    engine.rootContext().setContextProperty("bridge", bridge)
    engine.rootContext().setContextProperty("Theme", ThemeColors())
    engine.load(QUrl.fromLocalFile(str(qml / "main.qml")))
    if not engine.rootObjects():
        return 2
    win = engine.rootObjects()[0]
    if not isinstance(win, QQuickWindow):
        return 3
    win.show()

    def shoot() -> None:
        win.setProperty("settingsOpen", False)
        win.setProperty("station", 6)
        app.processEvents()
        time.sleep(0.8)
        app.processEvents()
        OUT.parent.mkdir(parents=True, exist_ok=True)
        win.grabWindow().save(str(OUT))
        print(OUT, OUT.stat().st_size)
        app.quit()

    QTimer.singleShot(1500, shoot)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
