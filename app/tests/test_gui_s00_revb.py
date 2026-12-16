"""Evidenze GUI Windows: Book Studio + laboratorio S00 (REV.B)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "symbolic" / "out"
SHOT = OUT / "gui_evidence_revb"
SHOT.mkdir(parents=True, exist_ok=True)


def main() -> int:
    from PySide6.QtWidgets import QApplication

    from app.shell.main_window import MainWindow
    from app.services import symbolic_experiment as SX

    rows = []
    app = QApplication(sys.argv)
    win = MainWindow()
    win.resize(1366, 768)
    win.show()
    app.processEvents()
    rows.append({"step": "avvio", "ok": win.isVisible()})

    # Book Studio
    win.show_section("book")
    app.processEvents()
    book = win.views["book"]
    rows.append({"step": "navigazione_book", "ok": win.stack.currentWidget() is book})
    if book.bundle and book.bundle.get("pages"):
        from app.services import trace_eval as TE

        book.reset_trace(silent=True)
        chosen = []
        for _ in range(4):
            allow = TE.legal_next(book.bundle, book.used, book.seq, 1)
            if not allow:
                break
            oid = allow[0]["occ_id"]
            book._choose(oid)
            chosen.append(oid)
            app.processEvents()
        ev = TE.evaluate(book.bundle, book.used, book.seq, 1)
        rows.append(
            {
                "step": "quattro_scelte_completamento",
                "ok": len(book.seq) == 4,
                "n": len(book.seq),
                "engine": ev.get("engine_id") or ev.get("engine"),
                "status": ev.get("status"),
            }
        )
        pix = win.grab()
        p1 = SHOT / "book_after_4.png"
        pix.save(str(p1))
        rows.append({"step": "screenshot_book", "ok": p1.exists(), "path": str(p1)})
        book.reset_trace(silent=True)
        rows.append({"step": "reset", "ok": len(book.seq) == 0})

    # Laboratorio
    win.show_section("symbolic")
    app.processEvents()
    lab = win.views["symbolic"]
    rows.append({"step": "navigazione_lab", "ok": win.stack.currentWidget() is lab})
    lex = {s: SX.parse_lex_field(lab.lex_edits[s].toPlainText()) for s in lab.lex_edits}
    # errore intenzionale r_max
    bad = SX.verify_experiment(lex, d=2, r_max=1)
    rows.append(
        {
            "step": "modifica_sperimentale_rileva_errore",
            "ok": bad.get("ok") is False,
            "human": bad.get("human"),
            "touches_current": bad.get("touches_current_book") is False,
        }
    )
    good = SX.verify_experiment(lex, d=2, r_max=2)
    rows.append({"step": "esperimento_ok", "ok": good.get("ok") is True})
    exp = OUT / "LAB_EXPERIMENT.json"
    rows.append({"step": "esportazione_esperimento", "ok": exp.exists()})
    pix2 = win.grab()
    p2 = SHOT / "lab_parametric.png"
    pix2.save(str(p2))
    rows.append({"step": "screenshot_lab", "ok": p2.exists(), "path": str(p2)})

    report = {"ok": all(r.get("ok") for r in rows), "rows": rows}
    (OUT / "GUI_EVIDENCE_REVB.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
