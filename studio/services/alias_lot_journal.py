"""Giornale di piu' lotti, solo su copie. Non tocca il progetto vivo."""
from __future__ import annotations

import hashlib
from pathlib import Path
from typing import Any

LIVE = Path(__file__).resolve().parents[1] / "data"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def live_blocked(data_dir: Path | None) -> bool:
    if data_dir is None:
        return False
    return data_dir.resolve() == LIVE.resolve()


def _journal(proj: dict[str, Any]) -> list[dict[str, Any]]:
    found = proj.get("alias_staging_journal")
    if found is None:
        proj["alias_staging_journal"] = []
        return proj["alias_staging_journal"]
    if not isinstance(found, list):
        raise ValueError("journal_corrupt")
    return found


def import_rows(
    proj: dict[str, Any],
    lot_id: str,
    rows: list[dict[str, Any]],
    source_sha256: str,
    data_dir: Path | None = None,
    blacklist: set[str] | None = None,
) -> dict[str, Any]:
    """Aggiunge un lotto. Un secondo lotto non cancella il giornale del primo."""
    if live_blocked(data_dir):
        return {"ok": False, "reason": "progetto_vivo_protetto", "saved": False}
    if not lot_id or not rows or not source_sha256:
        return {"ok": False, "reason": "invalid_input", "saved": False}
    blocked = blacklist or set()
    phrases = [row for row in proj.get("phrases") or [] if isinstance(row, dict)]
    by_id = {str(row.get("id")): row for row in phrases}
    journal = _journal(proj)
    ids = [str(row["id"]) for row in rows]
    if len(set(ids)) != len(ids):
        return {"ok": False, "reason": "conflitto_id", "saved": False}
    for entry in journal:
        if entry.get("lot_id") != lot_id or entry.get("undone") or entry.get("aborted"):
            continue
        if entry.get("source_sha256") == source_sha256 and entry.get("ids") == ids:
            return {"ok": True, "idempotent": True, "saved": False, "journal_n": len(journal)}
        return {"ok": False, "reason": "conflitto_versione", "saved": False}
    for row in rows:
        if row.get("locked") is True or str(row["id"]) in blocked:
            return {"ok": False, "reason": "lock_o_blacklist", "saved": False}
        prev = by_id.get(str(row["id"]))
        if prev is not None:
            return {"ok": False, "reason": "conflitto_id", "saved": False}
    made = []
    kept = (
        "intent", "concept_id", "origin_family_id", "provenance", "rights_state",
        "parts", "alternative_cuts", "contract_id", "review_state",
    )
    for row in rows:
        if str(row["id"]) in by_id:
            continue
        record = {
            "id": str(row["id"]),
            "source_id": str(row.get("source_id") or row["id"]),
            "text": str(row["text"]),
            "text_sha256": _sha(str(row["text"])),
            "staging_lot": lot_id,
            "lot_sha256": source_sha256,
            "status": "candidato",
            "profile_state": "da_profilare",
            "productive": False,
            "human_approved": False,
            "locked": False,
            "production_allowed": False,
        }
        for key in kept:
            if key in row:
                record[key] = row[key]
        made.append(record)
    journal.append({
        "lot_id": lot_id,
        "ids": ids,
        "source_sha256": source_sha256,
        "version": len(journal) + 1,
        "previous_snapshot_id": proj.get("snapshot_id"),
        "undone": False,
        "aborted": False,
    })
    phrases.extend(made)
    proj["phrases"] = phrases
    proj["snapshot_id"] = None
    pipe = proj.setdefault("pipeline", {})
    for key in ("P3", "P4", "P5", "P6"):
        pipe[key] = "stale"
    return {"ok": True, "idempotent": False, "saved": True, "inserted": len(made), "journal_n": len(journal)}


def undo(proj: dict[str, Any], lot_id: str, data_dir: Path | None = None) -> dict[str, Any]:
    """Toglie solo quel lotto. Non rimette uno snapshot vecchio. Gli altri lotti restano."""
    if live_blocked(data_dir):
        return {"ok": False, "reason": "progetto_vivo_protetto"}
    journal = _journal(proj)
    entry = None
    for item in journal:
        if item.get("lot_id") == lot_id and not item.get("undone") and not item.get("aborted"):
            entry = item
    if entry is None:
        return {"ok": False, "reason": "niente_da_annullare"}
    ids = set(entry["ids"])
    rows = [
        row for row in proj.get("phrases") or []
        if row.get("id") in ids and row.get("staging_lot") == lot_id
    ]
    foreign = [
        row for row in proj.get("phrases") or []
        if row.get("id") in ids and row.get("staging_lot") != lot_id
    ]
    if foreign or {row.get("id") for row in rows} != ids:
        return {"ok": False, "reason": "undo_conflict"}
    for row in rows:
        if (row.get("locked") is True or row.get("human_approved") is True
                or row.get("text_sha256") != _sha(str(row.get("text") or ""))
                or row.get("production_allowed") is True):
            return {"ok": False, "reason": "undo_conflict"}
    proj["phrases"] = [
        row for row in proj["phrases"]
        if not (row.get("id") in ids and row.get("staging_lot") == lot_id)
    ]
    entry["undone"] = True
    proj["snapshot_id"] = None
    return {"ok": True, "removed": len(ids), "restored_snapshot": False, "snapshot_id": None}


def recover(proj: dict[str, Any]) -> dict[str, Any]:
    """Un lotto scritto nel giornale ma assente dalle frasi non cancella gli altri."""
    journal = _journal(proj)
    present = {str(row.get("id")) for row in proj.get("phrases") or []}
    aborted = 0
    for entry in journal:
        if entry.get("undone") or entry.get("aborted"):
            continue
        if not set(entry.get("ids") or []).issubset(present):
            entry["aborted"] = True
            aborted += 1
    return {"ok": True, "aborted": aborted, "phrases": len(proj.get("phrases") or [])}
