"""Screenshot offscreen delle 6 stazioni (Windows)."""
from __future__ import annotations

import os
import sys
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QTimer, QUrl
from PySide6.QtGui import QGuiApplication
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuick import QQuickWindow
from PySide6.QtQuickControls2 import QQuickStyle

from studio.bridge import StudioBridge
from studio.theme_colors import ThemeColors


def main() -> int:
    QQuickStyle.setStyle("Basic")
    app = QGuiApplication([])
    bridge = StudioBridge()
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
    out = ROOT / "studio" / "out" / "screens"
    out.mkdir(parents=True, exist_ok=True)
    evidence = []

    def shot(i: int) -> None:
        win.setProperty("station", i)
        app.processEvents()
        if isinstance(win, QQuickWindow):
            img = win.grabWindow()
            path = out / f"station_{i+1}.png"
            img.save(str(path))
            evidence.append(str(path))

    def run() -> None:
        for i in range(6):
            shot(i)
        (ROOT / "studio" / "out" / "GUI_EVIDENCE_035.json").write_text(
            __import__("json").dumps({"ok": True, "screens": evidence}, indent=2),
            encoding="utf-8",
        )
        app.quit()

    QTimer.singleShot(200, run)
    return app.exec()


if __name__ == "__main__":
    raise SystemExit(main())
