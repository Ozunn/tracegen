"""Evidenze GUI S01 REV.B: interazioni widget (corpus/modo/worker), no CURRENT."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "symbolic" / "out"
SHOT = OUT / "gui_evidence_s01"
SHOT.mkdir(parents=True, exist_ok=True)


def main() -> int:
    from PySide6.QtCore import QTimer
    from PySide6.QtWidgets import QApplication

    from app.shell.main_window import MainWindow
    from app.services import symbolic_experiment as SX

    rows: list[dict] = []
    app = QApplication(sys.argv)
    win = MainWindow()
    win.resize(1366, 768)
    win.show()
    app.processEvents()
    win.show_section("symbolic")
    app.processEvents()
    lab = win.views["symbolic"]
    rows.append({"step": "lab", "ok": win.stack.currentWidget() is lab})

    h0 = SX.current_book_hash()

    # corpus S00
    lab.corpus_box.setCurrentIndex(0)
    lab.refresh()
    app.processEvents()
    n_s00 = len(lab._rows)
    rows.append({"step": "corpus_s00", "ok": n_s00 >= 1, "n": n_s00})

    # modo autonomo + ricerca via bottone (worker)
    lab.mode_box.setCurrentIndex(0)  # autonomous
    lab.role_box.setCurrentIndex(0)  # square
    finished = {"ok": False}

    def _wait_worker():
        if lab._worker and lab._worker.isRunning():
            return
        finished["ok"] = True
        app.quit()

    lab._search()
    app.processEvents()
    timer = QTimer()
    timer.setInterval(200)
    timer.timeout.connect(_wait_worker)
    timer.start()
    # timeout di sicurezza
    QTimer.singleShot(25000, app.quit)
    app.exec()
    timer.stop()
    rows.append({
        "step": "search_worker_autonomous",
        "ok": finished["ok"] and lab.cand_table.rowCount() >= 1,
        "cand_rows": lab.cand_table.rowCount(),
        "mode": lab.mode_box.currentData(),
    })
    win.grab().save(str(SHOT / "lab_s01_search_auto.png"))

    # micro-gate via slot GUI
    lab._micro_gate()
    app.processEvents()
    rows.append({
        "step": "micro_gate_gui",
        "ok": "Micro-gate" in (lab.exp_lab.text() or ""),
        "label": lab.exp_lab.text()[:200],
        "corpus": lab.corpus_box.currentData(),
        "n_traces": len(lab._rows),
    })
    win.grab().save(str(SHOT / "lab_s01_expansion.png"))

    # dettaglio traccia S01
    if lab.table.rowCount() > 0:
        lab.table.selectRow(0)
        app.processEvents()
        detail = lab.detail.toPlainText()
        rows.append({
            "step": "detail_levels",
            "ok": "PASS_FORMAL" in detail and "valenza" in detail,
            "preview_len": len(lab.preview.toPlainText()),
        })
    else:
        rows.append({"step": "detail_levels", "ok": False, "reason": "no_rows"})

    win.grab().save(str(SHOT / "lab_s01_detail.png"))
    h1 = SX.current_book_hash()
    rows.append({"step": "current_hash", "ok": h0 == h1, "hash": h0})

    report = {"ok": all(r.get("ok") for r in rows), "rows": rows, "rev": "033_REVB"}
    (OUT / "GUI_EVIDENCE_S01.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    win.close()
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
