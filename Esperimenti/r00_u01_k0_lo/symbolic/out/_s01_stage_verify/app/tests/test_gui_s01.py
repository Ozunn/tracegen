"""Evidenze GUI S01: ricerca candidati + micro-gate senza toccare CURRENT."""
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
    from PySide6.QtWidgets import QApplication

    from app.shell.main_window import MainWindow
    from app.services import s01_actions as S01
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
    rows.append({"step": "lab", "ok": win.stack.currentWidget() is lab})

    h0 = SX.current_book_hash()
    payload = S01.search_candidates("square")
    lab._fill_cands(payload)
    app.processEvents()
    rows.append({
        "step": "search_square",
        "ok": payload.get("current_unchanged") and (payload.get("roles") or {}).get("square", {}).get("metrics", {}).get("verified", 0) >= 1,
        "metrics": (payload.get("roles") or {}).get("square", {}).get("metrics"),
    })

    gate = S01.run_micro_gate()
    if gate.get("proposal") and gate["proposal"].get("expanded_lexica"):
        lab._set_lex(gate["proposal"]["expanded_lexica"])
    lab.exp_lab.setText(f"S01 {gate.get('status')} nuove={gate.get('auto_new_per_symbol')}")
    lab.exp_detail.setPlainText(json.dumps(gate.get("product"), ensure_ascii=False, indent=2))
    app.processEvents()
    pix = win.grab()
    p1 = SHOT / "lab_s01_expansion.png"
    pix.save(str(p1))
    rows.append({
        "step": "micro_gate",
        "ok": gate.get("status") in {"PASS_MACHINE_EXPANSION", "PARTIAL"} and gate.get("current_unchanged"),
        "status": gate.get("status"),
        "auto_new": gate.get("auto_new_per_symbol"),
        "product": gate.get("product"),
    })
    rows.append({"step": "screenshot", "ok": p1.exists(), "path": str(p1)})
    h1 = SX.current_book_hash()
    rows.append({"step": "current_hash", "ok": h0 == h1, "hash": h0})

    report = {"ok": all(r.get("ok") for r in rows), "rows": rows}
    (OUT / "GUI_EVIDENCE_S01.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    print(json.dumps(report, ensure_ascii=False, indent=2))
    win.close()
    app.quit()
    return 0 if report["ok"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
