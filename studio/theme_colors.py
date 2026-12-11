"""Token design REV.A esposti a QML."""
from __future__ import annotations

from PySide6.QtCore import Property, QObject
from PySide6.QtGui import QColor


class ThemeColors(QObject):
    def __init__(self) -> None:
        super().__init__()
        self._canvas = QColor("#0E1012")
        self._panel = QColor("#161A1E")
        self._surface = QColor("#1E2429")
        self._elevated = QColor("#262D33")
        self._border = QColor("#2F373E")
        self._text = QColor("#F2EBE0")
        self._textDim = QColor("#B7AFA3")
        self._accent = QColor("#7A9A80")
        self._accentSoft = QColor("#2A3A30")
        self._warn = QColor("#C4A574")
        self._fail = QColor("#A65D4F")
        self._paper = QColor("#F4F1EA")
        self._paperInk = QColor("#1C1F22")
        self._hover = QColor("#2A3238")
        self._pressed = QColor("#343D45")
        self._focus = QColor("#3D5244")
        self._input = QColor("#151A1E")

    @Property(QColor, constant=True)
    def canvas(self):
        return self._canvas

    @Property(QColor, constant=True)
    def panel(self):
        return self._panel

    @Property(QColor, constant=True)
    def surface(self):
        return self._surface

    @Property(QColor, constant=True)
    def elevated(self):
        return self._elevated

    @Property(QColor, constant=True)
    def border(self):
        return self._border

    @Property(QColor, constant=True)
    def text(self):
        return self._text

    @Property(QColor, constant=True)
    def textDim(self):
        return self._textDim

    @Property(QColor, constant=True)
    def accent(self):
        return self._accent

    @Property(QColor, constant=True)
    def accentSoft(self):
        return self._accentSoft

    @Property(QColor, constant=True)
    def warn(self):
        return self._warn

    @Property(QColor, constant=True)
    def fail(self):
        return self._fail

    @Property(QColor, constant=True)
    def paper(self):
        return self._paper

    @Property(QColor, constant=True)
    def paperInk(self):
        return self._paperInk

    @Property(QColor, constant=True)
    def hover(self):
        return self._hover

    @Property(QColor, constant=True)
    def pressed(self):
        return self._pressed

    @Property(QColor, constant=True)
    def focus(self):
        return self._focus

    @Property(QColor, constant=True)
    def input(self):
        return self._input

    @Property(int, constant=True)
    def radius(self):
        return 10

    @Property(int, constant=True)
    def motion(self):
        return 160

    @Property(str, constant=True)
    def uiFont(self):
        return "Segoe UI"

    @Property(str, constant=True)
    def serifFont(self):
        return "Georgia"
