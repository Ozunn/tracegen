"""Worker QThread per ricerca/micro-gate S01 (annullabili)."""
from __future__ import annotations

from PySide6.QtCore import QThread, Signal

from app.services import s01_actions as S01


class JobWorker(QThread):
    done = Signal(dict)
    failed = Signal(str)

    def __init__(self, kind: str, **kwargs) -> None:
        super().__init__()
        self.kind = kind
        self.kwargs = kwargs
        self.cancel_flag = [False]

    def cancel(self) -> None:
        self.cancel_flag[0] = True

    def run(self) -> None:
        try:
            if self.kind == "search":
                payload = S01.search_candidates(
                    self.kwargs.get("symbol"),
                    mode=self.kwargs.get("mode") or "autonomous",
                    cancel_flag=self.cancel_flag,
                )
            else:
                payload = S01.run_micro_gate(cancel_flag=self.cancel_flag)
            if self.cancel_flag[0]:
                self.done.emit({"cancelled": True, "kind": self.kind})
            else:
                self.done.emit(payload)
        except Exception as e:  # noqa: BLE001
            self.failed.emit(str(e))
