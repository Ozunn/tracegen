"""Revisione funzionale Libreria: misura → approva → applica (no nuovo scanner)."""
from __future__ import annotations

import hashlib
import json
import time
import uuid
from pathlib import Path
from typing import Any

from studio.services import library_lock as LL
from studio.services import phrase_screening as PS
from studio.services.corpus_ocr import still_broken
from studio.services.project_store import load_project, save_project
from studio.services.sanify_service import propose_sanify

ROOT = Path(__file__).resolve().parents[2]
STAGE = ROOT / "studio" / "data" / "review_sessions"

ACTIONS = (
    "RECUPERA",
    "SOSPENDI",
    "CORREGGI",
    "VERIFICA_CONTESTO",
    "MANTIENI",
    "ASTIENITI",
)
_RIGHTS_BLOCK = frozenset({"RIGHTS_UNKNOWN", "RIGHTS_BLOCK"})


def _sha(text: str) -> str:
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


def _pertinence(text: str, san: dict[str, Any]) -> str:
    """Pertinenza del messaggio (non sanita' meccanica OCR/screen)."""
    reasons = {str(x) for x in (san.get("reasons") or [])}
    if "truncated_mark" in reasons or "ellipsis_fragment" in reasons:
        return "truncated"
    if "editorial_meta" in reasons:
        return "meta"
    t = (text or "").strip()
    if len(t) < 12 and t.endswith(("…", "...", ".")):
        return "non_autonomous"
    return "ok"


def _phrase_snapshot(pid: str, row: dict[str, Any]) -> dict[str, Any]:
    text = str(row.get("text") or "")
    scr = row.get("screen") if isinstance(row.get("screen"), dict) else {}
    if not scr:
        scr = PS.screen_text(text)
    locked = pid in LL.library_locked_ids()
    ocr_flag = still_broken(text)
    mech_ok = bool(scr.get("ok_mechanical")) if scr else False
    # Sanify pesante solo se serve (carico PC).
    if ocr_flag or not mech_ok:
        san = propose_sanify(text, unit_id=pid)
    else:
        san = {
            "action": "KEEP",
            "proposed_text": text,
            "reasons": [],
            "confidence": "high",
        }
        # Pertinenza leggera anche su testo "pulito": meta/tronchi.
        if "[" in text or "…" in text or text.rstrip().endswith("..."):
            san = propose_sanify(text, unit_id=pid)
    pert = _pertinence(text, san)
    rights = str(scr.get("rights_effective") or scr.get("rights") or "")
    proposal = "MANTIENI"
    reason = "nessun difetto meccanico evidente"
    # Distinzione: meccanica vs pertinenza messaggio.
    if not mech_ok:
        proposal = "SOSPENDI"
        reason = "screen_meccanico:" + ",".join(scr.get("reasons") or [])
    elif san.get("action") == "NEEDS_CONTEXT" or pert in (
        "truncated",
        "non_autonomous",
    ):
        proposal = "VERIFICA_CONTESTO"
        reason = "pertinenza:" + pert
    elif ocr_flag and san.get("action") == "PROPOSE_REPAIR":
        proposal = "CORREGGI"
        reason = "sanify:" + ",".join(san.get("reasons") or [])
    elif mech_ok and row.get("hidden") and pert == "ok":
        proposal = "RECUPERA"
        reason = "nascosta ma meccanicamente ammissibile (da conferma autore)"
    elif pert == "meta":
        proposal = "VERIFICA_CONTESTO"
        reason = "pertinenza:meta"
    return {
        "phrase_id": pid,
        "text": text,
        "text_sha256": _sha(text),
        "proposal": proposal,
        "reason": reason,
        "sanify_action": san.get("action"),
        "proposed_text": san.get("proposed_text"),
        "screen_ok": mech_ok,
        "mechanical_ok": mech_ok,
        "message_pertinence": pert,
        "rights": rights,
        "locked": locked,
        "decision": None,
        "stale": False,
    }


def measure_library(
    *,
    visibility: str = "all",
    limit: int = 0,
    label: str = "",
    prefer_defects: bool = True,
) -> dict[str, Any]:
    """Sola lettura. limit<=0 = intera Libreria (non solo un campione)."""
    proj = load_project()
    phrases = proj.get("phrases") or []
    if isinstance(phrases, dict):
        iterable = list(phrases.items())
    else:
        iterable = [
            (str(r.get("id") or ""), r) for r in phrases if isinstance(r, dict)
        ]
    ranked: list[tuple[int, str, dict[str, Any]]] = []
    for pid, row in iterable:
        if not pid or not isinstance(row, dict):
            continue
        text = str(row.get("text") or "")
        scr = row.get("screen") if isinstance(row.get("screen"), dict) else {}
        pri = 5
        if prefer_defects:
            if still_broken(text):
                pri = 1
            elif scr and not scr.get("ok_mechanical"):
                pri = 0
            elif not scr:
                pri = 2
            elif row.get("hidden"):
                pri = 3
        ranked.append((pri, pid, row))
    ranked.sort(key=lambda t: t[0])
    take = ranked if int(limit) <= 0 else ranked[: max(1, int(limit))]
    rows = [_phrase_snapshot(pid, row) for _, pid, row in take]
    sid = time.strftime("%Y%m%d_%H%M%S") + "_" + uuid.uuid4().hex[:8]
    doc = {
        "session_id": sid,
        "label": label or sid,
        "created": time.strftime("%Y-%m-%dT%H:%M:%S"),
        "status": "MEASURED",
        "visibility": visibility,
        "rows": rows,
        "project_phrase_n": len(iterable),
        "measured_n": len(rows),
        "limit": int(limit),
        "prefer_defects": prefer_defects,
        "demo_fixtures": False,
    }
    STAGE.mkdir(parents=True, exist_ok=True)
    (STAGE / f"{sid}.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    by: dict[str, int] = {}
    samples: dict[str, str] = {}
    for r in rows:
        prop = str(r.get("proposal") or "")
        by[prop] = by.get(prop, 0) + 1
        if prop and prop not in samples:
            samples[prop] = str(r.get("text") or "")[:100]
    return {
        "ok": True,
        "session_id": sid,
        "n": len(rows),
        "project_phrase_n": len(iterable),
        "by_proposal": by,
        "samples": samples,
        "path": str(STAGE / f"{sid}.json"),
        "demo_fixtures": False,
        "full_library": int(limit) <= 0,
    }


def load_review(session_id: str) -> dict[str, Any]:
    p = STAGE / f"{session_id}.json"
    if not p.is_file():
        return {"ok": False, "reason": "missing_session"}
    doc = json.loads(p.read_text(encoding="utf-8"))
    proj = load_project()
    phrases = proj.get("phrases") or []
    by_id: dict[str, Any] = {}
    if isinstance(phrases, dict):
        by_id = phrases
    else:
        for cur in phrases:
            if isinstance(cur, dict) and cur.get("id"):
                by_id[str(cur["id"])] = cur
    locked = LL.library_locked_ids()
    for r in doc.get("rows") or []:
        cur = by_id.get(r["phrase_id"])
        if not isinstance(cur, dict):
            r["stale"] = True
            continue
        if _sha(str(cur.get("text") or "")) != r.get("text_sha256"):
            r["stale"] = True
        if (r["phrase_id"] in locked) != bool(r.get("locked")):
            r["stale"] = True
    doc["ok"] = True
    return doc


def approve_review(
    session_id: str, decisions: list[dict[str, Any]]
) -> dict[str, Any]:
    doc = load_review(session_id)
    if not doc.get("ok"):
        return doc
    by = {r["phrase_id"]: r for r in doc["rows"]}
    n = 0
    for d in decisions:
        pid = str(d.get("phrase_id") or "")
        row = by.get(pid)
        if not row or row.get("stale"):
            continue
        act = str(d.get("decision") or "").upper()
        if act in ("APPROVE", "APPROVE_PROPOSAL"):
            act = str(d.get("proposal") or row.get("proposal") or "").upper()
        if act not in ACTIONS:
            continue
        if row.get("rights") in _RIGHTS_BLOCK and act in ("RECUPERA", "CORREGGI"):
            row["decision"] = "ASTIENITI"
            row["decision_note"] = "diritti_bloccano"
            n += 1
            continue
        if row.get("locked") and act == "CORREGGI":
            row["decision"] = "ASTIENITI"
            row["decision_note"] = "lock_protegge_testo"
            n += 1
            continue
        row["decision"] = act
        if act == "CORREGGI" and d.get("text"):
            row["apply_text"] = str(d.get("text"))
        elif act == "CORREGGI":
            row["apply_text"] = row.get("proposed_text")
        n += 1
    doc["status"] = "APPROVED_PARTIAL"
    (STAGE / f"{session_id}.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {"ok": True, "session_id": session_id, "n_decisions": n}


def apply_review(session_id: str) -> dict[str, Any]:
    """Applica decisioni; rivaluta Lock e diritti al momento dell'apply."""
    doc = load_review(session_id)
    if not doc.get("ok"):
        return doc
    proj = load_project()
    phrases = proj.setdefault("phrases", [])
    by_id: dict[str, Any] = {}
    if isinstance(phrases, dict):
        by_id = phrases
    else:
        for cur in phrases:
            if isinstance(cur, dict) and cur.get("id"):
                by_id[str(cur["id"])] = cur
    locked_now = LL.library_locked_ids()
    applied = 0
    skipped = 0
    blocked = 0
    for r in doc["rows"]:
        if r.get("stale") or not r.get("decision"):
            skipped += 1
            continue
        pid = str(r["phrase_id"])
        row = by_id.get(pid)
        if not isinstance(row, dict):
            skipped += 1
            continue
        dec = r["decision"]
        # Rivaluta Lock/diritti ORA (non solo in misura/approva).
        scr = row.get("screen") if isinstance(row.get("screen"), dict) else {}
        rights_now = str(
            scr.get("rights_effective") or scr.get("rights") or r.get("rights") or ""
        )
        if pid in locked_now and dec == "CORREGGI":
            blocked += 1
            continue
        if rights_now in _RIGHTS_BLOCK and dec in ("RECUPERA", "CORREGGI"):
            blocked += 1
            continue
        if dec == "CORREGGI" and r.get("apply_text"):
            if "text_raw" not in row:
                row["text_raw"] = row.get("text")
            row["text"] = r["apply_text"]
            row["sanify_applied"] = True
            applied += 1
        elif dec == "SOSPENDI":
            row.setdefault("screen", {})
            if isinstance(row["screen"], dict):
                row["screen"]["ok_mechanical"] = False
                row["screen"]["reasons"] = list(
                    set((row["screen"].get("reasons") or []) + ["review_suspend"])
                )
            applied += 1
        elif dec == "RECUPERA":
            row.setdefault("screen", {})
            if isinstance(row["screen"], dict):
                row["screen"]["ok_mechanical"] = True
            applied += 1
        elif dec in ("MANTIENI", "ASTIENITI", "VERIFICA_CONTESTO"):
            skipped += 1
    save_project(proj)
    doc["status"] = "APPLIED"
    doc["applied_n"] = applied
    doc["blocked_n"] = blocked
    (STAGE / f"{session_id}.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return {
        "ok": True,
        "session_id": session_id,
        "applied": applied,
        "skipped": skipped,
        "blocked": blocked,
    }
