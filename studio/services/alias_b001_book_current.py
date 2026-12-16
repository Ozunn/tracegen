"""Anteprima, esportazione e snapshot dello stesso PDF diagnostico.

Un file vecchio, anche con impronta integra, non basta se i giudizi sono cambiati.
Il renderer ufficiale rifiuta le porte vuote: qui si usa il renderer diagnostico
gia' collegato, senza riempitivi e senza cambiarne la geometria.
"""
from __future__ import annotations

import hashlib
import json
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path
from typing import Any

from studio.services.alias_b001_diagnostic import judgments
from studio.services.alias_b001_diagnostic_book import (
    EVIDENCE,
    pdf_path,
    payload,
    verify_pdf,
    write_outputs,
)
from studio.services.alias_b001_quality_layers import freeze_baseline
from studio.services.oracle_24_render import GARAMOND, NOTO

_ROOT = Path(__file__).resolve().parents[2]
_RENDER = (
    _ROOT / "Esperimenti" / "alias_b001_01" / "prova_positiva" / "replay" / "render_diagnostic.py"
)
_STAMP = EVIDENCE / "judgment_stamp.txt"
_SNAP = EVIDENCE / "snapshot_diagnostico.json"


def judgment_key(rows: list[dict[str, Any]] | None = None) -> str:
    found = rows if rows is not None else judgments()
    slim = [
        {
            "porta": row["porta"],
            "coordinate": list(row["coordinate"]),
            "formal": row.get("formal"),
            "unknown": list(row.get("unknown") or []),
            "reasons": list(row.get("reasons") or []),
        }
        for row in found
    ]
    raw = json.dumps(slim, ensure_ascii=False, sort_keys=True)
    return hashlib.sha256(raw.encode("utf-8")).hexdigest()


def _families_for_renderer() -> list[dict[str, Any]]:
    from studio.services.alias_b001_diagnostic import pilot

    return [{"letter": row["letter"], "banks": row["banks"]} for row in pilot()["families"]]


def _render(folder: Path) -> dict[str, Any]:
    folder.mkdir(parents=True, exist_ok=True)
    families = folder / "families.json"
    families.write_text(json.dumps(_families_for_renderer(), ensure_ascii=False), encoding="utf-8")
    out = folder / "Oracolo_B001_01_DIAGNOSTICO.pdf"
    cmd = [
        sys.executable, "-X", "utf8", str(_RENDER),
        "--families", str(families),
        "--out", str(out),
        "--garamond", str(GARAMOND),
        "--noto", str(NOTO),
        "--seed", "121526",
    ]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode != 0 or not out.is_file():
        return {"ok": False, "reason": "renderer_diagnostico", "detail": (done.stderr or done.stdout)[-400:]}
    return {"ok": True, "pdf": out, "manifest": folder / "page_manifest.json"}


def _stamp_matches(key: str) -> bool:
    if not _STAMP.is_file() or not pdf_path().is_file() or not _SNAP.is_file():
        return False
    if _STAMP.read_text(encoding="utf-8").strip() != key:
        return False
    snap = json.loads(_SNAP.read_text(encoding="utf-8"))
    return snap.get("judgment_key") == key and snap.get("pdf_sha256")


def _remember(key: str, digest: str) -> None:
    snap = json.loads(_SNAP.read_text(encoding="utf-8"))
    snap["judgment_key"] = key
    snap["pdf_sha256"] = digest
    snap["decisioni_umane"] = "mancanti"
    snap["book_closed"] = False
    snap["certified"] = False
    snap["production_allowed"] = False
    snap["copiato"] = False
    _SNAP.write_text(json.dumps(snap, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    _STAMP.write_text(key + "\n", encoding="utf-8")


def ensure() -> dict[str, Any]:
    """Rigenera solo se i giudizi non sono quelli del file gia' in anteprima."""
    freeze_baseline()
    key = judgment_key()
    if _stamp_matches(key):
        book = payload()
        book["judgment_key"] = key
        book["stale_rejected"] = False
        return book
    with tempfile.TemporaryDirectory(prefix="b001pdf_") as raw:
        rendered = _render(Path(raw))
        if not rendered.get("ok"):
            return {**rendered, "approved": False, "production_allowed": False, "current": False}
        checked = verify_pdf(rendered["pdf"], rendered["manifest"])
        if not checked.get("ok"):
            return {
                "ok": False,
                "reason": "verifica_pdf",
                "blocco": checked.get("blocco"),
                "approved": False,
                "production_allowed": False,
                "current": False,
            }
        EVIDENCE.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(rendered["pdf"], pdf_path())
        shutil.copyfile(rendered["manifest"], EVIDENCE / "page_manifest.json")
    written = write_outputs()
    if not written.get("ok"):
        return {**written, "approved": False, "production_allowed": False, "current": False}
    digest = hashlib.sha256(pdf_path().read_bytes()).hexdigest()
    _remember(key, digest)
    book = payload()
    book["judgment_key"] = key
    book["stale_rejected"] = True
    book["pdf_sha256"] = digest
    book["snapshot_id"] = written["snapshot_id"]
    return book


def export_current(path: str) -> dict[str, Any]:
    """Scrive gli stessi byte dell'anteprima. Non legge un'altra sorgente."""
    book = ensure()
    if not book.get("ok"):
        return book
    target = Path(path)
    if target.suffix.lower() != ".pdf":
        target = target.with_suffix(".pdf")
    target.parent.mkdir(parents=True, exist_ok=True)
    data = Path(book["pdf"]).read_bytes()
    target.write_bytes(data)
    digest = hashlib.sha256(target.read_bytes()).hexdigest()
    same = digest == book.get("pdf_sha256")
    return {
        "ok": same,
        "path": str(target),
        "pdf_sha256": digest,
        "snapshot_id": book.get("snapshot_id"),
        "judgment_key": book.get("judgment_key"),
        "diagnostic": True,
        "approved": False,
        "certified": False,
        "current": False,
        "production_allowed": False,
        "copied_from_other_source": False,
        "reason": book.get("reason") or book.get("footer"),
    }
