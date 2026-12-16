"""Catalogo sorgenti validate per la Libreria (P1)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from studio.services import phrase_library as PL
from studio.services.project_store import load_project

ROOT = Path(__file__).resolve().parents[2]
_CATALOG = ROOT / "studio" / "data" / "sources" / "catalog.json"


def _resolve(rel: str) -> Path:
    p = Path(rel)
    if p.is_file():
        return p
    return ROOT / rel


def _phrase_count_for_source(source_id: str, path: Path, phrases: list[Any]) -> int:
    """Conta frasi in Libreria collegate a questa sorgente (per UI)."""
    sid = (source_id or "").strip()
    name = path.name if path else ""
    stem = path.stem if path else ""
    n = 0
    for p in phrases:
        if not isinstance(p, dict):
            continue
        src = str(p.get("source") or "")
        sp = str(p.get("source_path") or "")
        if sid and (sid in src or sid in sp):
            n += 1
            continue
        if name and (src.endswith(name) or name in sp or src == name):
            n += 1
            continue
        if stem and stem in src:
            n += 1
    return n


def list_sources() -> dict[str, Any]:
    if not _CATALOG.is_file():
        return {"ok": False, "reason": "catalog_missing", "rows": []}
    data = json.loads(_CATALOG.read_text(encoding="utf-8"))
    phrases = load_project().get("phrases") or []
    rows: list[dict[str, Any]] = []
    for s in data.get("sources") or []:
        path = _resolve(str(s.get("path") or ""))
        sid = str(s.get("id") or "")
        rows.append(
            {
                "id": sid,
                "title": s.get("title") or sid,
                "description": s.get("description") or "",
                "rights": s.get("rights") or "",
                "validated": bool(s.get("validated")),
                "provenance": s.get("provenance") or "",
                "source_url": s.get("source_url") or "",
                "split_sentences": bool(s.get("split_sentences")),
                "kind": s.get("kind") or "",
                "txt": s.get("txt") or "",
                "path": str(path),
                "exists": path.is_file(),
                "bytes": path.stat().st_size if path.is_file() else 0,
                "in_library": _phrase_count_for_source(sid, path, phrases),
            }
        )
    return {"ok": True, "rows": rows, "catalog": str(_CATALOG)}


def import_source(source_id: str) -> dict[str, Any]:
    catalog = list_sources()
    row = next((r for r in catalog.get("rows") or [] if r.get("id") == source_id), None)
    if not row:
        return {"ok": False, "reason": "unknown_source", "id": source_id}
    if not row.get("exists"):
        return {"ok": False, "reason": "source_file_missing", "path": row.get("path")}
    if row.get("kind") == "symbol_pack":
        from studio.services import pack_console as PK

        return PK.ingest(str(row["id"]))
    r = PL.import_paths(
        [str(row["path"])],
        rights=str(row.get("rights") or "catalog"),
        provenance=str(row.get("provenance") or ""),
        source_url=str(row.get("source_url") or ""),
        split_sentences=bool(row.get("split_sentences")),
    )
    r["source_id"] = source_id
    r["title"] = row.get("title")
    return r


def import_all_validated() -> dict[str, Any]:
    catalog = list_sources()
    total_added = 0
    details: list[dict[str, Any]] = []
    for row in catalog.get("rows") or []:
        if not row.get("validated") or not row.get("exists"):
            continue
        r = PL.import_paths(
            [str(row["path"])],
            rights=str(row.get("rights") or "catalog"),
            provenance=str(row.get("provenance") or ""),
            source_url=str(row.get("source_url") or ""),
            split_sentences=bool(row.get("split_sentences")),
        )
        total_added += int(r.get("added") or 0)
        details.append({"id": row["id"], "added": r.get("added"), "total": r.get("total")})
    proj = load_project()
    return {
        "ok": True,
        "added": total_added,
        "total": len(proj.get("phrases") or []),
        "details": details,
    }


def ensure_seeded_if_empty() -> dict[str, Any]:
    proj = load_project()
    if proj.get("phrases"):
        return {"ok": True, "seeded": False, "total": len(proj["phrases"])}
    return {**import_all_validated(), "seeded": True}


def remove_source_from_library(source_id: str) -> dict[str, Any]:
    """Rimuove dalla Libreria le frasi di una sorgente catalogo (non cancella il file)."""
    catalog = list_sources()
    row = next((r for r in catalog.get("rows") or [] if r.get("id") == source_id), None)
    if not row:
        return {"ok": False, "reason": "unknown_source", "id": source_id}
    if row.get("kind") == "symbol_pack":
        from studio.services import pack_console as PK

        return PK.remove(str(source_id))
    path = Path(str(row.get("path") or ""))
    sid = str(source_id or "")
    name = path.name
    stem = path.stem
    proj = load_project()
    kept: list[Any] = []
    removed = 0
    for p in proj.get("phrases") or []:
        if not isinstance(p, dict):
            continue
        src = str(p.get("source") or "")
        sp = str(p.get("source_path") or "")
        hit = bool(sid and (sid in src or sid in sp))
        hit = hit or bool(name and (src.endswith(name) or name in sp or src == name))
        hit = hit or bool(stem and stem in src)
        if hit:
            removed += 1
            continue
        kept.append(p)
    for i, p in enumerate(kept, 1):
        if isinstance(p, dict):
            p["n"] = i
    proj["phrases"] = kept
    from studio.services.project_store import save_project

    save_project(proj)
    return {
        "ok": True,
        "source_id": sid,
        "removed": removed,
        "total": len(kept),
        "title": row.get("title"),
    }
