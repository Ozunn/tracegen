"""Sezione Book Studio — layout stabile, undo/redo, cronologia pagine."""
from __future__ import annotations

import json
import random
from pathlib import Path

from PySide6.QtWidgets import QFileDialog, QMessageBox, QWidget

from app.adapters import data_access as DA
from app.adapters.paths import STUDIO
from app.services import trace_eval as TE
from app.services.session_history import SessionHistory
from app.views.book_studio_build import build_ui
from app.views.book_studio_meta import first_failing_gpt_cex, status_human, verification_meta


class BookStudioView(QWidget):
    def __init__(self) -> None:
        super().__init__()
        self.bundle: dict | None = None
        self.spread = 0
        self.used: set[str] = set()
        self.seq: list[dict] = []
        self.direction = 1
        self.started = False
        self.mode = "reader"
        self.hist = SessionHistory()
        build_ui(self)
        self.reload_configs()

    def _snapshot(self) -> dict:
        return {
            "used": set(self.used), "seq": list(self.seq), "started": self.started,
            "direction": self.direction, "spread": self.spread,
            "dir_enabled": self.dir_box.isEnabled(),
        }

    def _restore(self, snap: dict) -> None:
        self.used = set(snap["used"])
        self.seq = list(snap["seq"])
        self.started = snap["started"]
        self.direction = snap["direction"]
        self.spread = snap["spread"]
        self.dir_box.setEnabled(snap["dir_enabled"])
        if not snap["dir_enabled"]:
            self.dir_box.setCurrentIndex(0 if self.direction == 1 else 1)
        self.render()

    def undo_word(self) -> None:
        snap = self.hist.pop_undo(self._snapshot())
        if snap:
            self._restore(snap)
            self._refresh_actions()

    def redo_word(self) -> None:
        snap = self.hist.pop_redo(self._snapshot())
        if snap:
            self._restore(snap)
            self._refresh_actions()

    def hist_back(self) -> None:
        s = self.hist.back_page(self.spread)
        if s is not None:
            self.spread = s
            self.render()
            self._refresh_actions()

    def hist_fwd(self) -> None:
        s = self.hist.fwd_page(self.spread)
        if s is not None:
            self.spread = s
            self.render()
            self._refresh_actions()

    def _refresh_actions(self) -> None:
        self.btn_undo.setEnabled(bool(self.hist.undo))
        self.btn_redo.setEnabled(bool(self.hist.redo))
        self.btn_back.setEnabled(bool(self.hist.page_back))
        self.btn_fwd.setEnabled(bool(self.hist.page_fwd))

    def reload_configs(self) -> None:
        self.cfg.blockSignals(True)
        self.cfg.clear()
        self._configs = DA.list_configs()
        idx = DA.load_json(STUDIO / "catalog_index.json") or {}
        default_id = idx.get("default_id")
        prefer = 0
        for i, c in enumerate(self._configs):
            label = c.get("title") or c.get("id") or "?"
            self.cfg.addItem(label, c)
            if default_id and c.get("id") == default_id:
                prefer = i
        # SINGLE_ACTIVE_BOOK: un solo libro selezionabile; niente cronologia prototipi
        self.cfg.setEnabled(len(self._configs) > 1)
        self.cfg.setToolTip(
            "Libro corrente (unico). I prototipi storici restano in Git/archivio, non qui."
            if len(self._configs) <= 1
            else "Scegli il libro da leggere."
        )
        self.cfg.blockSignals(False)
        if self._configs:
            self.cfg.setCurrentIndex(prefer)
            self._on_cfg()

    def _on_cfg(self) -> None:
        c = self.cfg.currentData()
        if not c:
            return
        if self.seq and not self._confirm_switch():
            return
        b = DA.load_bundle(c["bundle"])
        if not b:
            QMessageBox.warning(self, "Libro", f"File non trovato:\n{c['bundle']}")
            return
        self.bundle = b
        wpp = c.get("words_per_page")
        note = c.get("user_label") or ""
        self.kind_lab.setText(
            f"{c.get('n_pages')} pag." + (f" · {wpp} parole" if wpp else "") + (f"\n{note}" if note else "")
        )
        self.reset_trace(silent=True)
        self.spread = 0
        self.hist.clear_page()
        self.goto.setMaximum(max(1, len(b.get("pages") or [])))
        self._sync_lab_buttons()
        self.render()
        self._refresh_actions()

    def _sync_lab_buttons(self) -> None:
        lab = self.mode == "lab"
        if hasattr(self, "btn_path"):
            self.btn_path.setVisible(lab)
        if hasattr(self, "btn_cex"):
            self.btn_cex.setVisible(lab)

    def _confirm_switch(self) -> bool:
        r = QMessageBox.question(
            self, "Cambio configurazione",
            "La traccia attuale verra azzerata. Continuare?",
        )
        return r == QMessageBox.StandardButton.Yes

    def _on_paper(self) -> None:
        if hasattr(self, "book"):
            self.book.set_paper_preset(str(self.paper_box.currentData() or "scura"))
            self.render()

    def _on_mode(self) -> None:
        self.mode = "lab" if self.mode_box.currentIndex() == 1 else "reader"
        self._sync_lab_buttons()
        self.render()

    def reset_trace(self, silent: bool = False) -> None:
        if self.seq:
            self.hist.push_undo(self._snapshot())
        self.used = set()
        self.seq = []
        self.started = False
        self.dir_box.setEnabled(True)
        self.render()
        self._refresh_actions()

    def _set_spread(self, s: int) -> None:
        if not self.bundle:
            return
        max_s = max(0, (len(self.bundle["pages"]) - 1) // 2)
        ns = max(0, min(max_s, s))
        self.hist.navigate_page(self.spread, ns)
        self.spread = ns
        self.render()
        self._refresh_actions()

    def prev_spread(self) -> None:
        self._set_spread(self.spread - 1)

    def next_spread(self) -> None:
        self._set_spread(self.spread + 1)

    def random_spread(self) -> None:
        if not self.bundle:
            return
        max_s = max(0, (len(self.bundle["pages"]) - 1) // 2)
        self._set_spread(random.randint(0, max_s))

    def goto_page(self) -> None:
        self._set_spread((self.goto.value() - 1) // 2)

    def _end_spread(self) -> None:
        if self.bundle:
            self._set_spread((len(self.bundle["pages"]) - 1) // 2)

    def _choose(self, oid: str) -> None:
        if not self.bundle:
            return
        occ = next((o for o in TE.all_occs(self.bundle) if o["occ_id"] == oid), None)
        if not occ:
            return
        direction = int(self.dir_box.currentData() or 1)
        if not TE.validate_move(self.bundle, self.used, self.seq, occ, direction):
            return
        self.hist.push_undo(self._snapshot())
        if "P1" in (self.bundle.get("profile") or "") and not self.started:
            self.started = True
            self.direction = direction
            self.dir_box.setEnabled(False)
        self.used.add(oid)
        self.seq.append(occ)
        idx = TE.page_index(self.bundle, occ["page_id"])
        if idx >= 0:
            ns = idx // 2
            self.hist.navigate_page(self.spread, ns)
            self.spread = ns
        self.render()
        self._refresh_actions()

    def play_path(self) -> None:
        if not self.bundle:
            return
        t = next((x for x in (self.bundle.get("thoughts") or []) if x.get("evidence_path")), None)
        if not t:
            QMessageBox.information(self, "Percorso", "Nessun evidence_path nel bundle.")
            return
        self.open_path(t["evidence_path"], None)

    def export_trace(self) -> None:
        path, _ = QFileDialog.getSaveFileName(self, "Esporta", "trace.json", "JSON (*.json)")
        if not path:
            return
        ev = TE.evaluate(self.bundle or {}, self.used, self.seq, int(self.dir_box.currentData() or 1))
        blob = {
            "seq": self.seq, "status": ev["status"], "config": (self.bundle or {}).get("id"),
            "interpretation": ev.get("interpretation"),
        }
        Path(path).write_text(json.dumps(blob, ensure_ascii=False, indent=2), encoding="utf-8")

    def open_path(self, steps: list[dict], bundle_rel: str | None = None) -> None:
        if bundle_rel:
            for i, c in enumerate(self._configs):
                if c.get("bundle") == bundle_rel or bundle_rel in (c.get("id") or ""):
                    self.cfg.setCurrentIndex(i)
                    break
        if not self.bundle:
            return
        direction = int(self.dir_box.currentData() or 1)
        chk = TE.validate_replay(self.bundle, steps, direction)
        if not chk.get("ok"):
            QMessageBox.warning(self, "Replay illegale", f"Passo {chk.get('at')}: {chk.get('reason')}")
            return
        self.hist.push_undo(self._snapshot())
        self.mode_box.setCurrentIndex(1)
        self.used, self.seq = set(chk["used"]), list(chk["seq"])
        if "P1" in (self.bundle.get("profile") or "") and self.seq:
            self.started, self.direction = True, direction
            self.dir_box.setEnabled(False)
        if self.seq:
            self.spread = max(0, TE.page_index(self.bundle, self.seq[0]["page_id"]) // 2)
        self.render()
        self._refresh_actions()

    def render(self) -> None:
        if not self.bundle:
            return
        pages = self.bundle["pages"]
        left_i = self.spread * 2
        right_i = left_i + 1
        direction = int(self.dir_box.currentData() or 1)
        allow = {o["occ_id"] for o in TE.legal_next(self.bundle, self.used, self.seq, direction)}
        left = pages[left_i] if left_i < len(pages) else None
        right = pages[right_i] if right_i < len(pages) else None
        self.book.set_spread(
            left, right,
            left_i + 1 if left else None,
            right_i + 1 if right else None,
            allow, self.used,
        )
        hi = min(right_i + 1, len(pages)) if right else left_i + 1
        self.spread_lab.setText(f"Pagine {left_i + 1}–{hi} / {len(pages)}")
        self.trace_lab.setText(" · ".join(x["form"] for x in self.seq) or "(vuota)")
        ev = TE.evaluate(self.bundle, self.used, self.seq, direction)
        self.status_lab.setText(status_human(ev))
        inter = ev.get("interpretation") or {}
        nxt = ev.get("next_symbol")
        if nxt:
            g = {"square": "□", "triangle": "△", "rhombus": "◇", "circle": "○"}
            self.info_lab.setText(f"Prossimo simbolo: {g.get(nxt, nxt)}")
        elif inter.get("state"):
            self.info_lab.setText(f"Catalogo: {inter.get('state')}")
        elif inter and inter.get("formula"):
            self.info_lab.setText(f"Lettura: {inter.get('formula')}")
        elif (self.bundle.get("profile") or "") == "SYMBOLIC_PATH":
            self.info_lab.setText("Parti dal quadrato. Una parola per simbolo.")
        else:
            self.info_lab.setText("Clicca le parole per costruire la traccia.")
        meta = verification_meta(self.bundle)
        if self.mode == "lab":
            rec = ev.get("recover_info") or {}
            cont = rec.get("continuations_on_pages") or inter.get("continuations") or []
            self.diag.setText(
                f"{meta}\n"
                f"Famiglia: {self.bundle.get('family_id')} · stato: {self.bundle.get('family_status')}\n"
                f"Parole usate: {len(self.used)} · recuperabile: {ev.get('recoverable')}\n"
                f"Continuazioni utili sulle pagine: {', '.join(cont[:12]) if cont else '—'}"
            )
        else:
            self.diag.setText(meta)

    def replay_gpt_cex(self) -> None:
        if not self.bundle:
            return
        c = first_failing_gpt_cex(self.bundle)
        if not c:
            QMessageBox.information(self, "Controesempi", "Nessun controesempio GPT nel bundle.")
            return
        steps = c.get("occs") or []
        if not steps:
            QMessageBox.warning(self, "Controesempi", "Controesempio senza occ_id.")
            return
        self.open_path(steps, None)
