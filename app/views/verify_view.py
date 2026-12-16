"""Sezione Verifica: preflight, diagnosi, test matematici."""
from __future__ import annotations

from PySide6.QtWidgets import QHBoxLayout, QListWidget, QPlainTextEdit, QPushButton

from app.adapters import data_access as DA
from app.adapters.paths import P3C_RESULTS
from app.services.jobs import start_job
from app.views.section_base import SectionBase


class VerifyView(SectionBase):
    def __init__(self) -> None:
        super().__init__("Verifica")
        self.log = QPlainTextEdit()
        self.log.setReadOnly(True)
        row = QHBoxLayout()
        b0 = QPushButton("Diagnosi lessicale")
        b0.clicked.connect(lambda: self._run("lexmath/run_lab_030revb.py"))
        b1 = QPushButton("Test integrale A-H")
        b1.clicked.connect(lambda: self._run("lexmath/tests_integral_addendum.py"))
        b2 = QPushButton("Profilazione integrale")
        b2.clicked.connect(lambda: self._run("lexmath/run_integral_addendum.py"))
        row.addWidget(b0)
        row.addWidget(b1)
        row.addWidget(b2)
        self.v.addLayout(row)
        self.summary = QPlainTextEdit()
        self.summary.setReadOnly(True)
        self.v.addWidget(self.summary)
        self.files = QListWidget()
        self.v.addWidget(self.files)
        self.v.addWidget(self.log)
        self._threads = []
        self.refresh()

    def refresh(self) -> None:
        self.files.clear()
        for name in DA.results_files():
            self.files.addItem(name)
        if P3C_RESULTS.exists():
            for name in sorted(P3C_RESULTS.glob("*030REVB*")):
                self.files.addItem(f"p3c/results/{name.name}")
        pre = DA.preflight_summary()
        diag = DA.diagnosis_summary()
        met = DA.completeness_metrics()
        disc = DA.discovery_summary()
        hist = (pre.get("history") or [{}])[0]
        primary = (disc.get("primary_100x60") or {})
        self.summary.setPlainText(
            "Preflight all-start (parole stampate / parole differenti / continuazioni):\n"
            f"  formulazioni attive: {pre.get('active_formulations_n')} · "
            f"parole differenti: {hist.get('words')} · inizi: {hist.get('starts')}\n"
            f"  superstiti nucleo: {pre.get('survivors')} · match GPT zero: {pre.get('match_gpt_zero')}\n"
            f"  parole bloccanti (sample): {', '.join((hist.get('blocked') or [])[:12])}\n"
            f"Completezza: candidati {met.get('candidates_n')} · profilati {met.get('candidates_profiled_n')} · "
            f"validati {met.get('candidates_validated_n')} · letture {met.get('readings_n')} · "
            f"UNKNOWN props {met.get('unknown_properties_n')}\n"
            f"Scoperta CP-SAT 100x60: {primary.get('status')} · "
            f"{((primary.get('counterexample') or {}).get('reason'))}\n"
            f"Capacita: D_min={((diag.get('capacita') or {}).get('D_min_necessary'))} · "
            f"alternative minime={((diag.get('capacita') or {}).get('alternatives_per_open_context_min'))}"
        )

    def _run(self, script: str) -> None:
        self.log.appendPlainText(f"— job {script}")
        th, worker = start_job(
            script,
            lambda m: self.log.appendPlainText(m),
            lambda rc, tail: (self.log.appendPlainText(f"FINE rc={rc}\n{tail}"), self.refresh()),
            lambda e: self.log.appendPlainText(f"ERRORE {e}"),
        )
        self._threads.append((th, worker))
