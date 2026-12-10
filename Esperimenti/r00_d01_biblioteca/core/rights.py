"""Diritti fail-closed: il registro e l'unica autorita. Nessun record si auto-autorizza."""
from __future__ import annotations

from typing import Dict, List, Tuple


def source_policy(registry: Dict, source_id: str) -> dict | None:
    for s in registry.get("sources", []):
        if s.get("source_id") == source_id:
            return s
    return None


def commercial_decision(record: dict, registry: Dict) -> Tuple[bool, str]:
    """True solo se la FONTE registrata e ADMISSIBLE con commercial_use esplicito.

    Il campo rights_status del record viene ignorato come autorizzazione.
    """
    sid = record.get("source_id")
    src = source_policy(registry, sid or "")
    if src is None:
        return False, "source_not_in_registry"
    status = src.get("rights_status") or "UNKNOWN"
    if status != "ADMISSIBLE":
        return False, f"registry_status_{status}"
    perms = src.get("permissions") or {}
    if perms.get("commercial_use") is not True:
        return False, "commercial_use_not_granted"
    if record.get("quality_status") != "VERIFIED":
        return False, "quality_not_verified"
    if record.get("provenance_ok") is not True:
        return False, "provenance_not_ok"
    return True, "registry_admissible_commercial"


def filter_commercial(records: List[dict], registry: Dict) -> Tuple[List[dict], List[dict]]:
    ok, blocked = [], []
    for r in records:
        allow, reason = commercial_decision(r, registry)
        item = dict(r)
        item["commercial_decision"] = reason
        # diritti effettivi = registro, non autodichiarazione
        src = source_policy(registry, r.get("source_id") or "")
        item["rights_status_effective"] = (src or {}).get("rights_status", "UNKNOWN")
        if allow:
            ok.append(item)
        else:
            blocked.append(item)
    return ok, blocked
