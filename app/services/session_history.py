"""Undo/redo traccia e cronologia pagine (stato UI)."""
from __future__ import annotations


class SessionHistory:
    def __init__(self) -> None:
        self.undo: list[dict] = []
        self.redo: list[dict] = []
        self.page_back: list[int] = []
        self.page_fwd: list[int] = []

    def clear_all(self) -> None:
        self.undo.clear()
        self.redo.clear()
        self.page_back.clear()
        self.page_fwd.clear()

    def clear_page(self) -> None:
        self.page_back.clear()
        self.page_fwd.clear()

    def push_undo(self, snap: dict) -> None:
        self.undo.append(snap)
        self.redo.clear()

    def pop_undo(self, current: dict) -> dict | None:
        if not self.undo:
            return None
        self.redo.append(current)
        return self.undo.pop()

    def pop_redo(self, current: dict) -> dict | None:
        if not self.redo:
            return None
        self.undo.append(current)
        return self.redo.pop()

    def navigate_page(self, old: int, new: int) -> None:
        if old == new:
            return
        self.page_back.append(old)
        self.page_fwd.clear()

    def back_page(self, current: int) -> int | None:
        if not self.page_back:
            return None
        self.page_fwd.append(current)
        return self.page_back.pop()

    def fwd_page(self, current: int) -> int | None:
        if not self.page_fwd:
            return None
        self.page_back.append(current)
        return self.page_fwd.pop()
