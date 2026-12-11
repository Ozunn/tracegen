"""Worker QThread annullabili per Mix/Qualita' (GUI non bloccata)."""
from __future__ import annotations

import json
import traceback
from typing import Any, Callable

from PySide6.QtCore import QThread, Signal


class StudioJob(QThread):
    progress = Signal(int, str)
    finishedJson = Signal(str)
    failed = Signal(str)

    def __init__(
        self,
        kind: str,
        fn: Callable[[Callable[[], bool]], dict[str, Any]],
        cancel_flag: list[bool],
        parent=None,
    ) -> None:
        super().__init__(parent)
        self.kind = kind
        self._fn = fn
        self._cancel = cancel_flag

    def _cancelled(self) -> bool:
        return bool(self._cancel[0]) or self.isInterruptionRequested()

    def run(self) -> None:
        try:
            if self._cancelled():
                self.finishedJson.emit(
                    json.dumps(
                        {
                            "ok": False,
                            "status": "CANCELLED",
                            "cancelled": True,
                            "committed": False,
                            "kind": self.kind,
                        },
                        ensure_ascii=False,
                    )
                )
                return
            self.progress.emit(5, self.kind + ":avvio")
            result = self._fn(self._cancelled)
            if self._cancelled():
                result = {
                    "ok": False,
                    "status": "CANCELLED",
                    "cancelled": True,
                    "committed": False,
                    "kind": self.kind,
                    "note": "annullato: nessun commit se non gia' scritto",
                }
            else:
                result = dict(result or {})
                result.setdefault("kind", self.kind)
            self.progress.emit(100, self.kind + ":fine")
            self.finishedJson.emit(json.dumps(result, ensure_ascii=False))
        except Exception as exc:  # noqa: BLE001
            self.failed.emit(f"{self.kind}: {exc}\n{traceback.format_exc()[:800]}")
