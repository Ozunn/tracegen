"""Screenshot Progetto/Vocabolario/Book Studio P3C."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SHOT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "p3c" / "results" / "screenshots_028"
OUT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "p3c" / "results"


def main() -> int:
    from PySide6.QtWidgets import QApplication

    from app.shell.main_window import MainWindow

    SHOT.mkdir(parents=True, exist_ok=True)
    app = QApplication(sys.argv)
    win = MainWindow()
    win.resize(1920, 1080)
    win.show()
    app.processEvents()
    book = win.views.get("book")
    if book is not None:
        for i in range(book.cfg.count()):
            c = book.cfg.itemData(i)
            if c and "p3c_cpsat_100_d42" in str(c.get("id") or ""):
                book.cfg.setCurrentIndex(i)
                break
        app.processEvents()
    vocab = win.views.get("vocab")
    if vocab is not None and hasattr(vocab, "mode"):
        vocab.mode.setCurrentIndex(1)
        vocab.refresh()
        app.processEvents()
    rows = []
    for key, name in (
        ("project", "01_Progetto_028.png"),
        ("vocab", "04_Vocabolario_candidati_028.png"),
        ("book", "08_Book_Studio_P3C_028.png"),
    ):
        win.show_section(key)
        app.processEvents()
        path = SHOT / name
        ok = win.grab().save(str(path))
        rows.append({"id": name, "ok": bool(ok and path.exists()), "path": str(path)})
    win.close()
    app.processEvents()
    report = {"passed": sum(1 for r in rows if r["ok"]), "n": len(rows), "rows": rows}
    (OUT / "TEST_SCREENSHOTS_028.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
