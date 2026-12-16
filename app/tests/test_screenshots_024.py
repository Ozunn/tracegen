"""Screenshot reali delle 9 sezioni (1920 e 1366)."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SHOT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "results" / "screenshots_024"
OUT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "results"

SECTIONS = [
    ("project", "01_Progetto.png"),
    ("library", "02_Biblioteca.png"),
    ("thoughts", "03_Pensieri.png"),
    ("vocab", "04_Vocabolario.png"),
    ("grammar", "05_Grammatiche.png"),
    ("generation", "06_Generazione.png"),
    ("verify", "07_Verifica.png"),
    ("book", "08_Book_Studio.png"),
    ("export", "09_Esportazione.png"),
]


def main() -> int:
    from PySide6.QtWidgets import QApplication

    from app.services import trace_eval as TE
    from app.shell.main_window import MainWindow

    SHOT.mkdir(parents=True, exist_ok=True)
    app = QApplication(sys.argv)
    win = MainWindow()
    rows = []
    for w, h, tag in ((1920, 1080, "1920"), (1366, 768, "1366")):
        win.resize(w, h)
        win.show()
        app.processEvents()
        if "vocab" in win.views:
            win.views["vocab"].refresh()
            if win.views["vocab"].table.rowCount() > 0:
                win.views["vocab"].table.selectRow(0)
                win.views["vocab"]._detail()
        if "verify" in win.views:
            win.views["verify"].refresh()
        if "book" in win.views and win.views["book"].bundle:
            b = win.views["book"]
            nxt = TE.legal_next(b.bundle, b.used, b.seq, 1)
            if nxt:
                b._choose(nxt[0]["occ_id"])
        app.processEvents()
        for key, name in SECTIONS:
            win.show_section(key)
            app.processEvents()
            path = SHOT / (name if tag == "1920" else f"{tag}_{name}")
            ok = win.grab().save(str(path))
            rows.append({
                "id": f"shot_{tag}_{name}",
                "ok": bool(ok and path.exists()),
                "path": str(path),
                "kind": "DESKTOP_TEST",
            })
    win.close()
    app.processEvents()
    report = {
        "passed": sum(1 for r in rows if r["ok"]),
        "n": len(rows),
        "rows": rows,
        "EXE_READY": False,
    }
    (OUT / "TEST_SCREENSHOTS_024.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"passed": report["passed"], "n": report["n"]}, indent=2))
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
