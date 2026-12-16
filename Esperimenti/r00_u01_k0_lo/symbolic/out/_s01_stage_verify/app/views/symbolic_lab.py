"""Laboratorio S00/S01 — ricerca candidati ed esperimenti senza toccare CURRENT."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox,
    QFileDialog,
    QFormLayout,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QPlainTextEdit,
    QPushButton,
    QSpinBox,
    QSplitter,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.adapters.paths import LAB
from app.services import s01_actions as S01
from app.services import symbolic_experiment as SX
from app.views.section_base import SectionBase

OUT = LAB / "symbolic" / "out"
ORDER = ("square", "triangle", "rhombus", "circle")
LABELS = {
    "square": "Quadrato (verbi)",
    "triangle": "Triangolo (avverbi)",
    "rhombus": "Rombo (aggettivi)",
    "circle": "Cerchio (nomi)",
}


class SymbolicLabView(SectionBase):
    def __init__(self) -> None:
        super().__init__("Oracolo simbolico (laboratorio S00/S01)")
        self._rows: list[dict] = []
        self._negs: list[dict] = []
        self._cands: list[dict] = []
        top = QHBoxLayout()
        self.btn_reload = QPushButton("Ricarica")
        self.btn_reload.clicked.connect(self.refresh)
        self.btn_verify = QPushButton("Verifica esperimento")
        self.btn_verify.clicked.connect(self._verify_exp)
        self.btn_pos = QPushButton("Config +")
        self.btn_pos.clicked.connect(self._load_pos)
        self.btn_neg = QPushButton("Config -")
        self.btn_neg.clicked.connect(self._load_neg)
        self.btn_cmp = QPushButton("Confronta +/-")
        self.btn_cmp.clicked.connect(self._compare)
        self.btn_search = QPushButton("Cerca candidati")
        self.btn_search.clicked.connect(self._search)
        self.btn_gate = QPushButton("Micro-gate S01")
        self.btn_gate.clicked.connect(self._micro_gate)
        self.btn_add = QPushButton("Aggiungi candidato")
        self.btn_add.clicked.connect(self._add_cand)
        self.btn_imp = QPushButton("Importa note")
        self.btn_imp.clicked.connect(self._import_ed)
        self.btn_exp = QPushButton("Esporta note")
        self.btn_exp.clicked.connect(self._export_ed)
        for b in (
            self.btn_reload, self.btn_verify, self.btn_pos, self.btn_neg, self.btn_cmp,
            self.btn_search, self.btn_gate, self.btn_add, self.btn_imp, self.btn_exp,
        ):
            top.addWidget(b)
        self.v.addLayout(top)

        self.summary = QLabel("—")
        self.summary.setWordWrap(True)
        self.v.addWidget(self.summary)

        split = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget()
        lv = QVBoxLayout(left)
        form = QFormLayout()
        self.lex_edits: dict[str, QPlainTextEdit] = {}
        for sym in ORDER:
            ed = QPlainTextEdit(", ".join(SX.POS_PRESET[sym]))
            ed.setFixedHeight(48)
            self.lex_edits[sym] = ed
            form.addRow(LABELS[sym], ed)
        lv.addLayout(form)
        prow = QHBoxLayout()
        self.spin_d = QSpinBox()
        self.spin_d.setRange(1, 8)
        self.spin_d.setValue(2)
        self.spin_r = QSpinBox()
        self.spin_r.setRange(1, 20)
        self.spin_r.setValue(2)
        self.role_box = QComboBox()
        for s in ORDER:
            self.role_box.addItem(LABELS[s], s)
        self.role_box.addItem("Tutti i ruoli", "")
        prow.addWidget(QLabel("d"))
        prow.addWidget(self.spin_d)
        prow.addWidget(QLabel("r"))
        prow.addWidget(self.spin_r)
        prow.addWidget(QLabel("Ruolo ricerca"))
        prow.addWidget(self.role_box)
        lv.addLayout(prow)
        self.exp_lab = QLabel("Esito: —")
        self.exp_lab.setWordWrap(True)
        lv.addWidget(self.exp_lab)
        self.exp_detail = QPlainTextEdit()
        self.exp_detail.setReadOnly(True)
        self.exp_detail.setFixedHeight(140)
        lv.addWidget(self.exp_detail)
        self.cand_table = QTableWidget(0, 5)
        self.cand_table.setHorizontalHeaderLabels(
            ["simbolo", "forma", "lemma", "lock", "crescita"]
        )
        self.cand_table.horizontalHeader().setStretchLastSection(True)
        lv.addWidget(QLabel("Candidati Morph-it (S01)"))
        lv.addWidget(self.cand_table, 1)
        split.addWidget(left)

        right = QWidget()
        rv = QVBoxLayout(right)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["id", "traccia", "macchina", "umano", "note"])
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.itemSelectionChanged.connect(self._on_select)
        rv.addWidget(self.table, 2)
        self.detail = QPlainTextEdit()
        self.detail.setReadOnly(True)
        rv.addWidget(self.detail, 2)
        self.neg_list = QTableWidget(0, 3)
        self.neg_list.setHorizontalHeaderLabels(["id", "rilevato", "stato"])
        self.neg_list.itemSelectionChanged.connect(self._on_neg)
        rv.addWidget(self.neg_list, 1)
        self.neg_detail = QPlainTextEdit()
        self.neg_detail.setReadOnly(True)
        rv.addWidget(self.neg_detail, 1)
        split.addWidget(right)
        split.setSizes([460, 700])
        self.v.addWidget(split, 1)
        self.refresh()

    def _set_lex(self, lex: dict[str, list[str]]) -> None:
        for sym in ORDER:
            self.lex_edits[sym].setPlainText(", ".join(lex.get(sym) or []))

    def _load_pos(self) -> None:
        self._set_lex(SX.POS_PRESET)

    def _load_neg(self) -> None:
        self._set_lex(SX.NEG_PRESET)

    def _lex_from_ui(self) -> tuple[dict[str, list[str]], str]:
        lex = {}
        notes = []
        for s in ORDER:
            rep = SX.parse_lex_field_report(self.lex_edits[s].toPlainText())
            lex[s] = list(rep["unique"])
            if rep["had_duplicates"]:
                notes.append(f"{s}: {rep['normalization']}")
        return lex, "; ".join(notes)

    def _format_exp(self, res: dict) -> str:
        counts = res.get("counts") or {}
        cex = res.get("counterexamples") or []
        lines = [
            res.get("human") or "",
            f"mode={res.get('verification_mode')} CURRENT={res.get('current_unchanged')}",
            f"PASS={counts.get('PASS')} FAIL={counts.get('FAIL')}",
            "Controesempi:",
        ]
        for c in cex[:6]:
            lv = c.get("levels") or {}
            lines.append(f"- {c.get('surface')} SCHEMA={lv.get('SCHEMA')} OVER={lv.get('OVERALL')}")
        return "\n".join(lines)

    def refresh(self) -> None:
        summ = OUT / "RUN_S00_SUMMARY.json"
        if summ.exists():
            s = json.loads(summ.read_text(encoding="utf-8"))
            self.summary.setText(
                f"S00 {s.get('family_id')} · 81={s.get('machine_pass_n')} · "
                f"gate={s.get('gate')} · CERTIFIED=no · R00={s.get('R00')} · S01 lab attivo"
            )
        self._rows = SX.load_editorial()
        self.table.setRowCount(len(self._rows))
        for i, r in enumerate(self._rows):
            for j, val in enumerate(
                [r.get("trace_id", ""), r.get("surface", ""), r.get("overall_machine", ""),
                 r.get("S_human", "UNKNOWN"), r.get("notes", "")]
            ):
                self.table.setItem(i, j, QTableWidgetItem(str(val)))
        negp = OUT / "NEGATIVES_S00.json"
        self._negs = []
        if negp.exists():
            self._negs = json.loads(negp.read_text(encoding="utf-8")).get("negatives") or []
        self.neg_list.setRowCount(len(self._negs))
        for i, n in enumerate(self._negs):
            self.neg_list.setItem(i, 0, QTableWidgetItem(str(n.get("id", ""))))
            self.neg_list.setItem(i, 1, QTableWidgetItem(str(n.get("detected"))))
            self.neg_list.setItem(i, 2, QTableWidgetItem(str(n.get("status", "OK"))))

    def _fill_cands(self, payload: dict) -> None:
        roles = payload.get("roles") or {}
        rows = []
        for sym, block in roles.items():
            base = len(SX.POS_PRESET.get(sym) or [])
            others = [len(SX.POS_PRESET[s]) for s in ORDER if s != sym]
            for c in block.get("candidates") or []:
                growth = S01.combinatorial_growth(base, 1, others)
                rows.append((sym, c, growth))
        self._cands = rows
        self.cand_table.setRowCount(len(rows))
        for i, (sym, c, g) in enumerate(rows):
            vals = [sym, c.get("form"), c.get("lemma"), c.get("lock_status"),
                    f"+{g['tuples_added']} (→{g['tuples_after']})"]
            for j, v in enumerate(vals):
                self.cand_table.setItem(i, j, QTableWidgetItem(str(v)))

    def _on_select(self) -> None:
        idxs = self.table.selectedIndexes()
        if not idxs:
            return
        r = self._rows[idxs[0].row()]
        words = r.get("words") or str(r.get("surface", "")).split()
        if str(LAB) not in sys.path:
            sys.path.insert(0, str(LAB))
        from symbolic.verify_trace import verify_trace

        vr = verify_trace(list(words), list(ORDER))
        self.detail.setPlainText(
            f"{r.get('surface')}\nmacchina={vr.get('overall_machine')}\n"
            f"schema={vr.get('schema_lock', {}).get('status')} "
            f"morfo={vr.get('morphosyntax', {}).get('status')} "
            f"valenza={vr.get('valence', {}).get('status')} "
            f"(sperimentale={vr.get('valence', {}).get('experimental')})\n"
            + json.dumps(vr.get("schema_lock"), ensure_ascii=False, indent=2)[:1200]
        )

    def _on_neg(self) -> None:
        idxs = self.neg_list.selectedIndexes()
        if not idxs:
            return
        self.neg_detail.setPlainText(json.dumps(self._negs[idxs[0].row()], ensure_ascii=False, indent=2))

    def _verify_exp(self) -> None:
        lex, norm = self._lex_from_ui()
        res = SX.verify_experiment(lex, d=self.spin_d.value(), r_max=self.spin_r.value())
        msg = (norm + "\n" if norm else "") + (res.get("human") or "")
        self.exp_lab.setText(msg)
        self.exp_detail.setPlainText(self._format_exp(res))
        QMessageBox.information(self, "Esperimento", msg)

    def _compare(self) -> None:
        pos = SX.verify_experiment(SX.POS_PRESET, d=2, r_max=2)
        neg = SX.verify_experiment(SX.NEG_PRESET, d=2, r_max=2)
        self.exp_lab.setText(f"POS ok={pos.get('ok')} · NEG ok={neg.get('ok')}")
        self.exp_detail.setPlainText(self._format_exp(pos) + "\n\n" + self._format_exp(neg))
        self._set_lex(SX.NEG_PRESET)

    def _search(self) -> None:
        sym = self.role_box.currentData()
        payload = S01.search_candidates(sym or None)
        self._fill_cands(payload)
        mets = []
        for s, b in (payload.get("roles") or {}).items():
            m = b.get("metrics") or {}
            mets.append(f"{s}: init={m.get('initial')} verif={m.get('verified')} t={m.get('seconds')}s")
        self.exp_lab.setText(
            "Ricerca candidati Morph-it. CURRENT invariato="
            f"{payload.get('current_unchanged')}. " + " | ".join(mets)
        )
        self.exp_detail.setPlainText(json.dumps(
            {s: (payload.get("roles") or {}).get(s, {}).get("metrics") for s in ORDER},
            ensure_ascii=False, indent=2,
        ))

    def _micro_gate(self) -> None:
        rep = S01.run_micro_gate()
        auto = rep.get("auto_new_per_symbol") or {}
        self.exp_lab.setText(
            f"Micro-gate S01 status={rep.get('status')} nuove={auto} "
            f"CURRENT={rep.get('current_unchanged')}"
        )
        self.exp_detail.setPlainText(json.dumps({
            "status": rep.get("status"),
            "product": rep.get("product"),
            "auto_new": auto,
            "editorial_notes": (rep.get("proposal") or {}).get("editorial_notes"),
        }, ensure_ascii=False, indent=2))
        if rep.get("proposal") and rep["proposal"].get("expanded_lexica"):
            self._set_lex(rep["proposal"]["expanded_lexica"])

    def _add_cand(self) -> None:
        idxs = self.cand_table.selectedIndexes()
        if not idxs:
            QMessageBox.information(self, "Candidati", "Seleziona una riga candidato.")
            return
        sym, c, _g = self._cands[idxs[0].row()]
        form = c.get("form")
        lex, _ = self._lex_from_ui()
        if form and form not in lex[sym]:
            lex[sym].append(form)
            self._set_lex(lex)
            self.exp_lab.setText(f"Aggiunto {form} a {sym} (solo sperimentale; CURRENT intatto)")

    def _export_ed(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Esporta", str(OUT / "editorial_export.jsonl"))
        if path:
            Path(path).write_text(
                "\n".join(json.dumps(r, ensure_ascii=False) for r in self._rows) + "\n",
                encoding="utf-8",
            )

    def _import_ed(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Importa", str(OUT))
        if not path:
            return
        rows = [json.loads(l) for l in Path(path).read_text(encoding="utf-8").splitlines() if l.strip()]
        rep = SX.merge_editorial(rows)
        self.refresh()
        QMessageBox.information(self, "Import", f"ok={rep.get('accepted')} no={rep.get('rejected_n')}")
