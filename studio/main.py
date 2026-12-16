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
_LOCK_FH = None


def _acquire_file_lock() -> bool:
    """Lock file Windows: evita orfani pythonw se il socket Qt non chiude in tempo."""
    global _LOCK_FH
    path = STUDIO / "data" / "studio_single_instance.lock"
    path.parent.mkdir(parents=True, exist_ok=True)
    fh = open(path, "a+b")
    try:
        import msvcrt

        msvcrt.locking(fh.fileno(), msvcrt.LK_NBLCK, 1)
    except OSError:
        fh.close()
        return False
    fh.seek(0)
    fh.truncate()
    fh.write(str(os.getpid()).encode("ascii", errors="ignore"))
    fh.flush()
    _LOCK_FH = fh
    return True


def _already_running() -> bool:
    sock = QLocalSocket()
    sock.connectToServer(_LOCK)
    if sock.waitForConnected(200):
        sock.write(b"RAISE")
        sock.flush()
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
    owned = _acquire_file_lock()
    app = QGuiApplication(sys.argv)
    app.setApplicationName("Tracegen Editorial Studio")
    app.setOrganizationName("AlterEco")
    app.setQuitOnLastWindowClosed(True)

    if not owned:
        _already_running()  # best-effort: alza la finestra gia' aperta
        os._exit(0)

    bridge = StudioBridge()
    theme = ThemeColors()
    engine = QQmlApplicationEngine()
    _server = _listen_raise(app, engine)

    # Scalda blacklist + vista Libreria fuori dal thread GUI (avvio non deve congelare).
    def _warm_startup_caches() -> None:
        try:
            from studio.services.rastrello_cascade import black_keys

            black_keys()
        except Exception:  # noqa: BLE001
            pass
        try:
            from studio.services.library_phrase_view import list_phrases_view

            list_phrases_view("", visibility="active")
        except Exception:  # noqa: BLE001
            pass
        try:
            from studio import bridge_ops as BOP

            BOP.vocab_stats()
        except Exception:  # noqa: BLE001
            pass

    import threading

    threading.Thread(
        target=_warm_startup_caches, daemon=True, name="warm_startup"
    ).start()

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
