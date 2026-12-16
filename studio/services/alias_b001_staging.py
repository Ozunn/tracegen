"""Staging Alias B001.01. Non riscrive, non approva, non pubblica."""
from __future__ import annotations

import hashlib
import json
import unicodedata
from pathlib import Path
from typing import Any

from studio.services.library_phrase_view import invalidate_view_cache
from studio.services.alias_staging_guard import canon, read_index, source_errors
from studio.services.project_store import load_project, save_project

LOT = "alias_b001_01"
_SOURCE_INDEX_SHA = "1bc5e11063a8ea9de2d03533cab03bf089f3f8f07e48e5a09a9249a5c62019eb"
CANDIDATE = "candidato"
REVIEW = "revisione"
APPROVAL = "approvazione"
_BLOCKED = {"PENDING_REVIEW", "DEFER_CONTEXT", "EXCLUDED_THIS_WAVE"}
_ROOT = Path(__file__).resolve().parents[2]
_INCOMING = _ROOT / "Esperimenti" / "alias_b001_01" / "incoming"


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _canon(text: str) -> str:
    folded = unicodedata.normalize("NFC", text).casefold().replace("’", "'")
    return " ".join(folded.split())


def cut_recomposes(text: str, parts: list[str]) -> bool:
    if len(parts) != 3 or not all(part and part == part.strip() for part in parts):
        return False
    return " ".join(parts) == text


def alternative_cut(text: str, parts: list[str]) -> list[str] | None:
    if not cut_recomposes(text, parts):
        return None
    left = parts[0].split()
    mid = parts[1].split()
    if len(left) >= 2:
        alt = [" ".join(left[:-1]), left[-1] + " " + parts[1], parts[2]]
    elif len(mid) >= 2:
        alt = [parts[0] + " " + mid[0], " ".join(mid[1:]), parts[2]]
    else:
        return None
    if alt == list(parts) or not cut_recomposes(text, alt):
        return None
    return alt


def forced_invalid(parts: list[str]) -> list[str]:
    bad = list(parts)
    if bad:
        bad[-1] = bad[-1] + " #"
    return bad


def _rows(path: Path) -> list[dict[str, Any]]:
    found = []
    for line in path.read_text(encoding="utf-8").splitlines():
        if line.strip():
            found.append(json.loads(line))
    return found


def _phrase_id(external: str) -> str:
    return "alias_" + external


def _check(proposed: list[dict[str, Any]], decisions: list[dict[str, Any]]) -> dict[str, Any]:
    by_src = {row["source_id"]: row for row in decisions}
    if len(by_src) != len(decisions):
        return {"ok": False, "reason": "registro_duplicato"}
    blocked = [row["source_id"] for row in decisions if row.get("status") in _BLOCKED]
    errors = []
    seen = set()
    fragments: dict[str, list[list[Any]]] = {}
    for row in proposed:
        ident = str(row.get("id") or "")
        text = str(row.get("text") or "")
        parts = [str(part) for part in row.get("parts") or []]
        if ident in seen:
            errors.append(ident + ":id_doppio")
        seen.add(ident)
        if row.get("status") != "AI_PROPOSED" or row.get("human_approved") is not False:
            errors.append(ident + ":stato")
        if row.get("protected") is not False:
            errors.append(ident + ":protetto")
        if _sha(text) != row.get("text_sha256") or not cut_recomposes(text, parts):
            errors.append(ident + ":testo")
        if row.get("editorial_type") not in {"REFLECTION", "ADVICE"}:
            errors.append(ident + ":tipo")
        for source_id in row.get("source_ids") or []:
            decision = by_src.get(source_id)
            if not decision or decision.get("status") in _BLOCKED:
                errors.append(ident + ":registro_" + str(source_id))
            elif decision.get("status") != "REINTERPRETED" or decision.get("output_id") != ident:
                errors.append(ident + ":decisione")
        for link in row.get("sources") or []:
            if link.get("rights") != "ADMISSIBLE":
                errors.append(ident + ":diritti")
        for index, part in enumerate(parts, start=1):
            fragments.setdefault(_canon(part), []).append([ident, index])
    conflicts = {key: value for key, value in fragments.items() if len(value) > 1}
    if errors:
        return {"ok": False, "reason": "preflight", "errors": errors[:12]}
    return {
        "ok": True,
        "fragment_conflicts": conflicts,
        "blocked_sources": len(blocked),
        "registry_n": len(decisions),
    }


def _record(row: dict[str, Any], conflicts: dict[str, list[list[Any]]], source: Path) -> dict[str, Any]:
    ident = str(row["id"])
    text = str(row["text"])
    parts = [str(part) for part in row["parts"]]
    hits = [key for key, uses in conflicts.items() if any(use[0] == ident for use in uses)]
    link = (row.get("sources") or [{}])[0]
    return {
        "id": _phrase_id(ident),
        "text": text,
        "text_sha256": row["text_sha256"],
        "author": str(link.get("author") or ""),
        "source": LOT,
        "source_path": str(source.resolve()),
        "source_url": str(link.get("source_url") or ""),
        "provenance": LOT,
        "license": str(link.get("license") or ""),
        "rights": str(row.get("rights_status") or ""),
        "rights_verified": False,
        "preview_state": CANDIDATE,
        "human_approved": False,
        "productive": False,
        "locked": False,
        "staging_lot": LOT,
        "external_id": ident,
        "editorial_type": row.get("editorial_type"),
        "concept": row.get("concept") or "",
        "source_ids": list(row.get("source_ids") or []),
        "source_links": list(row.get("sources") or []),
        "parts_proposal": parts,
        "split_status": "PROPOSED_NOT_LMP_VERIFIED",
        "formal_status": "UNKNOWN",
        "semantic_status": "UNKNOWN",
        "fragment_conflict": hits[0] if hits else "",
        "screen": {
            "status": "STAGING_CANDIDATE",
            "ok_mechanical": False,
            "reasons": ["candidato_non_approvato"],
        },
        "status": CANDIDATE,
    }


def import_lot(incoming: Path | None = None) -> dict[str, Any]:
    folder = Path(incoming) if incoming else _INCOMING
    try:
        proposed = _rows(folder / "alias_output.jsonl")
        decisions = _rows(folder / "source_decisions.jsonl")
        frozen = read_index(folder / "source_index.json", _SOURCE_INDEX_SHA)
        errors = source_errors(proposed, decisions, frozen)
        if errors:
            return {"ok": False, "reason": "provenance_preflight", "errors": errors[:12]}
        checked = _check(proposed, decisions)
    except (OSError, ValueError, TypeError, KeyError) as exc:
        return {"ok": False, "reason": "invalid_input", "detail": str(exc)}
    if not checked.get("ok"):
        return checked
    proj = load_project()
    phrases = [row for row in proj.get("phrases") or [] if isinstance(row, dict)]
    by_id = {str(row.get("id")): row for row in phrases}
    text_index: dict[str, set[str]] = {}
    for existing in phrases:
        text_index.setdefault(canon(str(existing.get("text") or "")), set()).add(str(existing.get("id")))
    inserts: list[dict[str, Any]] = []
    unchanged: list[str] = []
    conflicts: list[str] = []
    for row in proposed:
        ident = str(row["id"])
        if text_index.get(canon(row["text"]), set()) - {_phrase_id(ident)}:
            conflicts.append(ident + ":duplicate_text_in_project")
            continue
        prev = by_id.get(_phrase_id(ident))
        if prev is None:
            inserts.append(row)
            continue
        if prev.get("text") == row["text"] and prev.get("text_sha256") == row["text_sha256"]:
            unchanged.append(ident)
        else:
            conflicts.append(ident)
    if conflicts:
        return {"ok": False, "reason": "conflitto", "conflicts": conflicts, "saved": False}
    before_n = len(phrases)
    snapshot = proj.get("snapshot_id")
    invalidated = False
    if inserts:
        pipe = proj.setdefault("pipeline", {})
        proj["alias_staging_undo"] = {
            "lot": LOT,
            "ids": [_phrase_id(str(row["id"])) for row in inserts],
            "snapshot_id": snapshot,
            "P4": pipe.get("P4"),
            "P5": pipe.get("P5"),
        }
        if snapshot:
            proj["snapshot_id"] = None
            if pipe.get("P4") not in (None, "empty"):
                pipe["P4"] = "stale"
            if pipe.get("P5") not in (None, "empty"):
                pipe["P5"] = "stale"
            invalidated = True
        start = before_n
        made = []
        for offset, row in enumerate(inserts, start=1):
            item = _record(row, checked["fragment_conflicts"], folder / "alias_output.jsonl")
            item["n"] = start + offset
            made.append(item)
        phrases.extend(made)
        proj["phrases"] = phrases
        proj["alias_staging"] = dict(proj.get("alias_staging") or {})
        proj["alias_staging"][LOT] = {
            "mode": "STAGING_ONLY",
            "production_allowed": False,
            "preview_state": CANDIDATE,
            "registry_path": str((folder / "source_decisions.jsonl").resolve()),
            "registry_n": checked["registry_n"],
            "registry_imported_as_alias": False,
            "blocked_sources": checked["blocked_sources"],
            "fragment_conflicts": checked["fragment_conflicts"],
            "source_jsonl_sha256": hashlib.sha256((folder / "alias_output.jsonl").read_bytes()).hexdigest(),
        }
        if proj.get("pipeline", {}).get("P1") == "empty":
            proj["pipeline"]["P1"] = "ready"
        save_project(proj)
        invalidate_view_cache()
    return {
        "ok": True,
        "before_n": before_n,
        "after_n": before_n + len(inserts),
        "inserted": len(inserts),
        "unchanged": len(unchanged),
        "conflicts": [],
        "fragment_conflicts": checked["fragment_conflicts"],
        "fragment_groups": len(checked["fragment_conflicts"]),
        "preview_state": CANDIDATE,
        "production_allowed": False,
        "registry_n": checked["registry_n"],
        "registry_imported_as_alias": False,
        "snapshot_invalidated": invalidated,
        "saved": bool(inserts),
    }


def undo_lot() -> dict[str, Any]:
    """Remove unchanged staging only; never reactivate a historical snapshot."""
    from copy import deepcopy

    proj = deepcopy(load_project())  # cache may return a live mutable object
    undo = proj.get("alias_staging_undo") or {}
    raw_ids = undo.get("ids")
    if undo.get("lot") != LOT or not isinstance(raw_ids, list) or not raw_ids:
        return {"ok": False, "reason": "niente_da_annullare"}
    if not all(isinstance(i, str) and i for i in raw_ids) or len(set(raw_ids)) != len(raw_ids):
        return {"ok": False, "reason": "invalid_undo_ids"}
    ids = set(raw_ids)
    rows = [r for r in proj.get("phrases", []) if r.get("id") in ids]
    lot = (proj.get("alias_staging") or {}).get(LOT) or {}
    aliases = proj.get("aliases") or {}
    if len(rows) != len(ids) or {r["id"] for r in rows} != ids or ids.intersection(aliases):
        return {"ok": False, "reason": "undo_conflict"}
    try:
        original = Path(rows[0]["source_path"])
        if hashlib.sha256(original.read_bytes()).hexdigest() != lot.get("source_jsonl_sha256"):
            raise ValueError("source changed")
        frozen = {_phrase_id(r["id"]): r for r in _rows(original)}
        for r in rows:
            if (r.get("staging_lot") != LOT or r.get("human_approved") is not False
                    or r.get("productive") is not False or r.get("locked") is not False
                    or r.get("status") != CANDIDATE or r.get("preview_state") != CANDIDATE
                    or r.get("source_path") != str(original)
                    or r.get("production_allowed") is True
                    or r.get("text") != frozen[r["id"]]["text"]
                    or r.get("parts_proposal") != frozen[r["id"]]["parts"]
                    or r.get("text_sha256") != frozen[r["id"]]["text_sha256"]):
                raise ValueError("candidate changed")
    except (OSError, KeyError, TypeError, ValueError):
        return {"ok": False, "reason": "undo_conflict"}
    proj["phrases"] = [r for r in proj["phrases"] if r.get("id") not in ids]
    proj["alias_staging"].pop(LOT, None)
    proj.pop("alias_staging_undo", None)
    proj["snapshot_id"] = None  # never restore undo["snapshot_id"]
    proj["tokens"] = []  # derived; force rebuild, preserve source data
    proj["CERTIFIED_BOOK"] = False
    pipe = proj.setdefault("pipeline", {})
    for key in ("P3", "P4", "P5", "P6"):
        pipe[key] = "stale"
    proj.setdefault("quality", {})["last_report"] = None
    save_project(proj)
    invalidate_view_cache()
    return {"ok": True, "removed": len(ids), "after_n": len(proj["phrases"]),
            "snapshot_id": None, "rebuild_required": True}


def split_preview_rows(proj: dict[str, Any], query: str = "") -> list[dict[str, Any]]:
    from studio.services.alias_b001_lot_note import lot_preview_extra

    needle = (query or "").casefold()
    rows = [
        row for row in proj.get("phrases") or []
        if row.get("staging_lot") == LOT and row.get("preview_state") == CANDIDATE
    ]
    rows.sort(key=lambda row: str(row.get("external_id") or ""))
    lot = (proj.get("alias_staging") or {}).get(LOT) or {}
    groups = len(lot.get("fragment_conflicts") or {})
    out = []
    for row in rows:
        text = str(row.get("text") or "")
        blob = " ".join([
            text, str(row.get("provenance") or ""), str(row.get("external_id") or ""),
            str(row.get("concept") or ""),
        ]).casefold()
        if needle and needle not in blob:
            continue
        parts = [str(part) for part in row.get("parts_proposal") or []]
        ok = cut_recomposes(text, parts)
        alt = alternative_cut(text, parts)
        note = "Proposta: " + ("ricompone il testo." if ok else "non ricompone.")
        if alt:
            note += " Altro taglio possibile, testo invariato."
        if row.get("fragment_conflict"):
            note += " Frammento ripetuto: " + str(row.get("fragment_conflict")) + "."
        if row.get("external_id") == "B001-GPT-0001" and parts:
            bad = forced_invalid(parts)
            note += " Forzatura non ricompone." if not cut_recomposes(text, bad) else ""
            note += f" Frammenti ripetuti visibili: {groups} gruppi."
        extra = lot_preview_extra(text, note, ok)
        out.append({
            "id": row.get("id"),
            "n": row.get("n"),
            "alias": text,
            "original": text,
            "alias_status": CANDIDATE,
            "tokens": [{"form": part, "role": "proposta", "pos": i} for i, part in enumerate(parts)],
            "tokens_line": " · ".join(parts),
            "staging_note": extra["staging_note"],
            "review_label": extra["review_label"],
            "proposal_complete": extra["proposal_complete"],
            "contract_verified": extra["contract_verified"],
            "needs_review": extra["needs_review"],
            "preview_state": CANDIDATE,
            "proposal_ok": ok,
        })
    return out
