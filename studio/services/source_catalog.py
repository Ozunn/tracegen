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


def list_sources() -> dict[str, Any]:
    if not _CATALOG.is_file():
        return {"ok": False, "reason": "catalog_missing", "rows": []}
    data = json.loads(_CATALOG.read_text(encoding="utf-8"))
    rows: list[dict[str, Any]] = []
    for s in data.get("sources") or []:
        path = _resolve(str(s.get("path") or ""))
        rows.append(
            {
                "id": s.get("id"),
                "title": s.get("title") or s.get("id"),
                "description": s.get("description") or "",
                "rights": s.get("rights") or "",
                "validated": bool(s.get("validated")),
                "provenance": s.get("provenance") or "",
                "source_url": s.get("source_url") or "",
                "split_sentences": bool(s.get("split_sentences")),
                "path": str(path),
                "exists": path.is_file(),
                "bytes": path.stat().st_size if path.is_file() else 0,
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
