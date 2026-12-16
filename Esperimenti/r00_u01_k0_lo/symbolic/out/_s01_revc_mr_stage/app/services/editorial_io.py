"""Import/export annotazioni editoriali (scala S0-S3/UNKNOWN)."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from app.adapters.paths import LAB

OUT = LAB / "symbolic" / "out"
EDITORIAL_SCALE = {"S0", "S1", "S2", "S3", "UNKNOWN"}


def load_editorial(path: Path | None = None) -> list[dict]:
    ep = path or (OUT / "TRACES_81_EDITORIAL.jsonl")
    rows = []
    if not ep.exists():
        return rows
    for line in ep.read_text(encoding="utf-8").splitlines():
        if line.strip():
            rows.append(json.loads(line))
    return rows


def save_editorial(rows: list[dict], path: Path | None = None) -> Path:
    ep = path or (OUT / "TRACES_81_EDITORIAL.jsonl")
    ep.write_text(
        "\n".join(json.dumps(r, ensure_ascii=False) for r in rows) + "\n",
        encoding="utf-8",
    )
    return ep


def validate_editorial_row(row: dict, known_ids: set[str], known_surfaces: set[str]) -> str | None:
    if not isinstance(row, dict):
        return "not_object"
    tid = row.get("trace_id")
    surf = row.get("surface")
    if not tid or not isinstance(tid, str):
        return "missing_trace_id"
    if not surf or not isinstance(surf, str):
        return "missing_surface"
    if known_ids and tid not in known_ids:
        return "unknown_trace_id"
    if known_surfaces and surf not in known_surfaces:
        return "surface_not_in_canon"
    if "S_human" in row and row.get("S_human") not in EDITORIAL_SCALE:
        return "invalid_S_human_scale"
    if "S_ai_assisted" in row and row.get("S_ai_assisted") is not None:
        if row.get("S_ai_assisted") not in EDITORIAL_SCALE:
            return "invalid_S_ai_assisted_scale"
    if "provenance" in row and row.get("provenance") is not None:
        if not isinstance(row.get("provenance"), str):
            return "invalid_provenance_type"
    for key in ("notes", "editorial_tags"):
        if key in row and row[key] is not None and not isinstance(row[key], (str, list)):
            return f"invalid_{key}_type"
    return None


def merge_editorial(
    incoming: list[dict],
    existing: list[dict] | None = None,
    *,
    target_path: Path | None = None,
) -> dict[str, Any]:
    base = existing if existing is not None else load_editorial(target_path)
    by_id = {str(r.get("trace_id")): dict(r) for r in base if r.get("trace_id")}
    known_ids = set(by_id)
    known_surfaces = {str(r.get("surface")) for r in base if r.get("surface")}
    accepted = 0
    rejected = []
    for row in incoming:
        err = validate_editorial_row(row, known_ids, known_surfaces)
        if err:
            rejected.append({"row": row, "reason": err})
            continue
        tid = str(row["trace_id"])
        cur = by_id.get(tid)
        if cur is None:
            rejected.append({"row": row, "reason": "unknown_trace_id"})
            continue
        # valida superficie PRIMA di mutare il record
        if row.get("surface") != cur.get("surface"):
            rejected.append({"row": row, "reason": "surface_mismatch_canon"})
            continue
        updated = dict(cur)
        for key in ("S_human", "S_ai_assisted", "notes", "editorial_tags", "provenance"):
            if key in row:
                updated[key] = row[key]
        by_id[tid] = updated
        accepted += 1
    merged = list(by_id.values())
    order = [str(r.get("trace_id")) for r in base]
    if order:
        pos = {t: i for i, t in enumerate(order)}
        merged.sort(key=lambda r: pos.get(str(r.get("trace_id")), 10**9))
    path = save_editorial(merged, target_path)
    return {
        "path": str(path),
        "accepted": accepted,
        "rejected_n": len(rejected),
        "rejected": rejected[:20],
        "preserved_previous": True,
    }
