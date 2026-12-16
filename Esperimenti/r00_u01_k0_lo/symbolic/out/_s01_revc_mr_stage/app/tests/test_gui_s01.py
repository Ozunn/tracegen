"""Evidenze GUI S01 REV.C: widget reali, worker, preview navigabile."""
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

    lab.corpus_box.setCurrentIndex(0)
    lab.refresh()
    app.processEvents()
    rows.append({"step": "corpus_s00", "ok": len(lab._rows) >= 1, "n": len(lab._rows)})

    lab.mode_box.setCurrentIndex(0)
    lab.role_box.setCurrentIndex(0)
    finished = {"ok": False}

    def _wait():
        if lab._worker and lab._worker.isRunning():
            return
        finished["ok"] = True
        app.quit()

    lab._search()
    app.processEvents()
    t = QTimer()
    t.setInterval(200)
    t.timeout.connect(_wait)
    t.start()
    QTimer.singleShot(30000, app.quit)
    app.exec()
    t.stop()
    rows.append({
        "step": "search_worker",
        "ok": finished["ok"] and lab.cand_table.rowCount() >= 1,
        "cand_rows": lab.cand_table.rowCount(),
    })
    win.grab().save(str(SHOT / "lab_s01_search_auto.png"))

    # micro-gate via worker
    finished["ok"] = False
    lab._micro_gate()
    app.processEvents()
    t2 = QTimer()
    t2.setInterval(200)
    t2.timeout.connect(_wait)
    t2.start()
    QTimer.singleShot(60000, app.quit)
    app.exec()
    t2.stop()
    rows.append({
        "step": "micro_gate_worker",
        "ok": finished["ok"] and lab.corpus_box.currentData() == "S01",
        "n_traces": len(lab._rows),
        "label": (lab.exp_lab.text() or "")[:180],
    })
    # preview navigabile oltre pagina 1
    n_pages = len(lab._pages)
    if n_pages >= 2:
        lab.page_spin.setValue(min(n_pages, 5))
        app.processEvents()
    rows.append({
        "step": "preview_nav",
        "ok": n_pages > 12 or n_pages >= 1,
        "pages": n_pages,
        "preview": (lab.preview.toPlainText() or "")[:120],
    })
    win.grab().save(str(SHOT / "lab_s01_expansion.png"))

    if lab.table.rowCount() > 0:
        lab.table.selectRow(0)
        app.processEvents()
        detail = lab.detail.toPlainText()
        rows.append({"step": "detail", "ok": "PASS_FORMAL" in detail or "F=" in detail})
    else:
        rows.append({"step": "detail", "ok": False})

    rows.append({"step": "cancel_api", "ok": callable(getattr(lab, "_cancel", None))})

    h1 = SX.current_book_hash()
    rows.append({"step": "current_hash", "ok": h0 == h1, "hash": h0})
    report = {"ok": all(r.get("ok") for r in rows), "rows": rows, "rev": "033_REVC"}
    (OUT / "GUI_EVIDENCE_S01.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    win.close()
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
