"""Base comune delle sezioni workspace."""
from __future__ import annotations

from PySide6.QtWidgets import QLabel, QVBoxLayout, QWidget


class SectionBase(QWidget):
    def __init__(self, title: str) -> None:
        super().__init__()
        self.v = QVBoxLayout(self)
        h = QLabel(title)
        h.setStyleSheet("font-size: 16px; font-weight: 600;")
        self.v.addWidget(h)
