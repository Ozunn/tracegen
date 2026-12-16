"""Sessione sanificazione: misura → approva → applica (staging, RAW immutabile)."""
from __future__ import annotations

import json
import time
import uuid
from pathlib import Path
from typing import Any

from studio.services.sanify_service import propose_sanify

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "studio" / "data" / "sanify_sessions"


def _path(session_id: str) -> Path:
    return STAGE / f"{session_id}.json"


def create_session(rows: list[dict[str, Any]], *, label: str = "") -> dict[str, Any]:
    """rows: {id?, text, source?} — misura sola lettura."""
    sid = time.strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8]
    measured = []
    for i, row in enumerate(rows):
        text = str(row.get("text") or row.get("raw") or "")
        uid = str(row.get("id") or f"u{i}")
        prop = propose_sanify(text, unit_id=uid)
        measured.append(
            {
                **prop,
                "source": row.get("source") or row.get("provenance") or "",
                "decision": None,
                "applied_text": None,
                "stale": False,
            }
        )
    doc = {
        "session_id": sid,
        "label": label or sid,
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "status": "MEASURED",
        "rows": measured,
    }
    STAGE.mkdir(parents=True, exist_ok=True)
    _path(sid).write_text(json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8")
    return {"ok": True, "session_id": sid, "n": len(measured), "path": str(_path(sid))}


def load_session(session_id: str) -> dict[str, Any]:
    p = _path(session_id)
    if not p.is_file():
        return {"ok": False, "reason": "session_missing", "session_id": session_id}
    doc = json.loads(p.read_text(encoding="utf-8"))
    doc["ok"] = True
    return doc


def approve_rows(
    session_id: str, decisions: list[dict[str, Any]]
) -> dict[str, Any]:
    """decisions: [{unit_id, decision: APPROVE|REJECT|KEEP_RAW|NEEDS_CONTEXT, text?}]"""
    doc = load_session(session_id)
    if not doc.get("ok"):
        return doc
    by_id = {r["unit_id"]: r for r in doc["rows"]}
    applied = 0
    for d in decisions:
        uid = str(d.get("unit_id") or "")
        row = by_id.get(uid)
        if not row:
            continue
        if row.get("stale"):
            continue
        dec = str(d.get("decision") or "").upper()
        row["decision"] = dec
        if dec == "APPROVE":
            row["applied_text"] = str(d.get("text") or row.get("proposed_text") or "")
            applied += 1
        elif dec == "KEEP_RAW":
            row["applied_text"] = row.get("raw")
            applied += 1
        elif dec in ("REJECT", "NEEDS_CONTEXT"):
            row["applied_text"] = None
        else:
            row["decision"] = "UNKNOWN"
    doc["status"] = "APPROVED_PARTIAL"
    _path(session_id).write_text(
        json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {"ok": True, "session_id": session_id, "decisions_n": len(decisions), "applied_marked": applied}


def apply_session(session_id: str) -> dict[str, Any]:
    """Materializza testi approvati in export staging (non tocca Libreria live)."""
    doc = load_session(session_id)
    if not doc.get("ok"):
        return doc
    out_rows = []
    for r in doc["rows"]:
        if r.get("decision") == "APPROVE" and r.get("applied_text"):
            out_rows.append(
                {
                    "id": r["unit_id"],
                    "text": r["applied_text"],
                    "raw": r["raw"],
                    "raw_sha256": r["raw_sha256"],
                    "action": r["action"],
                    "sanify_session": session_id,
                }
            )
        elif r.get("decision") == "KEEP_RAW":
            out_rows.append(
                {
                    "id": r["unit_id"],
                    "text": r["raw"],
                    "raw": r["raw"],
                    "raw_sha256": r["raw_sha256"],
                    "action": "KEEP",
                    "sanify_session": session_id,
                }
            )
    out = STAGE / f"{session_id}_applied.jsonl"
    out.write_text(
        "\n".join(json.dumps(x, ensure_ascii=False) for x in out_rows)
        + ("\n" if out_rows else ""),
        encoding="utf-8",
    )
    doc["status"] = "APPLIED_STAGING"
    doc["applied_path"] = str(out)
    doc["n_applied"] = len(out_rows)
    _path(session_id).write_text(
        json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "ok": True,
        "session_id": session_id,
        "n_applied": len(out_rows),
        "path": str(out),
        "note": "staging_only_library_live_untouched",
    }


def revert_session(session_id: str) -> dict[str, Any]:
    doc = load_session(session_id)
    if not doc.get("ok"):
        return doc
    for r in doc["rows"]:
        r["decision"] = None
        r["applied_text"] = None
        r["stale"] = False
    doc["status"] = "MEASURED"
    doc.pop("applied_path", None)
    doc.pop("n_applied", None)
    ap = STAGE / f"{session_id}_applied.jsonl"
    if ap.is_file():
        ap.unlink()
    _path(session_id).write_text(
        json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {"ok": True, "session_id": session_id, "status": "MEASURED"}
