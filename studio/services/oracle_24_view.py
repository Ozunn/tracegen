"""Fogli del PDF diagnostico. Lo schermo mostra quelle stesse pagine."""
from __future__ import annotations

import hashlib
import shutil
from pathlib import Path
from typing import Any

DPI = 110
CACHE = Path(__file__).resolve().parents[2] / "Esperimenti" / "oracolo_24" / "fogli"
_REASON = (
    "Diagnostico: nessuna porta è pronta. "
    "Le pagine non contengono frasi messe per riempire i buchi. "
    "Non è una pubblicazione."
)


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_pdf() -> Path:
    from studio.services.oracle_24_diagnostic import diagnostic_pdf

    done = diagnostic_pdf()
    if not done.get("ok"):
        raise RuntimeError("diagnostico_non_scritto")
    return Path(done["path"])


def ensure_sheets() -> dict[str, Any]:
    pdf = source_pdf()
    digest = _sha(pdf)
    CACHE.mkdir(parents=True, exist_ok=True)
    paths = [CACHE / f"p{i:03d}.png" for i in range(1, 101)]
    stamp = CACHE / "source.sha256"
    ready = stamp.is_file() and stamp.read_text(encoding="utf-8").strip() == digest
    ready = ready and all(path.is_file() for path in paths)
    if not ready:
        import fitz

        with fitz.open(pdf) as doc:
            if len(doc) != 100:
                return {"ok": False, "reason": "pdf_non_da_100_pagine", "pages": len(doc)}
            for index, page in enumerate(doc):
                page.get_pixmap(dpi=DPI, alpha=False).save(paths[index])
        stamp.write_text(digest, encoding="utf-8")
    return {
        "ok": True,
        "pdf": pdf,
        "sha256": digest,
        "dpi": DPI,
        "paths": paths,
    }


def libro_payload() -> dict[str, Any]:
    try:
        sheets = ensure_sheets()
    except Exception as exc:
        return {"ok": False, "pages": [], "reason": str(exc), "diagnostic": True, "approved": False}
    if not sheets.get("ok"):
        return {"ok": False, "pages": [], "reason": sheets.get("reason"), "diagnostic": True, "approved": False}
    pages = [{"n": index, "image": path.as_uri()} for index, path in enumerate(sheets["paths"], 1)]
    return {
        "ok": True,
        "mode": "ORACOLO_24",
        "diagnostic": True,
        "approved": False,
        "certified": False,
        "current": False,
        "touches_current": False,
        "label": "DIAGNOSTIC_NOT_EDITORIAL_APPROVAL",
        "reason": _REASON,
        "pages": pages,
        "pages_n": len(pages),
        "snapshot_id": sheets["sha256"][:16],
        "pdf_sha256": sheets["sha256"],
        "pdf": str(sheets["pdf"]),
    }


def copy_pdf(dest: str) -> dict[str, Any]:
    sheets = ensure_sheets()
    if not sheets.get("ok"):
        return {"ok": False, "reason": sheets.get("reason"), "approved": False}
    target = Path(dest)
    if target.suffix.lower() != ".pdf":
        target = target.with_suffix(".pdf")
    target.parent.mkdir(parents=True, exist_ok=True)
    shutil.copyfile(sheets["pdf"], target)
    same = _sha(target) == sheets["sha256"]
    return {
        "ok": same,
        "path": str(target),
        "pdf_sha256": sheets["sha256"],
        "diagnostic": True,
        "approved": False,
        "certified": False,
        "reason": _REASON if same else "copia_diversa",
    }
