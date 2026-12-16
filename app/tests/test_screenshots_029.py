"""Screenshot Progetto/Pensieri/Vocabolario/Book Studio 029."""
from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT))
SHOT = ROOT / "Esperimenti" / "r00_u01_k0_lo" / "p3c" / "results" / "screenshots_029"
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
        for i in range(book.cfg.count()):
            c = book.cfg.itemData(i)
            cid = str((c or {}).get("id") or "")
            if "p3c_rebuilt_d40" in cid or "p3c_original_pilot" in cid or "editorial" in cid:
                book.cfg.setCurrentIndex(i)
                break
        app.processEvents()
    vocab = win.views.get("vocab")
    if vocab is not None and hasattr(vocab, "mode"):
        vocab.mode.setCurrentIndex(1)
        vocab.refresh()
        app.processEvents()
    thoughts = win.views.get("thoughts")
    if thoughts is not None and hasattr(thoughts, "source"):
        thoughts.source.setCurrentIndex(0)
        thoughts.refresh()
        app.processEvents()
    rows = []
    for key, name in (
        ("project", "01_Progetto_029.png"),
        ("thoughts", "02_Pensieri_029.png"),
        ("vocab", "03_Vocabolario_029.png"),
        ("book", "04_Book_Studio_029.png"),
    ):
        win.show_section(key)
        app.processEvents()
        path = SHOT / name
        ok = win.grab().save(str(path))
        rows.append({"id": name, "ok": bool(ok and path.exists()), "path": str(path)})
    win.close()
    app.processEvents()
    report = {"passed": sum(1 for r in rows if r["ok"]), "n": len(rows), "rows": rows}
    (OUT / "TEST_SCREENSHOTS_029.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0 if report["passed"] == report["n"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
