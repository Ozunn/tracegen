"""Entry Editorial Studio — unica GUI di produzione (mandato 035)."""
from __future__ import annotations

import os
import sys
from pathlib import Path


def _roots() -> tuple[Path, Path]:
    """(repo_or_portable_root, studio_dir) per venv e PyInstaller onedir."""
    if getattr(sys, "frozen", False):
        exe_dir = Path(sys.executable).resolve().parent
        candidates = [
            exe_dir / "_internal" / "studio",
            exe_dir / "studio",
            exe_dir,
        ]
        for c in candidates:
            if (c / "qml" / "main.qml").is_file():
                return exe_dir, c
        return exe_dir, exe_dir / "_internal" / "studio"
    studio = Path(__file__).resolve().parent
    return studio.parent, studio


ROOT, STUDIO = _roots()
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from PySide6.QtCore import QUrl, Qt
from PySide6.QtGui import QGuiApplication, QWindow
from PySide6.QtNetwork import QLocalServer, QLocalSocket
from PySide6.QtQml import QQmlApplicationEngine
from PySide6.QtQuickControls2 import QQuickStyle

from studio.bridge import StudioBridge
from studio.theme_colors import ThemeColors

_LOCK = "TracegenEditorialStudio_035c"


def _already_running() -> bool:
    sock = QLocalSocket()
    sock.connectToServer(_LOCK)
    if sock.waitForConnected(250):
        sock.write(b"RAISE")
        sock.waitForBytesWritten(250)
        sock.disconnectFromServer()
        return True
    return False


def _listen_raise(app: QGuiApplication, engine: QQmlApplicationEngine) -> QLocalServer:
    QLocalServer.removeServer(_LOCK)
    server = QLocalServer(app)
    server.listen(_LOCK)

    def _on_conn() -> None:
        conn = server.nextPendingConnection()
        if conn is None:
            return
        conn.waitForReadyRead(200)
        for obj in engine.rootObjects():
            if isinstance(obj, QWindow):
                obj.show()
                obj.raise_()
                obj.requestActivate()
        conn.disconnectFromServer()

    server.newConnection.connect(_on_conn)
    return server


def main() -> int:
    os.environ.setdefault("QT_QUICK_CONTROLS_STYLE", "Basic")
    QQuickStyle.setStyle("Basic")
    QGuiApplication.setHighDpiScaleFactorRoundingPolicy(
        Qt.HighDpiScaleFactorRoundingPolicy.PassThrough
    )
    app = QGuiApplication(sys.argv)
    app.setApplicationName("Tracegen Editorial Studio")
    app.setOrganizationName("AlterEco")
    app.setQuitOnLastWindowClosed(True)

    if _already_running():
        return 0

    bridge = StudioBridge()
    theme = ThemeColors()
    engine = QQmlApplicationEngine()
    _server = _listen_raise(app, engine)

    qml_dir = STUDIO / "qml"
    engine.addImportPath(str(qml_dir))
    ctx = engine.rootContext()
    ctx.setContextProperty("bridge", bridge)
    ctx.setContextProperty("Theme", theme)
    engine.load(QUrl.fromLocalFile(str(qml_dir / "main.qml")))
    if not engine.rootObjects():
        print("QML load failed:", qml_dir, file=sys.stderr)
        return 1

    app.aboutToQuit.connect(bridge.shutdown)
    code = app.exec()
    bridge.shutdown()
    QLocalServer.removeServer(_LOCK)
    del _server
    return int(code)


if __name__ == "__main__":
    raise SystemExit(main())
