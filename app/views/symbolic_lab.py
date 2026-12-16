"""Laboratorio S00/S01/S02 — worker annullabili, famiglie, preview navigabile."""
from __future__ import annotations

import json
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtWidgets import (
    QComboBox, QFileDialog, QFormLayout, QHBoxLayout, QLabel, QMessageBox,
    QPlainTextEdit, QPushButton, QSpinBox, QSplitter, QTableWidget,
    QTableWidgetItem, QVBoxLayout, QWidget,
)

from app.adapters.paths import LAB
from app.services import s01_actions as S01
from app.services import s02_actions as S02
from app.services import symbolic_experiment as SX
from app.views.section_base import SectionBase
from app.views.symbolic_lab_jobs import JobWorker
from app.views import symbolic_lab_preview as PV

OUT, ORDER = LAB / "symbolic" / "out", ("square", "triangle", "rhombus", "circle")
LABELS = {"square": "Quadrato", "triangle": "Triangolo", "rhombus": "Rombo", "circle": "Cerchio"}


class SymbolicLabView(SectionBase):
    def __init__(self) -> None:
        super().__init__("Oracolo simbolico (laboratorio S00/S01/S02)")
        self._rows: list[dict] = []
        self._view_rows: list[dict] = []
        self._negs: list[dict] = []
        self._cands: list[dict] = []
        self._pages: list[dict] = []
        self._worker: JobWorker | None = None
        self._corpus = "S00"
        self._exp_lex: dict[str, list[str]] = dict(SX.POS_PRESET)
        self._family_id = "S0_SUPERVISOR_V2S_ADJFP"
        top = QHBoxLayout()
        for label, slot in [
            ("Ricarica", self.refresh), ("Verifica", self._verify_exp),
            ("Config +", self._load_pos), ("Config -", self._load_neg),
            ("Cerca", self._search), ("Annulla", self._cancel),
            ("Micro-gate", self._micro_gate), ("Libro misto", self._mixed),
            ("+ candidato", self._add_cand), ("- parola", self._remove_word),
            ("Import", self._import_ed), ("Esporta", self._export_ed),
        ]:
            b = QPushButton(label)
            b.clicked.connect(slot)
            top.addWidget(b)
        self.v.addLayout(top)

        bar = QHBoxLayout()
        self.fam_box = QComboBox()
        for fid in S02.list_family_ids():
            self.fam_box.addItem(fid, fid)
        self.fam_box.currentIndexChanged.connect(self._on_family)
        self.corpus_box = QComboBox()
        self.corpus_box.addItem("Corpus S00 (81)", "S00")
        self.corpus_box.addItem("Corpus S01 sperimentale", "S01")
        self.corpus_box.addItem("Libro misto S02", "S02")
        self.corpus_box.currentIndexChanged.connect(self.refresh)
        self.mode_box = QComboBox()
        self.mode_box.addItem("Ricerca autonoma (B)", "autonomous")
        self.mode_box.addItem("Ricerca guidata (A)", "guided")
        self.role_box = QComboBox()
        for s in ORDER:
            self.role_box.addItem(LABELS[s], s)
        self.role_box.addItem("Tutti", "")
        self.filter_box = QComboBox()
        self.filter_box.addItem("Tutte le tracce", "all")
        self.filter_box.addItem("Solo FAIL", "FAIL")
        self.filter_box.addItem("Solo UNKNOWN valence", "valence_unknown")
        self.filter_box.currentIndexChanged.connect(self._fill_table)
        self.spin_d = QSpinBox()
        self.spin_d.setRange(1, 8)
        self.spin_d.setValue(2)
        self.spin_r = QSpinBox()
        self.spin_r.setRange(1, 20)
        self.spin_r.setValue(2)
        for w in (
            QLabel("Famiglia"), self.fam_box, QLabel("Corpus"), self.corpus_box,
            QLabel("Modo"), self.mode_box, QLabel("Ruolo"), self.role_box,
            QLabel("Filtro"), self.filter_box, QLabel("d"), self.spin_d,
            QLabel("r"), self.spin_r,
        ):
            bar.addWidget(w)
        self.v.addLayout(bar)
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
            ed.setFixedHeight(36)
            self.lex_edits[sym] = ed
            form.addRow(LABELS[sym], ed)
        lv.addLayout(form)
        self.exp_lab = QLabel("Esito: —")
        self.exp_lab.setWordWrap(True)
        lv.addWidget(self.exp_lab)
        self.exp_detail = QPlainTextEdit()
        self.exp_detail.setReadOnly(True)
        self.exp_detail.setFixedHeight(80)
        lv.addWidget(self.exp_detail)
        self.cand_table = QTableWidget(0, 6)
        self.cand_table.setHorizontalHeaderLabels(
            ["simbolo", "forma", "via", "tag", "paradigma", "crescita"]
        )
        lv.addWidget(QLabel("Candidati / ranking"))
        lv.addWidget(self.cand_table, 1)
        prev_bar = QHBoxLayout()
        self.page_spin = QSpinBox()
        self.page_spin.setMinimum(1)
        self.page_spin.valueChanged.connect(self._show_page)
        prev_bar.addWidget(QLabel("Pagina"))
        prev_bar.addWidget(self.page_spin)
        self.page_total = QLabel("/ 0")
        prev_bar.addWidget(self.page_total)
        lv.addLayout(prev_bar)
        self.preview = QPlainTextEdit()
        self.preview.setReadOnly(True)
        self.preview.setFixedHeight(90)
        lv.addWidget(self.preview)
        split.addWidget(left)

        right = QWidget()
        rv = QVBoxLayout(right)
        self.table = QTableWidget(0, 5)
        self.table.setHorizontalHeaderLabels(["id", "traccia", "macchina", "livelli", "note"])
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
        split.setSizes([480, 700])
        self.v.addWidget(split, 1)
        self._on_family()
        self.refresh()

    def _on_family(self) -> None:
        self._family_id = self.fam_box.currentData() or self._family_id
        loaded = S02.load_family_payload(self._family_id)
        if not loaded.get("ok"):
            self.summary.setText(f"Famiglia {self._family_id}: {loaded.get('status')}")
            return
        fam = loaded["family"]
        self._set_lex(fam.get("lexica") or {})
        self.exp_detail.setPlainText(
            json.dumps(
                {
                    "schema": fam.get("schema_name"),
                    "path": fam.get("symbol_path"),
                    "path_label": fam.get("path_label"),
                    "roles": fam.get("linguistic_roles"),
                    "valence_frame": fam.get("valence_frame"),
                    "limits": fam.get("limits"),
                },
                ensure_ascii=False,
                indent=2,
            )
        )

    def _set_lex(self, lex: dict[str, list[str]]) -> None:
        self._exp_lex = {s: list(lex.get(s) or []) for s in ORDER}
        for sym in ORDER:
            self.lex_edits[sym].setPlainText(", ".join(self._exp_lex.get(sym) or []))

    def _load_pos(self) -> None:
        self._on_family()

    def _load_neg(self) -> None:
        self._set_lex(SX.NEG_PRESET)

    def _lex_from_ui(self) -> tuple[dict[str, list[str]], str]:
        lex, notes = {}, []
        for s in ORDER:
            rep = SX.parse_lex_field_report(self.lex_edits[s].toPlainText())
            lex[s] = list(rep["unique"])
            if rep["had_duplicates"]:
                notes.append(f"{s}: {rep['normalization']}")
        self._exp_lex = lex
        return lex, "; ".join(notes)

    def _family(self) -> dict:
        loaded = S02.load_family_payload(self._family_id)
        if loaded.get("ok"):
            fam = dict(loaded["verify"])
            fam["lexica"] = dict(self._exp_lex)
            return fam
        return {"symbols": list(ORDER), "lexica": dict(self._exp_lex), "lock": None}

    def refresh(self) -> None:
        self._corpus = self.corpus_box.currentData() or "S00"
        if self._corpus == "S02":
            self._rows = PV.mixed_rows_from_book(OUT)
            self.summary.setText(
                f"Libro misto S02: {len(self._rows)} pagine · famiglia UI={self._family_id}"
            )
        else:
            self._rows = S01.load_corpus(self._corpus)
            self.summary.setText(
                f"Corpus {self._corpus}: {len(self._rows)} · famiglia={self._family_id} · "
                "CURRENT protetto"
            )
        self._fill_table()
        negp = OUT / "NEGATIVES_S00.json"
        self._negs = []
        if negp.exists():
            self._negs = json.loads(negp.read_text(encoding="utf-8")).get("negatives") or []
        self.neg_list.setRowCount(len(self._negs))
        for i, n in enumerate(self._negs):
            self.neg_list.setItem(i, 0, QTableWidgetItem(str(n.get("id", ""))))
            self.neg_list.setItem(i, 1, QTableWidgetItem(str(n.get("detected"))))
            self.neg_list.setItem(i, 2, QTableWidgetItem(str(n.get("status", "OK"))))
        self._pages = PV.load_pages(self._corpus, OUT)
        PV.sync_page_spin(self.page_spin, self.page_total, len(self._pages))
        self._show_page(1)

    def _fill_table(self) -> None:
        self._view_rows = PV.filter_rows(self._rows, self.filter_box.currentData() or "all")
        PV.fill_trace_table(self.table, self._view_rows)

    def _show_page(self, idx: int) -> None:
        PV.show_page_text(self.preview, self._pages, idx)

    def _fill_cands(self, payload: dict) -> None:
        roles = payload.get("roles") or {}
        rows = []
        for sym, block in roles.items():
            base = len(self._exp_lex.get(sym) or [])
            others = [len(self._exp_lex[s]) for s in ORDER if s != sym]
            for c in block.get("candidates") or []:
                g = S01.combinatorial_growth(base, 1, others)
                rows.append((sym, c, g))
        self._cands = rows
        self.cand_table.setRowCount(len(rows))
        for i, (sym, c, g) in enumerate(rows):
            vals = [sym, c.get("form"), c.get("via"), c.get("pertinent_tag"),
                    c.get("lemma_forms_n") or c.get("paradigm_score"),
                    f"+{g['tuples_added']}"]
            for j, v in enumerate(vals):
                self.cand_table.setItem(i, j, QTableWidgetItem(str(v)))

    def _on_select(self) -> None:
        idxs = self.table.selectedIndexes()
        if not idxs:
            return
        r = self._view_rows[idxs[0].row()]
        if self._corpus == "S02":
            self.detail.setPlainText(json.dumps(r, ensure_ascii=False, indent=2))
            return
        words = r.get("words") or str(r.get("surface", "")).split()
        if str(LAB) not in sys.path:
            sys.path.insert(0, str(LAB))
        from symbolic.verify_trace import verify_trace

        fam = self._family()
        vr = verify_trace(list(words), list(fam.get("symbols") or ORDER), family=fam)
        self.detail.setPlainText(
            f"traccia={r.get('surface')}\noverall={vr.get('overall_machine')} "
            f"F={vr.get('PASS_FORMAL')} S={vr.get('PASS_SCHEMA')} "
            f"V={vr.get('valence', {}).get('status')}\n"
            f"{vr.get('compatibility_note')}\n"
            + json.dumps({"valence": vr.get("valence")}, ensure_ascii=False, indent=2)[:1200]
        )

    def _on_neg(self) -> None:
        idxs = self.neg_list.selectedIndexes()
        if idxs:
            self.neg_detail.setPlainText(
                json.dumps(self._negs[idxs[0].row()], ensure_ascii=False, indent=2)
            )

    def _verify_exp(self) -> None:
        lex, norm = self._lex_from_ui()
        S02.save_family_lex_overlay(self._family_id, lex)
        res = SX.verify_experiment(lex, d=self.spin_d.value(), r_max=self.spin_r.value())
        self.exp_lab.setText((norm + " · " if norm else "") + (res.get("human") or ""))
        self.exp_detail.setPlainText(json.dumps(res.get("counts"), ensure_ascii=False))

    def _start_job(self, kind: str, **kwargs) -> None:
        if self._worker and self._worker.isRunning():
            QMessageBox.information(self, "Lavoro", "Gia in corso — Annulla o attendi.")
            return
        self.exp_lab.setText(f"{kind} in corso…")
        self._worker = JobWorker(kind, **kwargs)
        self._worker.done.connect(self._on_job_done)
        self._worker.failed.connect(lambda e: self.exp_lab.setText("Errore: " + e))
        self._worker.start()

    def _search(self) -> None:
        self._start_job(
            "search",
            mode=self.mode_box.currentData() or "autonomous",
            symbol=self.role_box.currentData() or None,
            family_id=self._family_id,
        )

    def _micro_gate(self) -> None:
        self._start_job("gate")

    def _mixed(self) -> None:
        self._start_job("mixed")

    def _cancel(self) -> None:
        if self._worker:
            self._worker.cancel()
            self.exp_lab.setText("Annullamento richiesto.")

    def _on_job_done(self, payload: dict) -> None:
        if payload.get("cancelled") or payload.get("status") == "CANCELLED":
            self.exp_lab.setText("Operazione annullata (CANCELLED). Nessun commit.")
            return
        if payload.get("pages"):
            self.exp_lab.setText(
                f"Libro misto ok={payload.get('ok')} pagine={payload.get('pages_n')} "
                f"CURRENT={payload.get('current_unchanged')}"
            )
            self.corpus_box.setCurrentIndex(2)
            self.refresh()
            return
        if "roles" in payload:
            self._fill_cands(payload)
            self.exp_lab.setText(
                f"Ricerca {payload.get('mode')} ok · CURRENT={payload.get('current_unchanged')}"
            )
            roles = payload.get("roles") or {}
            self.exp_detail.setPlainText(json.dumps({
                "metrics": {s: roles.get(s, {}).get("metrics") for s in ORDER},
                "ranking_comparison": {
                    s: roles.get(s, {}).get("ranking_comparison") for s in ORDER
                },
            }, ensure_ascii=False, indent=2))
            return
        self.exp_lab.setText(
            f"Micro-gate {payload.get('status')} nuove={payload.get('auto_new_per_symbol')} "
            f"CURRENT={payload.get('current_unchanged')}"
        )
        self.exp_detail.setPlainText(json.dumps({
            "product": payload.get("product"),
            "levels": payload.get("levels_summary"),
            "matched": payload.get("matched_readings"),
        }, ensure_ascii=False, indent=2))
        prop = payload.get("proposal") or {}
        if prop.get("expanded_lexica"):
            self._set_lex(prop["expanded_lexica"])
        self.corpus_box.setCurrentIndex(1)
        self.refresh()

    def _add_cand(self) -> None:
        idxs = self.cand_table.selectedIndexes()
        if not idxs:
            QMessageBox.information(self, "Candidati", "Seleziona una riga.")
            return
        sym, c, _ = self._cands[idxs[0].row()]
        lex, _ = self._lex_from_ui()
        form = c.get("form")
        if form and form not in lex[sym]:
            lex[sym].append(form)
            self._set_lex(lex)
        self.detail.setPlainText(json.dumps(c, ensure_ascii=False, indent=2)[:1500])

    def _remove_word(self) -> None:
        lex, _ = self._lex_from_ui()
        sym = self.role_box.currentData() or "square"
        if lex.get(sym):
            lex[sym] = lex[sym][:-1]
            self._set_lex(lex)

    def _export_ed(self) -> None:
        path, _ = QFileDialog.getSaveFileName(
            self, "Esporta", str(OUT / f"export_{self._corpus}.jsonl")
        )
        if path:
            Path(path).write_text(
                "\n".join(json.dumps(r, ensure_ascii=False) for r in self._rows) + "\n",
                encoding="utf-8",
            )

    def _import_ed(self) -> None:
        path, _ = QFileDialog.getOpenFileName(self, "Importa", str(OUT))
        if not path:
            return
        from app.services import editorial_io as EO

        rows = [
            json.loads(l)
            for l in Path(path).read_text(encoding="utf-8").splitlines()
            if l.strip()
        ]
        target = OUT / (
            "TRACES_S01_EDITORIAL.jsonl" if self._corpus == "S01" else "TRACES_81_EDITORIAL.jsonl"
        )
        existing = EO.load_editorial(target)
        rep = EO.merge_editorial(rows, existing, target_path=target)
        self.refresh()
        QMessageBox.information(
            self, "Import", f"accettate={rep['accepted']} rifiutate={rep['rejected_n']}"
        )
