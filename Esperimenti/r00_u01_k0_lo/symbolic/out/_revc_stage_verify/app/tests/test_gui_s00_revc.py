"""Evidenze GUI Windows: laboratorio S00 REV.C (pos/neg/confronto)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
OUT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "symbolic" / "out"
SHOT = OUT / "gui_evidence_revc"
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

    win.show_section("symbolic")
    app.processEvents()
    lab = win.views["symbolic"]
    rows.append({"step": "navigazione_lab", "ok": win.stack.currentWidget() is lab})

    hash0 = SX.current_book_hash()
    lab._load_pos()
    pos = SX.verify_experiment(SX.POS_PRESET, d=2, r_max=2)
    rows.append({"step": "config_positiva", "ok": pos.get("ok") is True, "human": pos.get("human")})

    lab._load_neg()
    neg = SX.verify_experiment(SX.NEG_PRESET, d=2, r_max=2)
    rows.append(
        {
            "step": "config_negativa_supervisore",
            "ok": neg.get("ok") is False and (neg.get("counts") or {}).get("FAIL", 0) > 0,
            "fail_n": (neg.get("counts") or {}).get("FAIL"),
            "counterexamples_n": len(neg.get("counterexamples") or []),
        }
    )

    # Confronto senza QMessageBox (modalita' headless del test)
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
    cmp_path = OUT / "LAB_COMPARE_REVC.json"
    cmp_path.write_text(json.dumps(cmp, ensure_ascii=False, indent=2), encoding="utf-8")
    rows.append({"step": "confronto_pos_neg", "ok": cmp_path.is_file() and pos.get("ok") and not neg.get("ok")})

    lab.exp_lab.setText(neg.get("human") or "")
    lab.exp_detail.setPlainText(
        "=== POSITIVO ===\n"
        + lab._format_exp(pos)
        + "\n\n=== NEGATIVO ===\n"
        + lab._format_exp(neg)
    )
    app.processEvents()
    pix = win.grab()
    p1 = SHOT / "lab_negative_fail.png"
    pix.save(str(p1))
    rows.append({"step": "screenshot_neg", "ok": p1.exists(), "path": str(p1)})

    hash1 = SX.current_book_hash()
    rows.append(
        {
            "step": "current_hash_invariato",
            "ok": hash0 == hash1 and pos.get("current_unchanged") and neg.get("current_unchanged"),
            "hash": hash0,
        }
    )

    report = {"ok": all(r.get("ok") for r in rows), "rows": rows, "current_hash": hash0}
    (OUT / "GUI_EVIDENCE_REVC.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    win.close()
    app.quit()
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
