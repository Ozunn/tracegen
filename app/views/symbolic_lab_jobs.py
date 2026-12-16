"""Worker QThread per ricerca/micro-gate/libro misto (annullabili)."""
from __future__ import annotations

from PySide6.QtCore import QThread, Signal

from app.services import s01_actions as S01
from app.services import s02_actions as S02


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
                    family_id=self.kwargs.get("family_id"),
                )
            elif self.kind == "mixed":
                payload = S02.build_mixed_book_payload()
            else:
                payload = S01.run_micro_gate(cancel_flag=self.cancel_flag)
            cancelled = bool(
                self.cancel_flag[0]
                or payload.get("cancelled")
                or payload.get("status") == "CANCELLED"
            )
            if cancelled:
                self.done.emit(
                    {
                        "cancelled": True,
                        "status": "CANCELLED",
                        "kind": self.kind,
                        "reason": payload.get("reason") or "cancel_flag",
                        "committed": False,
                        "current_unchanged": payload.get("current_unchanged", True),
                    }
                )
            else:
                self.done.emit(payload)
        except Exception as e:  # noqa: BLE001
            self.failed.emit(str(e))
