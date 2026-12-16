"""Un annullamento non sostituisce il PDF già scritto."""
from __future__ import annotations

from pathlib import Path
from typing import Any

_OUT = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_24" / "Oracolo_diagnostico_A5.pdf"


def _mark(path: Path) -> tuple[int, int] | None:
    if not path.is_file():
        return None
    stat = path.stat()
    return (stat.st_size, stat.st_mtime_ns)


def _pages(path: Path) -> int | None:
    if not path.is_file() or path.stat().st_size < 2048:
        return None
    import fitz

    with fitz.open(path) as doc:
        return len(doc)


def publication(action: str, completed: bool, pdf: Path | None = None) -> dict[str, Any]:
    target = pdf or _OUT
    before = _mark(target)
    if completed and action == "official" and pdf is None and not target.is_file():
        from studio.services.oracle_24_diagnostic import diagnostic_pdf

        diagnostic_pdf()
    after = _mark(target)
    pages = _pages(target) if completed and action == "official" else None
    if not completed or action != "official":
        note = "Generazione non completata. Il PDF precedente non è stato sostituito."
    elif pages == 100:
        note = "PDF diagnostico di 100 pagine. Non è una pubblicazione."
    elif not target.is_file():
        note = "Manca il PDF. Non se ne inventa uno."
    else:
        note = "Il PDF c'è, ma non è il diagnostico da 100 pagine."
    return {
        "pdf_replaced": before != after,
        "pdf_present": target.is_file(),
        "pages": pages,
        "note": note,
        "approved": False,
    }
