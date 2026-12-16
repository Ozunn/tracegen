"""Laboratorio parametrico S00 — esplorabile, senza sovrascrivere CURRENT."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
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
from app.services import symbolic_experiment as SX
from app.views.section_base import SectionBase

SYM = LAB / "symbolic"
OUT = SYM / "out"
ORDER = ("square", "triangle", "rhombus", "circle")
LABELS = {
    "square": "Quadrato (verbi)",
    "triangle": "Triangolo (avverbi)",
    "rhombus": "Rombo (aggettivi)",
    "circle": "Cerchio (nomi)",
}


class SymbolicLabView(SectionBase):
    def __init__(self) -> None:
        super().__init__("Oracolo simbolico (laboratorio S00)")
        self._rows: list[dict] = []
        self._negs: list[dict] = []
        self._last_compare: dict | None = None
        top = QHBoxLayout()
        self.btn_reload = QPushButton("Ricarica risultati")
        self.btn_reload.clicked.connect(self.refresh)
        self.btn_run = QPushButton("Rigenera CURRENT (chiede conferma)")
        self.btn_run.clicked.connect(self._rerun)
        self.btn_verify = QPushButton("Verifica esperimento (non tocca CURRENT)")
        self.btn_verify.clicked.connect(self._verify_exp)
        self.btn_pos = QPushButton("Carica config positiva")
        self.btn_pos.clicked.connect(self._load_pos)
        self.btn_neg = QPushButton("Carica config negativa")
        self.btn_neg.clicked.connect(self._load_neg)
        self.btn_cmp = QPushButton("Confronta pos/neg")
        self.btn_cmp.clicked.connect(self._compare)
        self.btn_imp = QPushButton("Importa annotazioni")
        self.btn_imp.clicked.connect(self._import_ed)
        self.btn_exp = QPushButton("Esporta annotazioni")
        self.btn_exp.clicked.connect(self._export_ed)
        for b in (
            self.btn_reload,
            self.btn_run,
            self.btn_verify,
            self.btn_pos,
            self.btn_neg,
            self.btn_cmp,
            self.btn_imp,
            self.btn_exp,
        ):
            top.addWidget(b)
        self.v.addLayout(top)

        self.summary = QLabel("—")
        self.summary.setWordWrap(True)
        self.v.addWidget(self.summary)

        split = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.addWidget(QLabel("Lessici sperimentali (virgola o a capo)"))
        form = QFormLayout()
        self.lex_edits: dict[str, QPlainTextEdit] = {}
        for sym in ORDER:
            ed = QPlainTextEdit(", ".join(SX.POS_PRESET[sym]))
            ed.setFixedHeight(52)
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
        prow.addWidget(QLabel("Parole/pagina (d)"))
        prow.addWidget(self.spin_d)
        prow.addWidget(QLabel("Ripetizioni max (r)"))
        prow.addWidget(self.spin_r)
        lv.addLayout(prow)
        self.exp_lab = QLabel("Esito esperimento: —")
        self.exp_lab.setWordWrap(True)
        lv.addWidget(self.exp_lab)
        self.exp_detail = QPlainTextEdit()
        self.exp_detail.setReadOnly(True)
        self.exp_detail.setFixedHeight(160)
        lv.addWidget(QLabel("Dettaglio livelli / controesempi"))
        lv.addWidget(self.exp_detail)
        split.addWidget(left)

        right = QWidget()
        rv = QVBoxLayout(right)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(
            ["id", "traccia completa", "macchina", "umano", "note"]
        )
        self.table.horizontalHeader().setStretchLastSection(True)
        self.table.setColumnWidth(1, 320)
        self.table.itemSelectionChanged.connect(self._on_select)
        rv.addWidget(self.table, 2)
        self.detail = QPlainTextEdit()
        self.detail.setReadOnly(True)
        rv.addWidget(QLabel("Dettaglio traccia (livelli + Morph-it)"))
        rv.addWidget(self.detail, 2)
        self.neg_list = QTableWidget(0, 3)
        self.neg_list.setHorizontalHeaderLabels(["id", "rilevato", "stato"])
        self.neg_list.itemSelectionChanged.connect(self._on_neg)
        rv.addWidget(QLabel("Esempi negativi"))
        rv.addWidget(self.neg_list, 1)
        self.neg_detail = QPlainTextEdit()
        self.neg_detail.setReadOnly(True)
        rv.addWidget(self.neg_detail, 1)
        split.addWidget(right)
        split.setSizes([420, 720])
        self.v.addWidget(split, 1)
        self.refresh()

    def _set_lex(self, lex: dict[str, list[str]]) -> None:
        for sym in ORDER:
            self.lex_edits[sym].setPlainText(", ".join(lex.get(sym) or []))

    def _load_pos(self) -> None:
        self._set_lex(SX.POS_PRESET)
        self.spin_d.setValue(2)
        self.spin_r.setValue(2)

    def _load_neg(self) -> None:
        self._set_lex(SX.NEG_PRESET)
        self.spin_d.setValue(2)
        self.spin_r.setValue(2)

    def _format_exp(self, res: dict) -> str:
        counts = res.get("counts") or {}
        cex = res.get("counterexamples") or []
        lines = [
            res.get("human") or "",
            f"mode={res.get('verification_mode')} layout_ok={res.get('layout_ok')}",
            f"combinazioni={res.get('product_n')} verificate={res.get('verified_n')}",
            f"PASS={counts.get('PASS')} FAIL={counts.get('FAIL')} "
            f"PARTIAL={counts.get('PARTIAL')} OTHER={counts.get('OTHER')}",
            f"CURRENT hash invariato={res.get('current_unchanged')} "
            f"({res.get('current_hash_before')})",
            "Compatibilita formale != prova linguistica.",
            "Controesempi:",
        ]
        for c in cex[:8]:
            lv = c.get("levels") or {}
            lines.append(
                f"- {c.get('surface')} | SCHEMA={lv.get('SCHEMA')} "
                f"MORFO={lv.get('MORFOSINTASSI')} VAL={lv.get('VALENZA')} "
                f"FAM={lv.get('FAMIGLIA')} OVER={lv.get('OVERALL')}"
            )
        return "\n".join(lines)

    def refresh(self) -> None:
        summ = OUT / "RUN_S00_SUMMARY.json"
        if not summ.exists():
            self.summary.setText("Nessun risultato S00. Usa Rigenera solo se serve aggiornare CURRENT.")
            return
        s = json.loads(summ.read_text(encoding="utf-8"))
        self.summary.setText(
            f"Famiglia {s.get('family_id')} · seed {s.get('seed')} · "
            f"81 machine={s.get('machine_pass_n')} · preflight={s.get('preflight_pass')} · "
            f"NEG={s.get('negatives_all_detected')} · percorsi fisici={s.get('physical_paths_n', '?')} · "
            f"CERTIFIED=no · R00={s.get('R00')}"
        )
        self._rows = SX.load_editorial()
        self.table.setRowCount(len(self._rows))
        for i, r in enumerate(self._rows):
            vals = [
                r.get("trace_id", ""),
                r.get("surface", ""),
                r.get("overall_machine", ""),
                r.get("S_human", "UNKNOWN"),
                r.get("notes", ""),
            ]
            for j, val in enumerate(vals):
                self.table.setItem(i, j, QTableWidgetItem(str(val)))
        negp = OUT / "NEGATIVES_S00.json"
        self._negs = []
        if negp.exists():
            self._negs = (json.loads(negp.read_text(encoding="utf-8")).get("negatives") or [])
        self.neg_list.setRowCount(len(self._negs))
        for i, n in enumerate(self._negs):
            self.neg_list.setItem(i, 0, QTableWidgetItem(str(n.get("id", ""))))
            self.neg_list.setItem(i, 1, QTableWidgetItem(str(n.get("detected"))))
            self.neg_list.setItem(i, 2, QTableWidgetItem(str(n.get("status", "OK"))))

    def _on_select(self) -> None:
        idxs = self.table.selectedIndexes()
        if not idxs:
            return
        r = self._rows[idxs[0].row()]
        words = r.get("words") or str(r.get("surface", "")).split()
        if str(LAB) not in sys.path:
            sys.path.insert(0, str(LAB))
        from symbolic.morph_lock import readings
        from symbolic.verify_trace import verify_trace

        vr = verify_trace(list(words), list(ORDER))
        morph = {w: readings(w) for w in words}
        human = (
            f"Traccia: {r.get('surface')}\n"
            f"Macchina: {vr.get('overall_machine')}\n"
            f"Percorso: {vr.get('formal_path', {}).get('status')}\n"
            f"Famiglia: {vr.get('family', {}).get('status')}\n"
            f"Schema: {vr.get('schema_lock', {}).get('status')}\n"
            f"Morfosintassi: {vr.get('morphosyntax', {}).get('status')}\n"
            f"Valenza: {vr.get('valence', {}).get('status')}\n"
            f"Semantica editoriale: {vr.get('semantic_editorial', {}).get('status')}\n"
            f"Annotazione umana: {r.get('S_human')} · AI-assisted: {r.get('S_ai_assisted')}\n"
        )
        self.detail.setPlainText(
            human + "\nLetture Morph-it:\n" + json.dumps(morph, ensure_ascii=False, indent=2)
        )

    def _on_neg(self) -> None:
        idxs = self.neg_list.selectedIndexes()
        if not idxs:
            return
        n = self._negs[idxs[0].row()]
        self.neg_detail.setPlainText(json.dumps(n, ensure_ascii=False, indent=2))

    def _verify_exp(self) -> None:
        lex = {s: SX.parse_lex_field(self.lex_edits[s].toPlainText()) for s in ORDER}
        res = SX.verify_experiment(lex, d=self.spin_d.value(), r_max=self.spin_r.value())
        self.exp_lab.setText(res.get("human") or "")
        self.exp_detail.setPlainText(self._format_exp(res))
        QMessageBox.information(self, "Esperimento", res.get("human") or "fatto")

    def _compare(self) -> None:
        pos = SX.verify_experiment(SX.POS_PRESET, d=2, r_max=2)
        neg = SX.verify_experiment(SX.NEG_PRESET, d=2, r_max=2)
        cmp = {
            "positive_ok": pos.get("ok"),
            "negative_ok": neg.get("ok"),
            "positive_counts": pos.get("counts"),
            "negative_counts": neg.get("counts"),
            "negative_counterexamples": neg.get("counterexamples"),
            "current_unchanged_pos": pos.get("current_unchanged"),
            "current_unchanged_neg": neg.get("current_unchanged"),
            "current_hash": pos.get("current_hash_after"),
        }
        self._last_compare = cmp
        (OUT / "LAB_COMPARE_REVC.json").write_text(
            json.dumps(cmp, ensure_ascii=False, indent=2), encoding="utf-8"
        )
        # ripristina vista sul negativo (caso supervisore)
        self._set_lex(SX.NEG_PRESET)
        self.exp_lab.setText(
            f"Confronto: POS ok={pos.get('ok')} · NEG ok={neg.get('ok')} "
            f"(atteso: POS True, NEG False)"
        )
        self.exp_detail.setPlainText(
            "=== POSITIVO ===\n"
            + self._format_exp(pos)
            + "\n\n=== NEGATIVO ===\n"
            + self._format_exp(neg)
        )
        QMessageBox.information(
            self,
            "Confronto",
            f"Positivo OK={pos.get('ok')}\nNegativo OK={neg.get('ok')}\n"
            f"CURRENT invariato={pos.get('current_unchanged') and neg.get('current_unchanged')}",
        )

    def _rerun(self) -> None:
        r = QMessageBox.question(
            self,
            "Rigenera CURRENT",
            "Rigenera il libro CURRENT e i report S00.\n"
            "Le annotazioni editoriali esistenti verranno conservate per superficie.\n"
            "Continuare?",
        )
        if r != QMessageBox.StandardButton.Yes:
            return
        if str(LAB) not in sys.path:
            sys.path.insert(0, str(LAB))
        try:
            from symbolic.run_s00 import main

            main()
            self.refresh()
            QMessageBox.information(self, "S00", "CURRENT aggiornato. Annotazioni preservate se presenti.")
        except Exception as e:
            QMessageBox.warning(self, "S00", str(e))

    def _export_ed(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Esporta annotazioni", str(OUT / "editorial_export.jsonl"))
        if not path:
            return
        Path(path).write_text(
            "\n".join(json.dumps(r, ensure_ascii=False) for r in self._rows) + "\n",
            encoding="utf-8",
        )

    def _import_ed(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Importa annotazioni", str(OUT))
        if not path:
            return
        rows = []
        for line in Path(path).read_text(encoding="utf-8").splitlines():
            if line.strip():
                rows.append(json.loads(line))
        report = SX.merge_editorial(rows)
        self.refresh()
        QMessageBox.information(
            self,
            "Import annotazioni",
            f"Accettate={report.get('accepted')} respinte={report.get('rejected_n')}",
        )
