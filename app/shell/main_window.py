"""Finestra principale Tracegen Research Studio."""
from __future__ import annotations

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPushButton,
    QStackedWidget,
    QVBoxLayout,
    QWidget,
)

from app.theme.tokens import QSS
from app.views.book_studio import BookStudioView
from app.views.sections import (
    ExportView,
    GenerationView,
    GrammarView,
    LibraryView,
    ProjectView,
    ThoughtsView,
    VerifyView,
    VocabView,
)
from app.views.symbolic_lab import SymbolicLabView


SECTIONS = [
    ("Progetto", "project"),
    ("Biblioteca", "library"),
    ("Pensieri", "thoughts"),
    ("Vocabolario", "vocab"),
    ("Grammatiche", "grammar"),
    ("Generazione", "generation"),
    ("Verifica", "verify"),
    ("Book Studio", "book"),
    ("Oracolo S00", "symbolic"),
    ("Esportazione", "export"),
]


class MainWindow(QMainWindow):
    def __init__(self) -> None:
        super().__init__()
        self.setWindowTitle("Tracegen — L'Oracolo delle tracce")
        self.resize(1366, 768)
        self.setMinimumSize(1100, 680)
        self.setStyleSheet(QSS)
        root = QWidget()
        root.setObjectName("centralRoot")
        self.setCentralWidget(root)
        layout = QVBoxLayout(root)
        layout.setContentsMargins(0, 0, 0, 0)
        layout.setSpacing(0)

        top = QFrame()
        top.setObjectName("topbar")
        top.setFixedHeight(36)
        th = QHBoxLayout(top)
        th.setContentsMargins(12, 0, 12, 0)
        brand = QLabel("Tracegen")
        brand.setStyleSheet("font-weight: 700; font-size: 13px;")
        sub = QLabel("L'Oracolo delle tracce")
        sub.setObjectName("dim")
        th.addWidget(brand)
        th.addWidget(sub)
        th.addStretch(1)
        layout.addWidget(top)

        body = QHBoxLayout()
        body.setContentsMargins(0, 0, 0, 0)
        body.setSpacing(0)
        side = QFrame()
        side.setObjectName("sidebar")
        side.setFixedWidth(168)
        sv = QVBoxLayout(side)
        sv.setContentsMargins(8, 12, 8, 12)
        ws = QLabel("WORKSPACE")
        ws.setObjectName("dim")
        ws.setStyleSheet("letter-spacing: 1px; font-size: 10px;")
        sv.addWidget(ws)
        self.nav_btns: dict[str, QPushButton] = {}
        self.stack = QStackedWidget()
        self.views = {}
        for title, key in SECTIONS:
            btn = QPushButton(title)
            btn.setProperty("class", "nav")
            btn.setProperty("active", "false")
            btn.clicked.connect(lambda checked=False, k=key: self.show_section(k))
            sv.addWidget(btn)
            self.nav_btns[key] = btn
        sv.addStretch(1)
        phase = QLabel("FASE CORRENTE\nR00 · Ricerca")
        phase.setObjectName("warn")
        phase.setStyleSheet("background:#24272A; padding:8px; border-radius:4px;")
        sv.addWidget(phase)
        body.addWidget(side)

        # pages
        self.views["project"] = ProjectView()
        self.views["library"] = LibraryView()
        self.views["thoughts"] = ThoughtsView()
        self.views["vocab"] = VocabView()
        self.views["grammar"] = GrammarView()
        self.views["generation"] = GenerationView()
        self.views["verify"] = VerifyView()
        self.views["book"] = BookStudioView()
        self.views["symbolic"] = SymbolicLabView()
        self.views["export"] = ExportView()
        for _, key in SECTIONS:
            self.stack.addWidget(self.views[key])
        self.views["thoughts"].open_path.connect(self._open_thought_path)
        body.addWidget(self.stack, 1)
        layout.addLayout(body, 1)

        status = QFrame()
        status.setObjectName("statusBarFrame")
        status.setFixedHeight(26)
        sh = QHBoxLayout(status)
        sh.setContentsMargins(12, 0, 12, 0)
        sh.addWidget(QLabel("● Offline · Motore locale"))
        sh.addStretch(1)
        self.foot = QLabel("Configurazione sperimentale · Non certificata")
        self.foot.setObjectName("warn")
        sh.addWidget(self.foot)
        layout.addWidget(status)

        self.show_section("book")

    def show_section(self, key: str) -> None:
        keys = [k for _, k in SECTIONS]
        if key not in keys:
            return
        self.stack.setCurrentIndex(keys.index(key))
        for k, btn in self.nav_btns.items():
            btn.setProperty("active", "true" if k == key else "false")
            btn.style().unpolish(btn)
            btn.style().polish(btn)

    def _open_thought_path(self, steps, bundle_rel) -> None:
        self.show_section("book")
        self.views["book"].open_path(steps, bundle_rel)
