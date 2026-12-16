"""Sezioni workspace collegate a dati reali."""
from __future__ import annotations

import json

from PySide6.QtCore import Signal
from PySide6.QtWidgets import (
    QComboBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QMessageBox,
    QPushButton,
    QPlainTextEdit,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

from app.adapters import data_access as DA
from app.services.jobs import start_job


from app.views.section_base import SectionBase as _Base

class ProjectView(_Base):
    def __init__(self) -> None:
        super().__init__("Progetto")
        self.body = QPlainTextEdit()
        self.body.setReadOnly(True)
        self.v.addWidget(self.body)
        self.refresh()

    def refresh(self) -> None:
        s = DA.status_summary()
        p = s.get("product") or {}
        lines = [
            s["roadmap"],
            f"Strategia attiva: {p.get('strategy')} (P3 universale {p.get('p3_universal')})",
            f"Certificazione LOCK: {'si' if p.get('lock') else 'no'}",
            f"Approvazione editoriale: {'si' if p.get('editorial_approved') else 'no'}",
            f"Obiettivo libro: {p.get('target_book')}",
            "",
            "Cosa abbiamo oggi (concreto):",
            f"  Pensieri distinti: {p.get('thoughts_distinct')}",
            f"  Formulazioni uniche: {p.get('formulations_distinct')}",
            f"  Forme nel catalogo attivo: {p.get('forms_active')}",
            f"  Profili morfologici: {p.get('profiles_n')} (completi frame/senso: {p.get('profiles_complete')})",
            f"  Singleton obbligatori: {p.get('singletons_n')} · densita minima M: {p.get('min_density_M')}",
            f"  Motore: {p.get('engine')} · catalogo: {p.get('active_catalog')}",
            f"  Libro corrente in Book Studio: {p.get('book_studio_configs')} (policy: un solo libro)",
            f"  All-start obbligatorio: {'si' if p.get('all_start_requirement') else 'no'}",
            f"  Variante finestre: {'adottata' if p.get('p3c_window_adopted') else 'NON adottata come contratto'}",
            "",
            "Preflight matematico (catalogo 029):",
            f"  Formulazioni superstiti nel nucleo all-start: {p.get('preflight_survivors')}",
            f"  Riproduzione GPT (0 superstiti): {'si' if p.get('preflight_match_gpt_zero') else 'no'}",
            f"  Sintesi congiunta 100x60: {p.get('joint_primary_status')} ({p.get('joint_primary_reason')})",
            "",
            "Profilazione integrale / LMP:",
            f"  Candidati profilati: {(DA.completeness_metrics() or {}).get('candidates_profiled_n')} / "
            f"{(DA.completeness_metrics() or {}).get('candidates_n')}",
            f"  LMP campi: {(DA.lmp_coverage() or {}).get('fields_registry_n')} · "
            f"schede: {(DA.lmp_coverage() or {}).get('candidates_with_sheet')} · "
            f"gate: {((DA.lmp_coverage() or {}).get('gates') or {})}",
            f"  Risorse LMP: {(DA.lmp_coverage() or {}).get('resources_studied')} · "
            f"stati: {(DA.lmp_coverage() or {}).get('resources_by_state')}",
            f"  Libro autonomo trovato: {(DA.lmp_coverage() or {}).get('book_autonomous_config_found')}",

            "",
            "Prove gia ottenute:",
            f"  Pilota originale 200 pagine: {'PASS' if p.get('pilot_ok') else 'non verificato'} ({p.get('pilot_pages')} pagine)",
            f"  Controllo combinatorio 100x40: {'PASS' if p.get('combinatorial_pages_100x40') else 'no'} ({p.get('combinatorial_compatible')} contenuti compatibili)",
            "",
            "Libro sul patrimonio editoriale:",
            f"  densita 40: {p.get('book_density_40')}",
            f"  densita 60: {p.get('book_density_60')}",
            f"  densita 80: {p.get('book_density_80')}",
            f"  Prossimo ostacolo: {p.get('next_gap')}",
            "",
            f"Lab: {s['lab']}",
        ]
        self.body.setPlainText("\n".join(str(x) for x in lines))


class LibraryView(_Base):
    def __init__(self) -> None:
        super().__init__("Biblioteca")
        self.table = QTableWidget(0, 4)
        self.table.setHorizontalHeaderLabels(["source_id", "tema", "lingua", "stato"])
        self.v.addWidget(self.table)
        self.refresh()

    def refresh(self) -> None:
        rows = DA.sources_rows()
        self.table.setRowCount(len(rows))
        for i, r in enumerate(rows):
            self.table.setItem(i, 0, QTableWidgetItem(str(r.get("source_id", ""))))
            self.table.setItem(i, 1, QTableWidgetItem(str(r.get("theme", ""))[:80]))
            self.table.setItem(i, 2, QTableWidgetItem(str(r.get("language", "it"))))
            self.table.setItem(i, 3, QTableWidgetItem(str(r.get("status", r.get("record_id", "")))))


class ThoughtsView(_Base):
    open_path = Signal(list, object)

    def __init__(self) -> None:
        super().__init__("Pensieri")
        row = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText("Cerca concetto / parola")
        self.search.textChanged.connect(self.refresh)
        self.source = QComboBox()
        self.source.addItems(["Patrimonio editoriale", "Catalogo storico"])
        self.source.currentIndexChanged.connect(self.refresh)
        row.addWidget(self.source)
        row.addWidget(self.search)
        self.v.addLayout(row)
        self.table = QTableWidget(0, 6)
        self.table.setHorizontalHeaderLabels(
            ["id", "stato", "forme", "editorial", "testo", "path"]
        )
        self.v.addWidget(self.table)
        btn = QPushButton("Apri percorso selezionato in Book Studio")
        btn.clicked.connect(self._open)
        self.v.addWidget(btn)
        self.refresh()

    def refresh(self) -> None:
        q = (self.search.text() or "").casefold()
        if self.source.currentIndex() == 0:
            rows = DA.p3c_thoughts()
            filtered = []
            for r in rows:
                blob = " ".join(str(r.get(k, "")) for k in ("thought_id", "text", "norm", "semantic_key"))
                if q and q not in blob.casefold():
                    continue
                filtered.append(r)
            self.table.setRowCount(len(filtered))
            self._rows = filtered
            for i, r in enumerate(filtered):
                self.table.setItem(i, 0, QTableWidgetItem(r.get("thought_id") or ""))
                self.table.setItem(i, 1, QTableWidgetItem(str(r.get("status") or "")))
                self.table.setItem(i, 2, QTableWidgetItem(str(len(r.get("forms") or []))))
                self.table.setItem(i, 3, QTableWidgetItem(str(r.get("author_approved"))))
                self.table.setItem(i, 4, QTableWidgetItem(str(r.get("text") or "")[:120]))
                self.table.setItem(i, 5, QTableWidgetItem("editoriale"))
            return
        rows = DA.thoughts_catalog()
        forms = DA.formulations()
        by_c = {}
        for f in forms:
            for cid in f.get("concept_ids") or []:
                if f.get("evidence_path"):
                    by_c.setdefault(cid, f)
        filtered = []
        for r in rows:
            blob = " ".join(str(r.get(k, "")) for k in ("concept_id", "interpretation", "generated_thought"))
            if q and q not in blob.casefold():
                continue
            filtered.append(r)
        self.table.setRowCount(len(filtered))
        self._rows = filtered
        for i, r in enumerate(filtered):
            cid = r.get("concept_id", "")
            ex = by_c.get(cid) or {}
            self.table.setItem(i, 0, QTableWidgetItem(cid))
            self.table.setItem(i, 1, QTableWidgetItem(str(r.get("MODEL_VALIDATED"))))
            self.table.setItem(i, 2, QTableWidgetItem(str(r.get("BOOK_REACHABLE"))))
            self.table.setItem(i, 3, QTableWidgetItem(str(r.get("EDITORIALLY_APPROVED"))))
            self.table.setItem(i, 4, QTableWidgetItem(str(ex.get("surface") or r.get("generated_thought") or "")))
            self.table.setItem(i, 5, QTableWidgetItem("si" if ex.get("evidence_path") or r.get("example_evidence_path") else "no"))

    def _open(self) -> None:
        i = self.table.currentRow()
        if i < 0:
            return
        r = self._rows[i]
        path = r.get("example_evidence_path")
        if not path:
            for f in DA.formulations():
                if r.get("concept_id") in (f.get("concept_ids") or []) and f.get("evidence_path"):
                    path = f["evidence_path"]
                    break
        if not path:
            QMessageBox.information(self, "Percorso", "Nessun evidence_path per questo concetto.")
            return
        self.open_path.emit(path, None)


class GrammarView(_Base):
    def __init__(self) -> None:
        super().__init__("Grammatiche")
        self.list = QListWidget()
        self.v.addWidget(self.list)
        self.ex = QPlainTextEdit()
        self.ex.setReadOnly(True)
        self.v.addWidget(self.ex)
        self.refresh()

    def refresh(self) -> None:
        self.list.clear()
        for r in DA.rules_rows():
            self.list.addItem(QListWidgetItem(f"{r.get('rule_id')} · {r.get('status')} · {r.get('typed_input')}"))
        lex = DA.status_summary().get("lexdb") or {}
        self.ex.setPlainText(
            "Famiglie operative:\n"
            "- R_IMP_2ADV / R_IMP_3ADV (probe 019 closed_imp) — 552 superfici frozen\n"
            "- compose.closed_k03 (K0 LexDB) — 24 superfici frozen\n"
            f"- compose.closed_lex_imp (LexDB readings) — chiusure: {lex.get('closed_with_adv_class')} "
            f"(ablation senza adv_class: {lex.get('closed_ablated_no_adv_class')})\n"
            "Esempi: respira qui ora · dentro nasce quiete · cambia ancora piano\n"
            "Stati: MODEL_VALIDATED parziale · G0_G3 non su tutte le 552 · EDITORIAL PENDING"
        )


class GenerationView(_Base):
    def __init__(self) -> None:
        super().__init__("Generazione")
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        row = QHBoxLayout()
        b0 = QPushButton("Profilazione integrale")
        b0.clicked.connect(lambda: self._run("lexmath/run_integral_addendum.py"))
        b1 = QPushButton("Scoperta CP-SAT all-start")
        b1.clicked.connect(lambda: self._run("lexmath/joint_allstart_030revb.py"))
        b2 = QPushButton("Preflight matematico")
        b2.clicked.connect(lambda: self._run("lexmath/run_lab_030revb.py"))
        row.addWidget(b0)
        row.addWidget(b1)
        row.addWidget(b2)
        self.v.addLayout(row)
        note = QLabel("Il preflight gira prima del solutore. Se il nucleo e' vuoto, le pagine non partono.")
        note.setWordWrap(True)
        note.setObjectName("dim")
        self.v.addWidget(note)
        self.v.addWidget(self.log)
        self._threads = []

    def _run(self, script: str) -> None:
        self.log.appendPlainText(f"— job {script}")
        th, worker = start_job(
            script,
            lambda m: self.log.appendPlainText(m),
            lambda rc, tail: self.log.appendPlainText(f"FINE rc={rc}\n{tail}"),
            lambda e: self.log.appendPlainText(f"ERRORE {e}"),
        )
        self._threads.append((th, worker))


class ExportView(_Base):
    def __init__(self) -> None:
        super().__init__("Esportazione")
        self.list = QListWidget()
        self.v.addWidget(self.list)
        note = QLabel("Export traccia: usa Book Studio. Qui elenco artefatti consultabili in results/ e catalog/.")
        note.setWordWrap(True)
        note.setObjectName("dim")
        self.v.addWidget(note)
        self.refresh()

    def refresh(self) -> None:
        self.list.clear()
        for name in DA.results_files():
            self.list.addItem(f"results/{name}")
        self.list.addItem("catalog/THOUGHT_CATALOG.jsonl")
        self.list.addItem("catalog/FORMULATIONS.jsonl")
        self.list.addItem("book_studio/TRACEGEN_BOOK_STUDIO_STANDALONE.html (review HTML, non app principale)")

from app.views.vocab_view import VocabView  # noqa: E402
from app.views.verify_view import VerifyView  # noqa: E402
