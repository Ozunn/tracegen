"""Worker locali per runner lunghi senza congelare la UI."""
from __future__ import annotations

import subprocess
import sys
from pathlib import Path

from PySide6.QtCore import QObject, QThread, Signal

from app.adapters.paths import LAB


class RunnerWorker(QObject):
    progress = Signal(str)
    finished = Signal(int, str)
    failed = Signal(str)

    def __init__(self, script_rel: str) -> None:
        super().__init__()
        self.script_rel = script_rel
        self._proc: subprocess.Popen | None = None

    def run(self) -> None:
        script = LAB / self.script_rel
        if not script.exists():
            self.failed.emit(f"Script assente: {self.script_rel}")
            return
        self.progress.emit(f"Avvio {self.script_rel} ...")
        try:
            self._proc = subprocess.Popen(
                [sys.executable, str(script)],
                cwd=str(LAB),
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
            )
            assert self._proc.stdout is not None
            lines = []
            for line in self._proc.stdout:
                line = line.rstrip()
                lines.append(line)
                if line:
                    self.progress.emit(line[-240:])
            rc = self._proc.wait()
            self.finished.emit(rc, "\n".join(lines[-40:]))
        except Exception as e:
            self.failed.emit(str(e))

    def cancel(self) -> None:
        if self._proc and self._proc.poll() is None:
            self._proc.terminate()


def start_job(script_rel: str, on_progress, on_finished, on_failed) -> tuple[QThread, RunnerWorker]:
    thread = QThread()
    worker = RunnerWorker(script_rel)
    worker.moveToThread(thread)
    thread.started.connect(worker.run)
    worker.progress.connect(on_progress)
    worker.finished.connect(on_finished)
    worker.failed.connect(on_failed)
    worker.finished.connect(thread.quit)
    worker.failed.connect(thread.quit)
    thread.start()
    return thread, worker
