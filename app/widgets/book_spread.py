"""Libro a doppia pagina: testo disegnato (contrasto garantito)."""
from __future__ import annotations

from PySide6.QtCore import QPoint, QRect, Qt, Signal
from PySide6.QtGui import QColor, QFont, QFontMetrics, QPainter, QPen
from PySide6.QtWidgets import QFrame, QHBoxLayout, QLabel, QSizePolicy, QVBoxLayout, QWidget

from app.theme import tokens as T


class PageCanvas(QWidget):
    word_clicked = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self._items: list[dict] = []
        self._hits: list[tuple[QRect, str]] = []
        self._bg = T.PAGE_BG
        self._ink = T.PAGE_INK
        self._dim = T.PAGE_INK_DIM
        self._used = T.PAGE_INK_USED
        self.setMouseTracking(True)
        self.setMinimumHeight(160)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.setAutoFillBackground(True)
        self.set_paper_colors(self._bg, self._ink, self._dim, self._used)

    def set_paper_colors(self, bg: str, ink: str, dim: str, used: str) -> None:
        self._bg, self._ink, self._dim, self._used = bg, ink, dim, used
        pal = self.palette()
        pal.setColor(self.backgroundRole(), QColor(bg))
        self.setPalette(pal)
        self.update()

    def set_words(self, occs: list[dict], allow: set[str], used: set[str]) -> None:
        self._items = []
        for o in occs:
            oid = o["occ_id"]
            st = "used" if oid in used else ("ok" if oid in allow else "blocked")
            self._items.append({"form": o["form"], "occ_id": oid, "state": st})
        self.update()

    def clear_words(self) -> None:
        self._items = []
        self._hits = []
        self.update()

    def paintEvent(self, event) -> None:  # noqa: N802
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(self._bg))
        font = QFont("Georgia", 15)
        p.setFont(font)
        fm = QFontMetrics(font)
        x, y = 12, 28 + fm.ascent()
        max_w = max(40, self.width() - 24)
        gap = 14
        line_h = fm.height() + 10
        self._hits = []
        for it in self._items:
            w = fm.horizontalAdvance(it["form"])
            if x + w > max_w and x > 12:
                x = 12
                y += line_h
            if it["state"] == "used":
                color = QColor(self._used)
            elif it["state"] == "blocked":
                color = QColor(self._dim)
            else:
                color = QColor(self._ink)
            p.setPen(QPen(color))
            p.drawText(x, y, it["form"])
            if it["state"] == "used":
                p.drawLine(x, y + 2, x + w, y + 2)
            rect = QRect(x, y - fm.ascent(), w, fm.height())
            self._hits.append((rect, it["occ_id"] if it["state"] == "ok" else ""))
            x += w + gap
        p.end()

    def mousePressEvent(self, event) -> None:  # noqa: N802
        pos = event.position().toPoint() if hasattr(event, "position") else event.pos()
        for rect, oid in self._hits:
            if oid and rect.contains(pos):
                self.word_clicked.emit(oid)
                return
        super().mousePressEvent(event)

    def mouseMoveEvent(self, event) -> None:  # noqa: N802
        pos = event.position().toPoint() if hasattr(event, "position") else event.pos()
        over = any(oid and rect.contains(pos) for rect, oid in self._hits)
        self.setCursor(Qt.CursorShape.PointingHandCursor if over else Qt.CursorShape.ArrowCursor)
        super().mouseMoveEvent(event)


class PagePanel(QFrame):
    word_clicked = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setObjectName("paperPage")
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        self.v = QVBoxLayout(self)
        self.v.setContentsMargins(18, 18, 18, 14)
        self.head = QLabel("")
        self.head.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.sym = QLabel("")
        self.sym.setAlignment(Qt.AlignmentFlag.AlignHCenter)
        self.v.addWidget(self.head)
        self.v.addWidget(self.sym)
        self.canvas = PageCanvas()
        self.canvas.word_clicked.connect(self.word_clicked.emit)
        self.v.addWidget(self.canvas, 1)
        self.num = QLabel("")
        self.num.setObjectName("pageNum")
        self.v.addWidget(self.num, 0, Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignBottom)
        # Default = carta scura (tema app); simboli devono usare inchiostro chiaro.
        self.apply_chrome(T.PAPER_PRESETS["scura"])

    def apply_chrome(self, preset: dict) -> None:
        """Allinea sfondo pagina + simboli + numeri al preset carta (scura/chiara)."""
        bg = preset["bg"]
        ink = preset["ink"]
        dim = preset["dim"]
        num = preset.get("num") or dim
        self.setStyleSheet(
            f"QFrame#paperPage {{ background: {bg}; border: 1px solid {T.BORDER}; }}"
        )
        self.head.setStyleSheet(
            f"color: {dim}; font-size: 12px; letter-spacing: 4px; background: transparent;"
        )
        self.sym.setStyleSheet(
            f"font-size: 28px; color: {ink}; background: transparent;"
        )
        self.num.setStyleSheet(
            f"color: {num}; font-size: 10px; background: transparent;"
        )
        self.canvas.set_paper_colors(bg, ink, dim, preset["used"])

    def set_blank(self, page_num: int | None = None) -> None:
        self.canvas.clear_words()
        self.head.setText("")
        self.sym.setText("")
        self.num.setText(str(page_num) if page_num else "")

    def set_page(self, page: dict | None, page_num: int, allow: set[str], used: set[str]) -> None:
        if page is None:
            self.set_blank(None)
            return
        glyphs = {"square": "□", "triangle": "△", "rhombus": "◇", "circle": "○"}
        mini = page.get("sequence_miniature") or []
        if mini:
            self.head.setText(" ".join(glyphs.get(s, s) for s in mini))
        else:
            self.head.setText("")
        sym = page.get("symbol")
        self.sym.setText(glyphs.get(sym, "") if sym else "")
        self.num.setText(str(page_num))
        self.canvas.set_words(page.get("occurrences") or [], allow, used)


class BookSpread(QWidget):
    word_clicked = Signal(str)

    def __init__(self) -> None:
        super().__init__()
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        outer = QHBoxLayout(self)
        outer.setContentsMargins(8, 8, 8, 8)
        shell = QWidget()
        shell.setObjectName("bookShell")
        hl = QHBoxLayout(shell)
        hl.setContentsMargins(14, 12, 14, 12)
        hl.setSpacing(0)
        self.left = PagePanel()
        self.right = PagePanel()
        spine = QFrame()
        spine.setFixedWidth(2)
        spine.setStyleSheet(f"background: {T.SPINE};")
        self.left.word_clicked.connect(self.word_clicked.emit)
        self.right.word_clicked.connect(self.word_clicked.emit)
        hl.addWidget(self.left, 1)
        hl.addWidget(spine)
        hl.addWidget(self.right, 1)
        outer.addWidget(shell)
        self.set_paper_preset("scura")

    def set_paper_preset(self, name: str) -> None:
        preset = (T.PAPER_PRESETS or {}).get(name) or T.PAPER_PRESETS["scura"]
        for panel in (self.left, self.right):
            panel.apply_chrome(preset)

    def set_spread(
        self,
        left_page: dict | None,
        right_page: dict | None,
        left_num: int | None,
        right_num: int | None,
        allow: set[str],
        used: set[str],
    ) -> None:
        if left_page is None:
            self.left.set_blank(None)
        else:
            self.left.set_page(left_page, left_num or 0, allow, used)
        if right_page is None:
            self.right.set_blank(None)
        else:
            self.right.set_page(right_page, right_num or 0, allow, used)
