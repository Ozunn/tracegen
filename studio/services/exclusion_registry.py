"""Registro centralizzato esclusioni (contratto pipeline v1 / mandato 036 G1–G4)."""
from __future__ import annotations

import time
import uuid
from typing import Any

from studio.services.project_store import load_project, save_project

_ORIGINS = frozenset({"MANUALE", "POLICY", "DERIVATA"})
_SCOPES = frozenset({"globale", "progetto", "famiglia", "lettura"})
_TYPES = frozenset(
    {"forma", "lemma", "frase", "alias", "token", "categoria", "sorgente"}
)


def _ensure(proj: dict[str, Any]) -> list[dict[str, Any]]:
    reg = proj.get("exclusion_registry")
    if not isinstance(reg, list):
        reg = []
        # migrazione soft da blacklist vocab
        for form in (proj.get("vocabulary") or {}).get("blacklist") or []:
            reg.append(
                {
                    "id": "ex_" + uuid.uuid4().hex[:10],
                    "object_type": "forma",
                    "key": str(form),
                    "version": 1,
                    "scope": "progetto",
                    "reason_code": "migrated_blacklist",
                    "reason_text": "importato da vocabulary.blacklist",
                    "origin": "POLICY",
                    "rule": "vocab_blacklist_legacy",
                    "created": time.time(),
                    "status": "ACTIVE",
                    "evidence": "",
                    "cause_of": [],
                }
            )
        proj["exclusion_registry"] = reg
    return reg


def list_exclusions(
    *,
    object_type: str = "",
    status: str = "ACTIVE",
    query: str = "",
) -> dict[str, Any]:
    proj = load_project()
    rows = _ensure(proj)
    q = (query or "").casefold().strip()
    out = []
    for r in rows:
        if status and (r.get("status") or "") != status:
            continue
        if object_type and (r.get("object_type") or "") != object_type:
            continue
        if q and q not in str(r.get("key") or "").casefold():
            continue
        out.append(r)
    return {"ok": True, "rows": out, "n": len(out), "total": len(rows)}


def add_exclusion(
    *,
    object_type: str,
    key: str,
    reason_code: str,
    reason_text: str = "",
    origin: str = "MANUALE",
    scope: str = "progetto",
    rule: str = "",
    evidence: str = "",
    persist: bool = True,
) -> dict[str, Any]:
    ot = (object_type or "").strip()
    if ot not in _TYPES:
        return {"ok": False, "reason": "object_type_invalid", "allowed": sorted(_TYPES)}
    og = (origin or "MANUALE").upper()
    if og not in _ORIGINS:
        return {"ok": False, "reason": "origin_invalid", "allowed": sorted(_ORIGINS)}
    sc = (scope or "progetto").strip()
    if sc not in _SCOPES:
        return {"ok": False, "reason": "scope_invalid", "allowed": sorted(_SCOPES)}
    k = (key or "").strip()
    if not k:
        return {"ok": False, "reason": "key_empty"}
    proj = load_project()
    reg = _ensure(proj)
    for r in reg:
        if (
            r.get("status") == "ACTIVE"
            and r.get("object_type") == ot
            and str(r.get("key") or "").casefold() == k.casefold()
            and r.get("scope") == sc
        ):
            return {"ok": True, "duplicate": True, "row": r}
    row = {
        "id": "ex_" + uuid.uuid4().hex[:10],
        "object_type": ot,
        "key": k,
        "version": 1,
        "scope": sc,
        "reason_code": reason_code or "unspecified",
        "reason_text": reason_text or "",
        "origin": og,
        "rule": rule or "",
        "created": time.time(),
        "status": "ACTIVE",
        "evidence": evidence or "",
        "cause_of": [],
    }
    reg.append(row)
    proj["exclusion_registry"] = reg
    # mirror forma -> blacklist legacy per Spezza/Mix esistenti
    if ot == "forma":
        vb = dict(proj.get("vocabulary") or {})
        bl = list(vb.get("blacklist") or [])
        if k not in bl and k.casefold() not in {x.casefold() for x in bl}:
            bl.append(k)
            vb["blacklist"] = bl
            proj["vocabulary"] = vb
            pipe = dict(proj.get("pipeline") or {})
            if proj.get("snapshot_id"):
                pipe["P4"] = "stale"
                pipe["P5"] = "stale"
                pipe["P6"] = "stale"
            proj["pipeline"] = pipe
    if persist:
        save_project(proj)
    if ot == "forma":
        try:
            from studio.services.rastrello_cascade import invalidate_black_cache

            invalidate_black_cache()
        except Exception:  # noqa: BLE001
            pass
    return {"ok": True, "row": row, "n": len(reg)}


def add_exclusions_bulk(
    forms: list[str],
    *,
    reason_code: str,
    reason_text: str = "",
    origin: str = "POLICY",
    rule: str = "",
    max_n: int = 25000,
    project: dict[str, Any] | None = None,
    persist: bool = True,
) -> dict[str, Any]:
    """Aggiunge molte forme escluse; persist=False evita riscritture 40MB a ogni filtro."""
    proj = project if isinstance(project, dict) else load_project()
    reg = _ensure(proj)
    vb = dict(proj.get("vocabulary") or {})
    bl = list(vb.get("blacklist") or [])
    bl_set = {str(x).casefold() for x in bl}
    active = {
        str(r.get("key") or "").casefold()
        for r in reg
        if r.get("status") == "ACTIVE" and r.get("object_type") == "forma"
    }
    added_reg = 0
    added_bl = 0
    for raw in forms[: max(0, int(max_n))]:
        k = str(raw or "").strip()
        if not k:
            continue
        ck = k.casefold()
        if ck not in active:
            reg.append(
                {
                    "id": "ex_" + uuid.uuid4().hex[:10],
                    "object_type": "forma",
                    "key": k,
                    "version": 1,
                    "scope": "progetto",
                    "reason_code": reason_code or "structural_noise",
                    "reason_text": reason_text or "",
                    "origin": (origin or "POLICY").upper(),
                    "rule": rule or "",
                    "created": time.time(),
                    "status": "ACTIVE",
                    "evidence": "",
                    "cause_of": [],
                }
            )
            active.add(ck)
            added_reg += 1
        if ck not in bl_set:
            bl.append(k)
            bl_set.add(ck)
            added_bl += 1
    vb["blacklist"] = bl
    proj["vocabulary"] = vb
    proj["exclusion_registry"] = reg
    if persist:
        save_project(proj)
    return {
        "ok": True,
        "added_registry": added_reg,
        "added_blacklist": added_bl,
        "blacklist_n": len(bl),
        "registry_n": len(reg),
    }


def restore_exclusion(exclusion_id: str, *, persist: bool = True) -> dict[str, Any]:
    """Ripristino causale: disattiva record; non riattiva altri blocchi."""
    proj = load_project()
    reg = _ensure(proj)
    found = None
    for r in reg:
        if r.get("id") == exclusion_id:
            found = r
            break
    if not found:
        return {"ok": False, "reason": "not_found"}
    found["status"] = "RESTORED"
    found["restored_at"] = time.time()
    # se forma: togli da blacklist solo se nessun altro ACTIVE uguale
    if found.get("object_type") == "forma":
        key = str(found.get("key") or "")
        still = any(
            x.get("status") == "ACTIVE"
            and x.get("object_type") == "forma"
            and str(x.get("key") or "").casefold() == key.casefold()
            for x in reg
        )
        if not still:
            vb = dict(proj.get("vocabulary") or {})
            bl = [
                x
                for x in (vb.get("blacklist") or [])
                if str(x).casefold() != key.casefold()
            ]
            vb["blacklist"] = bl
            proj["vocabulary"] = vb
            pipe = dict(proj.get("pipeline") or {})
            if proj.get("snapshot_id"):
                pipe["P4"] = "stale"
                pipe["P5"] = "stale"
                pipe["P6"] = "stale"
            proj["pipeline"] = pipe
    proj["exclusion_registry"] = reg
    if persist:
        save_project(proj)
    # Cascata: se forma tornata usabile, riprendi alias non piu' colpiti
    cascade_resume: dict[str, Any] = {}
    if found.get("object_type") == "forma":
        try:
            from studio.services import rastrello_cascade as RC

            RC.invalidate_black_cache()
            cascade_resume = RC.resume_aliases_not_hit_by_black(persist=persist)
        except Exception as exc:  # noqa: BLE001
            cascade_resume = {"ok": False, "reason": str(exc)}
    return {"ok": True, "row": found, "cascade_resume": cascade_resume}


def active_form_keys(project: dict[str, Any] | None = None) -> set[str]:
    """Fonte unica esclusioni forma: registry ACTIVE ∪ blacklist legacy."""
    proj = project if isinstance(project, dict) else load_project()
    reg = _ensure(proj)
    keys = {
        str(r.get("key") or "").casefold()
        for r in reg
        if r.get("status") == "ACTIVE" and r.get("object_type") == "forma"
    }
    for f in (proj.get("vocabulary") or {}).get("blacklist") or []:
        keys.add(str(f).casefold())
    return {k for k in keys if k}


def sync_blacklist_from_registry(
    *,
    project: dict[str, Any] | None = None,
    persist: bool = True,
) -> dict[str, Any]:
    """Radice mirror: ogni ACTIVE forma deve stare anche in vocabulary.blacklist."""
    proj = project if isinstance(project, dict) else load_project()
    reg = _ensure(proj)
    vb = dict(proj.get("vocabulary") or {})
    bl = list(vb.get("blacklist") or [])
    bl_set = {str(x).casefold() for x in bl}
    added = 0
    for r in reg:
        if r.get("status") != "ACTIVE" or r.get("object_type") != "forma":
            continue
        k = str(r.get("key") or "").strip()
        if not k:
            continue
        ck = k.casefold()
        if ck not in bl_set:
            bl.append(k)
            bl_set.add(ck)
            added += 1
    vb["blacklist"] = bl
    proj["vocabulary"] = vb
    proj["exclusion_registry"] = reg
    if persist:
        save_project(proj)
    if added:
        try:
            from studio.services.rastrello_cascade import invalidate_black_cache

            invalidate_black_cache()
        except Exception:  # noqa: BLE001
            pass
    return {
        "ok": True,
        "added_blacklist": added,
        "blacklist_n": len(bl),
        "active_forms_n": len(
            {
                str(r.get("key") or "").casefold()
                for r in reg
                if r.get("status") == "ACTIVE" and r.get("object_type") == "forma"
            }
        ),
    }


def restore_stale_reason_forms(
    reason_code: str,
    keep_forms: set[str] | list[str],
    *,
    project: dict[str, Any] | None = None,
    persist: bool = True,
) -> dict[str, Any]:
    """RESTORED per forme ACTIVE con reason_code non piu' nel set del filtro."""
    proj = project if isinstance(project, dict) else load_project()
    reg = _ensure(proj)
    keep = {str(x).casefold() for x in keep_forms if str(x).strip()}
    code = str(reason_code or "").strip()
    restored = 0
    keys_out: list[str] = []
    now = time.time()
    for r in reg:
        if r.get("status") != "ACTIVE" or r.get("object_type") != "forma":
            continue
        if str(r.get("reason_code") or "") != code:
            continue
        k = str(r.get("key") or "").strip()
        if not k or k.casefold() in keep:
            continue
        r["status"] = "RESTORED"
        r["restored_at"] = now
        r["restored_reason"] = "stale_filter_engine"
        restored += 1
        keys_out.append(k)
    if restored:
        drop = {k.casefold() for k in keys_out}
        still = {
            str(r.get("key") or "").casefold()
            for r in reg
            if r.get("status") == "ACTIVE" and r.get("object_type") == "forma"
        }
        vb = dict(proj.get("vocabulary") or {})
        bl = [
            x
            for x in (vb.get("blacklist") or [])
            if str(x).casefold() not in drop or str(x).casefold() in still
        ]
        vb["blacklist"] = bl
        proj["vocabulary"] = vb
    proj["exclusion_registry"] = reg
    if persist:
        save_project(proj)
    return {"ok": True, "restored": restored, "sample": keys_out[:20]}
