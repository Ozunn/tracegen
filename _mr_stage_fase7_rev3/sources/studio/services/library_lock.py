"""Lock Libreria (= passport frase): eccezione puntuale al rastrello."""
from __future__ import annotations

from typing import Any

from studio.services import exclusion_registry as EX
from studio.services.project_store import load_project

# Stesso reason_code storico: compatibile con registry gia' scritti.
_LOCK_REASON = "passport"


def library_locked_ids(proj: dict[str, Any] | None = None) -> set[str]:
    p = proj if proj is not None else load_project()
    reg = p.get("exclusion_registry")
    if not isinstance(reg, list):
        return set()
    out: set[str] = set()
    for r in reg:
        if (
            r.get("status") == "ACTIVE"
            and r.get("object_type") == "frase"
            and (r.get("reason_code") or "") == _LOCK_REASON
        ):
            key = str(r.get("key") or "")
            if key:
                out.add(key)
    return out


# Alias storico usato da rastrello_cascade / test.
passport_phrase_ids = library_locked_ids


def grant_library_lock(phrase_id: str) -> dict[str, Any]:
    """Salva/lock in Libreria: le regole black non nascondono piu' questa frase."""
    pid = (phrase_id or "").strip()
    if not pid:
        return {"ok": False, "reason": "phrase_id_empty"}
    proj = load_project()
    ids = {str(p.get("id") or "") for p in (proj.get("phrases") or [])}
    if pid not in ids:
        return {"ok": False, "reason": "phrase_not_found"}
    if pid in library_locked_ids(proj):
        return {"ok": True, "already": True, "phrase_id": pid, "level": "library"}
    r = EX.add_exclusion(
        object_type="frase",
        key=pid,
        reason_code=_LOCK_REASON,
        reason_text=(
            "Lock Libreria: frase salvata dall'autore; "
            "il rastrello non la nasconde (non riapre la forma)"
        ),
        origin="MANUALE",
        rule="library_lock.v1",
        evidence="author_gui",
    )
    if r.get("ok"):
        r["level"] = "library"
        r["phrase_id"] = pid
    return r


def revoke_library_lock(phrase_id: str) -> dict[str, Any]:
    """Toglie il lock Libreria: tornano le regole di blocco sulla frase."""
    pid = (phrase_id or "").strip()
    proj = load_project()
    reg = proj.get("exclusion_registry")
    if not isinstance(reg, list):
        return {"ok": False, "reason": "no_registry"}
    found_id = ""
    for r in reg:
        if (
            r.get("status") == "ACTIVE"
            and r.get("object_type") == "frase"
            and str(r.get("key") or "") == pid
            and (r.get("reason_code") or "") == _LOCK_REASON
        ):
            found_id = str(r.get("id") or "")
            break
    if not found_id:
        return {"ok": False, "reason": "library_lock_not_found"}
    out = EX.restore_exclusion(found_id)
    if out.get("ok"):
        out["level"] = "library"
        out["phrase_id"] = pid
    return out


def toggle_library_lock(phrase_id: str) -> dict[str, Any]:
    pid = (phrase_id or "").strip()
    if pid in library_locked_ids():
        return revoke_library_lock(pid)
    return grant_library_lock(pid)


# Compatibilita' API rastrello.
grant_passport = grant_library_lock
revoke_passport = revoke_library_lock
