"""PDF diagnostico di un job esplicito. Non legge il pilota e non tocca CURRENT."""
from __future__ import annotations

import hashlib
import json
import subprocess
import sys
from pathlib import Path
from typing import Any

from studio.services.oracle_24_render import GARAMOND, NOTO

ROOT = Path(__file__).resolve().parents[2]
JOB = ROOT / "Esperimenti" / "tg_scale_01"
GENERAL = ROOT / "Esperimenti" / "active_diagnostic.json"
RENDER = (
    ROOT / "Esperimenti" / "alias_b001_01" / "prova_positiva" / "replay" / "render_diagnostic.py"
)
FOOTER = "Prova diagnostica TG-SCALE-01, non versione ufficiale."


def _stored(value: str) -> Path:
    path = Path(value)
    if path.is_absolute():
        return path
    return ROOT / path


def _pointer() -> Path:
    if GENERAL.is_file():
        return GENERAL
    return JOB / "active_job.json"


def has_active() -> bool:
    path = _pointer()
    if not path.is_file():
        return False
    data = json.loads(path.read_text(encoding="utf-8"))
    return _stored(str(data.get("pdf") or "")).is_file()


def _sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def render(
    folder: Path, families: list[dict[str, Any]], cover: str, gesture: str,
    pdf_name: str = "Oracolo_TG_SCALE_01_DIAGNOSTICO.pdf",
    title: str = "L’Oracolo delle tracce — TG-SCALE-01 · DIAGNOSTICO",
) -> dict[str, Any]:
    folder.mkdir(parents=True, exist_ok=True)
    families_path = folder / "families.json"
    families_path.write_text(json.dumps(families, ensure_ascii=False), encoding="utf-8")
    out = folder / pdf_name
    cmd = [
        sys.executable, "-X", "utf8", str(RENDER),
        "--families", str(families_path),
        "--out", str(out),
        "--garamond", str(GARAMOND),
        "--noto", str(NOTO),
        "--seed", "16012026",
        "--title", title,
        "--cover", cover,
        "--gesture", gesture,
    ]
    done = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if done.returncode != 0 or not out.is_file():
        detail = (done.stderr or done.stdout or "")[-500:]
        return {"ok": False, "reason": "renderer_diagnostico", "detail": detail}
    return {"ok": True, "pdf": out, "manifest": folder / "page_manifest.json", "families": families_path}


def _sheets(pdf: Path, folder: Path) -> dict[str, Any]:
    digest = _sha(pdf)
    stamp = folder / "sheets_stamp.txt"
    images = folder / "sheets"
    images.mkdir(parents=True, exist_ok=True)
    ready = stamp.is_file() and stamp.read_text(encoding="utf-8").strip() == digest
    paths = [images / f"page_{index:03d}.png" for index in range(1, 101)]
    if not (ready and all(path.is_file() for path in paths)):
        import fitz
        doc = fitz.open(pdf)
        if doc.page_count != 100:
            return {"ok": False, "reason": "pdf_non_da_100_pagine", "pages": doc.page_count}
        for index, page in enumerate(doc):
            page.get_pixmap(dpi=110, alpha=False).save(paths[index])
        doc.close()
        stamp.write_text(digest, encoding="utf-8")
    return {"ok": True, "paths": paths, "sha256": digest}


def publish(folder: Path, snapshot: dict[str, Any], pdf_name: str = "Oracolo_TG_SCALE_01_DIAGNOSTICO.pdf") -> None:
    pdf = folder / pdf_name
    payload = {
        "pdf": pdf.relative_to(ROOT).as_posix(),
        "snapshot": (folder / "snapshot.json").relative_to(ROOT).as_posix(),
        "folder": folder.relative_to(ROOT).as_posix(),
        "snapshot_id": snapshot["snapshot_id"],
    }
    for key in ("rules_version", "input_sha256", "pdf_sha256"):
        if snapshot.get(key):
            payload[key] = snapshot[key]
    schemas = {
        "tracegen_tg_scale_02_snapshot_v1",
        "tracegen_tg_scale_03_snapshot_v1",
        "tracegen_tg_scale_04_snapshot_v1",
        "tracegen_tg_scale_05_snapshot_v1",
        "tracegen_tg_scale_06_snapshot_v1",
        "tracegen_tg_scale_07_snapshot_v1",
        "tracegen_tg_scale_08_snapshot_v1",
        "tracegen_tg_scale_10_snapshot_v1",
        "tracegen_tg_scale_11_snapshot_v1",
        "tracegen_tg_scale_12_snapshot_v1",
        "tracegen_tg_scale_13_snapshot_v1",
        "tracegen_tg_scale_14_snapshot_v1",
        "tracegen_tg_scale_15_snapshot_v1",
        "tracegen_tg_scale_16_snapshot_v1",
        "tracegen_tg_scale_17_snapshot_v1",
        "tracegen_tg_scale_18_snapshot_v1",
        "tracegen_tg_scale_19_snapshot_v1",
        "tracegen_tg_scale_20_snapshot_v1",
        "tracegen_tg_scale_21_snapshot_v1",
        "tracegen_tg_scale_22_snapshot_v1",
    }
    target = GENERAL if snapshot.get("schema") in schemas else JOB / "active_job.json"
    target.write_text(json.dumps(payload, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def active_payload() -> dict[str, Any] | None:
    if not has_active():
        return None
    data = json.loads(_pointer().read_text(encoding="utf-8"))
    pdf = _stored(str(data["pdf"]))
    folder = _stored(str(data["folder"]))
    snapshot = {}
    snapshot_path = _stored(str(data.get("snapshot") or ""))
    if snapshot_path.is_file():
        snapshot = json.loads(snapshot_path.read_text(encoding="utf-8"))
    from studio.services.scale_job_check import check_link
    verdict = check_link(snapshot, _sha(pdf), data)
    if not verdict["ok"]:
        return {
            "ok": False,
            "present": True,
            "diagnostic": True,
            "production_allowed": False,
            "current": False,
            "reason": verdict["reasons"][0],
            "reasons": verdict["reasons"],
        }
    sheets = _sheets(pdf, folder)
    if not sheets.get("ok"):
        return {**sheets, "diagnostic": True, "production_allowed": False, "current": False}
    pages = [{"n": index, "image": path.as_uri()} for index, path in enumerate(sheets["paths"], 1)]
    return {
        "ok": True,
        "present": True,
        "mode": snapshot.get("mode") or "TG_SCALE_01_DIAGNOSTICO",
        "diagnostic": True,
        "approved": False,
        "certified": False,
        "current": False,
        "touches_current": False,
        "production_allowed": False,
        "label": "PROVA_DIAGNOSTICA",
        "footer": snapshot.get("footer") or FOOTER,
        "reason": snapshot.get("footer") or FOOTER,
        "measures": snapshot.get("measures") or "Misure: non misurato",
        "pages": pages,
        "pages_n": len(pages),
        "snapshot_id": data.get("snapshot_id"),
        "pdf_sha256": sheets["sha256"],
        "pdf": str(pdf),
    }


def export_active(path: str) -> dict[str, Any]:
    book = active_payload()
    if not book or not book.get("ok"):
        return book or {"ok": False, "reason": "job_assente"}
    target = Path(path)
    if target.suffix.lower() != ".pdf":
        target = target.with_suffix(".pdf")
    target.parent.mkdir(parents=True, exist_ok=True)
    target.write_bytes(Path(book["pdf"]).read_bytes())
    digest = _sha(target)
    return {
        "ok": digest == book["pdf_sha256"],
        "path": str(target),
        "pdf_sha256": digest,
        "snapshot_id": book.get("snapshot_id"),
        "diagnostic": True,
        "approved": False,
        "current": False,
        "production_allowed": False,
    }
