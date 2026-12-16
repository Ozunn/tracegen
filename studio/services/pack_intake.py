"""Lettura di qualunque pack e importazione solo su una copia. Il vivo non si tocca."""
from __future__ import annotations

import hashlib
import json
import re
import zipfile
from collections import Counter
from pathlib import Path
from typing import Any

from studio.services import alias_lot_journal as journal

_WORD = re.compile(r"[0-9A-Za-zÀ-ÖØ-öø-ÿ']+")
SCHEMA = "tracegen_pack_contract_v1"


def _safe_json(archive: zipfile.ZipFile) -> list[tuple[str, bytes, dict[str, Any]]]:
    found = []
    for info in archive.infolist():
        name = info.filename.replace("\\", "/")
        if name.startswith("/") or ".." in name.split("/"):
            raise ValueError("archivio_non_sicuro")
        if not name.endswith(".json"):
            continue
        raw = archive.read(info.filename)
        try:
            data = json.loads(raw.decode("utf-8"))
        except (UnicodeDecodeError, json.JSONDecodeError):
            continue
        if isinstance(data, dict) and data.get("schema") == SCHEMA and "candidates" in data:
            found.append((name, raw, data))
    return found


def load_pack(path: Path) -> dict[str, Any]:
    """L'envelope si riconosce dallo schema, non dal nome del file."""
    with zipfile.ZipFile(path) as archive:
        found = _safe_json(archive)
    if len(found) != 1:
        raise ValueError("envelope_ambiguo" if len(found) > 1 else "schema")
    name, raw, envelope = found[0]
    lot_id = str(envelope.get("pack_id") or "").strip()
    if not lot_id:
        raise ValueError("lotto_assente")
    return {
        "sha256": hashlib.sha256(raw).hexdigest(),
        "json_name": name,
        "lot_id": lot_id,
        "envelope": envelope,
        "rows": list(envelope["candidates"]),
    }


def _problems(row: dict[str, Any]) -> list[str]:
    """Un contratto nuovo resta candidato. Non è un rifiuto e non è una promozione."""
    found = []
    parts = row.get("parts")
    text = str(row.get("text") or "")
    if isinstance(parts, list) and parts and " ".join(str(part) for part in parts) != text:
        found.append("taglio_primario_non_ricompone")
    if row.get("intent") not in {"RIFLESSIONE", "CONSIGLIO"}:
        found.append("intento")
    if row.get("rights_state") != "DECLARED_NOT_VERIFIED" or row.get("human_approved") is True:
        found.append("diritti")
    if row.get("production_allowed") is True:
        found.append("promozione")
    return found


def classify(rows: list[dict[str, Any]], known_texts: set[str], blacklist: set[str]) -> dict[str, Any]:
    seen: set[str] = set()
    hits: Counter[str] = Counter()
    clean = []
    rejected: dict[str, int] = {}
    for row in rows:
        reasons = _problems(row)
        ident = str(row.get("id") or "")
        if not ident or ident in seen:
            reasons.append("id")
        seen.add(ident)
        folded = " ".join(str(row.get("text") or "").casefold().split())
        if folded in known_texts:
            reasons.append("duplicato_locale")
        tokens = {token.casefold() for token in _WORD.findall(str(row.get("text") or ""))}
        observed = tokens & blacklist
        if observed:
            for token in observed:
                hits[token] += 1
        if reasons:
            for reason in reasons:
                rejected[reason] = rejected.get(reason, 0) + 1
            continue
        clean.append(row)
    return {"accepted": clean, "rejected": rejected, "read": len(rows), "blacklist_observed": hits}


def import_onto(
    proj: dict[str, Any],
    rows: list[dict[str, Any]],
    lot_id: str,
    source_sha: str,
    folder: Path,
    blacklist: set[str] | None = None,
) -> dict[str, Any]:
    """Aggiunge un lotto a una copia già esistente. Non crea un progetto vuoto."""
    if journal.live_blocked(folder):
        return {"ok": False, "reason": "progetto_vivo_protetto"}
    payload = []
    for row in rows:
        item = dict(row)
        item["locked"] = False
        item["human_approved"] = False
        item["production_allowed"] = False
        payload.append(item)
    return journal.import_rows(proj, lot_id, payload, source_sha, data_dir=folder, blacklist=blacklist)


def stage(folder: Path, rows: list[dict[str, Any]], source_sha: str, blacklist: set[str] | None = None, lot_id: str = "lotto_isolato") -> dict[str, Any]:
    """Scrive una copia, la rilegge, e prova di nuovo importazione, conflitto, undo e recupero."""
    if journal.live_blocked(folder):
        return {"ok": False, "reason": "progetto_vivo_protetto"}
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "project.json"
    proj = {"phrases": [], "snapshot_id": "vecchio", "pipeline": {}}
    payload = [{"id": row["id"], "text": row["text"], "locked": False} for row in rows]
    first = journal.import_rows(proj, lot_id, payload, source_sha, data_dir=folder, blacklist=blacklist)
    path.write_text(json.dumps(proj, ensure_ascii=False), encoding="utf-8")
    reloaded = json.loads(path.read_text(encoding="utf-8"))
    again = journal.import_rows(reloaded, lot_id, payload, source_sha, data_dir=folder)
    proof = json.loads(json.dumps(reloaded))
    clash = journal.import_rows(proof, lot_id, payload, "altro-sha", data_dir=folder)
    undone = journal.undo(proof, lot_id, data_dir=folder)
    proof["alias_staging_journal"].append({
        "lot_id": "lotto_fantasma", "ids": ["manca"], "source_sha256": "x",
        "version": 9, "undone": False, "aborted": False,
    })
    recovered = journal.recover(proof)
    path.write_text(json.dumps(reloaded, ensure_ascii=False), encoding="utf-8")
    persisted = json.loads(path.read_text(encoding="utf-8"))
    return {
        "ok": first.get("ok") is True and again.get("idempotent") is True and clash.get("reason") == "conflitto_versione",
        "inserted": first.get("inserted"),
        "reimport": again.get("idempotent"),
        "conflict": clash.get("reason"),
        "undo_removed": undone.get("removed"),
        "undo_kept_snapshot": undone.get("restored_snapshot"),
        "recovered_aborted": recovered.get("aborted"),
        "persisted_phrases": len(persisted.get("phrases") or []),
        "ids_before_undo": len(reloaded.get("phrases") or []),
        "live": False,
    }
