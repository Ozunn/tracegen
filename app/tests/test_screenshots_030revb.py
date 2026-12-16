"""Screenshot Progetto/Vocabolario/Verifica/Book Studio 030 REV.B."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SHOT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "p3c" / "results" / "screenshots_030revb"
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
    if book is not None and hasattr(book, "cfg"):
        # un solo libro CURRENT
        app.processEvents()
    vocab = win.views.get("vocab")
    if vocab is not None and hasattr(vocab, "mode"):
        vocab.mode.setCurrentIndex(2)  # schede matematiche
        vocab.refresh()
        app.processEvents()
    verify = win.views.get("verify")
    if verify is not None and hasattr(verify, "refresh"):
        verify.refresh()
        app.processEvents()
    rows = []
    for key, name in (
        ("project", "01_Progetto_030REVB.png"),
        ("vocab", "02_Vocabolario_math_030REVB.png"),
        ("verify", "03_Verifica_030REVB.png"),
        ("book", "04_Book_Studio_single_030REVB.png"),
        ("thoughts", "05_Pensieri_030REVB.png"),
        ("generation", "06_Generazione_030REVB.png"),
    ):
        win.show_section(key)
        app.processEvents()
        path = SHOT / name
        ok = win.grab().save(str(path))
        rows.append({"id": name, "ok": bool(ok and path.exists()), "path": str(path)})
    win.close()
    app.processEvents()
    report = {
        "passed": sum(1 for r in rows if r["ok"]),
        "n": len(rows),
        "rows": rows,
        "single_book_configs": book.cfg.count() if book is not None else None,
        "LOCK": False,
    }
    (OUT / "TEST_SCREENSHOTS_030REVB.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
