"""Job async del bridge (estratto per limite 399 righe)."""
from __future__ import annotations

import json
from typing import Any, Callable

from studio.jobs import StudioJob


class BridgeJobHost:
    """Metodi job da usare via ereditarieta' multipla con StudioBridge."""

    def _start_job(
        self: Any,
        kind: str,
        fn: Callable[[Callable[[], bool]], dict[str, Any]],
    ) -> str:
        if self._busy:
            return self._emit_json(
                {"ok": False, "status": "BUSY", "reason": "job_in_corso"}
            )
        self._cancel[0] = False
        self._busy = True
        self._progress = 0
        self.dataChanged.emit()
        job = StudioJob(kind, fn, self._cancel, self)
        self._job = job
        job.progress.connect(self._on_progress)
        job.finishedJson.connect(self._on_job_finished)
        job.failed.connect(self._on_job_failed)
        job.start()
        return self._emit_json(
            {
                "ok": True,
                "async": True,
                "started": True,
                "kind": kind,
                "status": "RUNNING",
            }
        )

    def _on_progress(self: Any, pct: int, msg: str) -> None:
        self._progress = int(pct)
        self.jobProgress.emit(self._progress, msg)
        self.statusMessage.emit(msg)
        self.dataChanged.emit()

    def _on_job_finished(self: Any, payload: str) -> None:
        self._last_json = payload
        self._busy = False
        self._progress = 100
        self._job = None
        self.dataChanged.emit()
        try:
            kind = json.loads(payload).get("kind") or "job"
        except json.JSONDecodeError:
            kind = "job"
        self.jobFinished.emit(str(kind))
        self.statusMessage.emit("Operazione completata")

    def _on_job_failed(self: Any, err: str) -> None:
        self._busy = False
        self._job = None
        self._emit_json({"ok": False, "status": "FAIL", "error": err})
        self.jobFinished.emit("error")
        self.statusMessage.emit("Errore job")

    def cancel_job(self: Any) -> None:
        self._cancel[0] = True
        if self._job and self._job.isRunning():
            self._job.requestInterruption()
        self.statusMessage.emit("Annullamento richiesto")

    def shutdown_jobs(self: Any) -> None:
        self._cancel[0] = True
        job = self._job
        if job is not None and job.isRunning():
            job.requestInterruption()
            job.wait(4000)
        self._job = None
        self._busy = False
