"""Sezione Vocabolario: dizionario generale, schede linguistiche e matematiche."""
from __future__ import annotations

import json

from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLineEdit,
    QPlainTextEdit,
    QTableWidget,
    QTableWidgetItem,
)

from app.adapters import data_access as DA
from app.views.section_base import SectionBase


class VocabView(SectionBase):
    def __init__(self) -> None:
        super().__init__("Vocabolario")
        row = QHBoxLayout()
        self.mode = QComboBox()
        self.mode.addItems([
            "Dizionario generale (LexDB)",
            "Profili catalogo attivo",
            "Schede matematiche",
            "Schede linguistiche",
            "Profilazione integrale",
            "Schede LMP (riassunto)",
            "Candidati archiviati",
        ])
        self.mode.currentIndexChanged.connect(self.refresh)
        self.search = QLineEdit()
        self.search.setPlaceholderText("Cerca lemma/forma")
        self.search.textChanged.connect(self.refresh)
        row.addWidget(self.mode)
        row.addWidget(self.search)
        self.v.addLayout(row)
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["id", "forma", "lemma/stato", "note"])
        self.table.itemSelectionChanged.connect(self._detail)
        self.v.addWidget(self.table)
        self.detail = QPlainTextEdit()
        self.detail.setReadOnly(True)
        self.v.addWidget(self.detail)
        self._rows: list[dict] = []
        self.refresh()

    def refresh(self) -> None:
        q = (self.search.text() or "").casefold()
        mi = self.mode.currentIndex()
        if mi == 1:
            rows = [c for c in DA.candidates_rows() if not q or q in str(c).casefold()]
            self._fill_candidate_profiles(rows)
            return
        if mi == 2:
            rows = [c for c in DA.math_cards_rows() if not q or q in str(c).casefold()]
            rows = sorted(
                rows,
                key=lambda c: (
                    0 if c.get("is_valid_start") else 1,
                    -(c.get("start_concepts") or 0),
                    len(c.get("successors") or []),
                ),
            )
            self._rows = rows
            self.table.setRowCount(len(rows))
            for i, c in enumerate(rows):
                note = f"iniz={c.get('is_valid_start')} · succ={len(c.get('successors') or [])}"
                self.table.setItem(i, 0, QTableWidgetItem(c.get("form", "")))
                self.table.setItem(i, 1, QTableWidgetItem(c.get("form", "")))
                self.table.setItem(i, 2, QTableWidgetItem(str(c.get("start_concepts"))))
                self.table.setItem(i, 3, QTableWidgetItem(note))
            return
        if mi == 3:
            rows = [c for c in DA.ling_cards_rows() if not q or q in str(c).casefold()]
            self._rows = rows
            self.table.setRowCount(len(rows))
            for i, c in enumerate(rows):
                self.table.setItem(i, 0, QTableWidgetItem(c.get("form", "")))
                self.table.setItem(i, 1, QTableWidgetItem(c.get("form", "")))
                self.table.setItem(i, 2, QTableWidgetItem(str(c.get("lemma") or "?")))
                self.table.setItem(i, 3, QTableWidgetItem(str(c.get("policy") or c.get("register") or "")))
            return
        if mi == 4:
            rows = [c for c in DA.integral_cards_rows() if not q or q in str(c).casefold()]
            rows = sorted(rows, key=lambda c: (0 if c.get("validated_word") else 1, -int(c.get("n_letture") or 0)))
            self._rows = rows
            self.table.setRowCount(len(rows))
            for i, c in enumerate(rows):
                form = (c.get("form") or {}).get("value") or ""
                lemma = (c.get("lemma") or {}).get("value") or "?"
                note = f"letture={c.get('n_letture')} · {c.get('profile_status')}"
                self.table.setItem(i, 0, QTableWidgetItem(form))
                self.table.setItem(i, 1, QTableWidgetItem(form))
                self.table.setItem(i, 2, QTableWidgetItem(str(lemma)))
                self.table.setItem(i, 3, QTableWidgetItem(note))
            return
        if mi == 5:
            rows = [c for c in DA.lmp_sheets_summary() if not q or q in str(c).casefold()]
            self._rows = rows
            self.table.setRowCount(len(rows))
            for i, c in enumerate(rows):
                self.table.setItem(i, 0, QTableWidgetItem(c.get("form", "")))
                self.table.setItem(i, 1, QTableWidgetItem(c.get("form", "")))
                self.table.setItem(i, 2, QTableWidgetItem(str(c.get("readings_n"))))
                self.table.setItem(i, 3, QTableWidgetItem(f"fatti={c.get('facts_n')}"))
            return
        if mi == 6:
            from app.adapters.paths import P3C_CANDIDATES
            path = P3C_CANDIDATES / "CANDIDATES_028.jsonl"
            rows = []
            if path.exists():
                rows = [json.loads(x) for x in path.read_text(encoding="utf-8").splitlines() if x.strip()]
            rows = [c for c in rows if not q or q in str(c).casefold()]
            self._rows = rows
            self.table.setRowCount(len(rows))
            for i, c in enumerate(rows):
                self.table.setItem(i, 0, QTableWidgetItem(c.get("form_id", "")))
                self.table.setItem(i, 1, QTableWidgetItem(c.get("printed_form", "")))
                self.table.setItem(i, 2, QTableWidgetItem(c.get("operational_status", "")))
                self.table.setItem(i, 3, QTableWidgetItem(str(c.get("editorial_status", ""))))
            return
        forms = DA.lex_rows("FORMS.jsonl")
        rows = [f for f in forms if not q or q in str(f).casefold()]
        self._rows = rows
        self.table.setRowCount(len(rows))
        for i, f in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(f.get("form_id", "")))
            self.table.setItem(i, 1, QTableWidgetItem(f.get("surface", "")))
            self.table.setItem(i, 2, QTableWidgetItem(f.get("lexeme_id", "")))
            self.table.setItem(i, 3, QTableWidgetItem("LexDB"))

    def _fill_candidate_profiles(self, rows: list[dict]) -> None:
        self._rows = rows
        self.table.setRowCount(len(rows))
        for i, c in enumerate(rows):
            morph = c.get("morph_readings") or []
            lemma = morph[0]["lemma"] if morph else "?"
            self.table.setItem(i, 0, QTableWidgetItem(c.get("form", "")))
            self.table.setItem(i, 1, QTableWidgetItem(c.get("form", "")))
            self.table.setItem(i, 2, QTableWidgetItem(str(lemma)))
            note = "complete" if c.get("complete") else f"frame={c.get('frame')}"
            self.table.setItem(i, 3, QTableWidgetItem(note))

    def _detail(self) -> None:
        i = self.table.currentRow()
        if i < 0 or i >= len(self._rows):
            return
        mi = self.mode.currentIndex()
        if mi in (1, 2, 3, 4, 5, 6):
            self.detail.setPlainText(json.dumps(self._rows[i], ensure_ascii=False, indent=2))
            return
        surf = self._rows[i].get("surface") or ""
        d = DA.form_detail(surf)
        if not d.get("found"):
            self.detail.setPlainText("Dettaglio non trovato")
            return
        lines = [f"Forma: {surf}", f"form_id: {d['form'].get('form_id')}", "", "Letture:"]
        for r in d.get("readings") or []:
            lines.append(f"  {r.get('reading_id')} · {r.get('category')} · {r.get('features')}")
        self.detail.setPlainText("\n".join(lines))
