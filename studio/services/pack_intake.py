"""Lettura del pacchetto e importazione solo su una copia. Il vivo non si tocca."""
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
LOT = "pack_001"


def load_pack(path: Path) -> dict[str, Any]:
    raw = zipfile.ZipFile(path).read("TRACEGEN_PACK_001_1000.json")
    digest = hashlib.sha256(raw).hexdigest()
    envelope = json.loads(raw.decode("utf-8"))
    if envelope.get("schema") != "tracegen_pack_contract_v1":
        raise ValueError("schema")
    if "candidates" not in envelope:
        raise ValueError("envelope_senza_candidates")
    return {"sha256": digest, "envelope": envelope, "rows": list(envelope["candidates"])}


def _problems(row: dict[str, Any]) -> list[str]:
    found = []
    parts = row.get("parts")
    text = str(row.get("text") or "")
    words = _WORD.findall(text)
    if not isinstance(parts, list) or len(parts) != 3 or " ".join(str(part) for part in parts) != text:
        found.append("taglio")
    elif any(not str(part).strip() or not (1 <= len(_WORD.findall(str(part))) <= 8) for part in parts):
        found.append("taglio")
    if not (5 <= len(words) <= 18):
        found.append("lunghezza")
    if row.get("intent") not in {"RIFLESSIONE", "CONSIGLIO"}:
        found.append("intento")
    if row.get("contract_id") != "NP_V_OBJ":
        found.append("contratto")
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


def stage(folder: Path, rows: list[dict[str, Any]], source_sha: str, blacklist: set[str] | None = None) -> dict[str, Any]:
    """Scrive una copia, la rilegge, e prova di nuovo importazione, conflitto, undo e recupero."""
    if journal.live_blocked(folder):
        return {"ok": False, "reason": "progetto_vivo_protetto"}
    folder.mkdir(parents=True, exist_ok=True)
    path = folder / "project.json"
    proj = {"phrases": [], "snapshot_id": "vecchio", "pipeline": {}}
    payload = [{"id": row["id"], "text": row["text"], "locked": False} for row in rows]
    first = journal.import_rows(proj, LOT, payload, source_sha, data_dir=folder, blacklist=blacklist)
    path.write_text(json.dumps(proj, ensure_ascii=False), encoding="utf-8")
    reloaded = json.loads(path.read_text(encoding="utf-8"))
    again = journal.import_rows(reloaded, LOT, payload, source_sha, data_dir=folder)
    proof = json.loads(json.dumps(reloaded))
    clash = journal.import_rows(proof, LOT, payload, "altro-sha", data_dir=folder)
    undone = journal.undo(proof, LOT, data_dir=folder)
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
