"""Preferenze rastrello: spunte + filtri gia' applicati al dizionario (sticky)."""
from __future__ import annotations

from typing import Any

from studio.services.project_store import load_project, save_project

# reason_code storici → filter_id corrente
_LEGACY_REASON = {
    "structural_morph_tags": "morph_tag_noise",
}


def _allowed(reg: dict[str, Any]) -> set[str]:
    return {
        str(f.get("filter_id"))
        for f in (reg.get("filters") or [])
        if f.get("implemented")
    }


def _defaults(reg: dict[str, Any]) -> list[str]:
    return [
        str(f.get("filter_id"))
        for f in (reg.get("filters") or [])
        if f.get("implemented") and f.get("default_enabled")
    ]


def discover_applied_ids(allowed: set[str]) -> set[str]:
    """Ricostruisce filtri gia' eseguiti dai reason_code del registro."""
    proj = load_project()
    found: set[str] = set()
    for row in proj.get("exclusion_registry") or []:
        if str(row.get("status") or "") != "ACTIVE":
            continue
        code = str(row.get("reason_code") or "")
        mapped = _LEGACY_REASON.get(code, code)
        if mapped in allowed:
            found.add(mapped)
    return found


def get_applied_ids(reg: dict[str, Any]) -> list[str]:
    allowed = _allowed(reg)
    proj = load_project()
    vocab = proj.get("vocabulary") if isinstance(proj.get("vocabulary"), dict) else {}
    stored = vocab.get("rastrello_applied")
    base = {str(x) for x in stored} if isinstance(stored, list) else set()
    base |= discover_applied_ids(allowed)
    cleaned = sorted(x for x in base if x in allowed)
    # persisti se registro ha scoperto id nuovi
    if cleaned and cleaned != sorted(str(x) for x in (stored or []) if str(x) in allowed):
        vocab = dict(vocab)
        vocab["rastrello_applied"] = cleaned
        proj["vocabulary"] = vocab
        save_project(proj)
    return cleaned


def mark_applied(reg: dict[str, Any], filter_ids: list[str]) -> list[str]:
    allowed = _allowed(reg)
    proj = load_project()
    vocab = dict(proj.get("vocabulary") or {})
    cur = {str(x) for x in (vocab.get("rastrello_applied") or []) if str(x) in allowed}
    cur |= discover_applied_ids(allowed)
    for fid in filter_ids:
        s = str(fid)
        if s in allowed:
            cur.add(s)
    cleaned = sorted(cur)
    vocab["rastrello_applied"] = cleaned
    proj["vocabulary"] = vocab
    save_project(proj)
    return cleaned


def get_enabled(reg: dict[str, Any], schema_version: str) -> list[str]:
    """Spunte GUI = preferenze ∪ gia' applicati (sticky)."""
    allowed = _allowed(reg)
    defaults = _defaults(reg)
    applied = set(get_applied_ids(reg))
    proj = load_project()
    vocab = proj.get("vocabulary") if isinstance(proj.get("vocabulary"), dict) else {}
    saved = vocab.get("rastrello_enabled")
    if not isinstance(saved, list) or not saved:
        cleaned = list(dict.fromkeys([*defaults, *sorted(applied)]))
    else:
        cleaned = [str(x) for x in saved if str(x) in allowed]
        # sticky: non si possono spegnere filtri gia' applicati al dizionario
        for a in applied:
            if a not in cleaned:
                cleaned.append(a)
        if str(vocab.get("rastrello_schema") or "") != schema_version:
            seen = set(cleaned)
            for d in defaults:
                if d not in seen:
                    cleaned.append(d)
                    seen.add(d)
            vocab = dict(vocab)
            vocab["rastrello_enabled"] = cleaned
            vocab["rastrello_schema"] = schema_version
            if applied:
                vocab["rastrello_applied"] = sorted(applied)
            proj["vocabulary"] = vocab
            save_project(proj)
    return cleaned


def save_enabled(reg: dict[str, Any], enabled_ids: list[str] | None, schema_version: str) -> dict[str, Any]:
    allowed = _allowed(reg)
    applied = set(get_applied_ids(reg))
    cleaned = [str(x) for x in (enabled_ids or []) if str(x) in allowed]
    for a in sorted(applied):
        if a not in cleaned:
            cleaned.append(a)
    proj = load_project()
    vocab = dict(proj.get("vocabulary") or {})
    vocab["rastrello_enabled"] = cleaned
    vocab["rastrello_schema"] = schema_version
    vocab["rastrello_applied"] = sorted(applied)
    proj["vocabulary"] = vocab
    save_project(proj)
    return {
        "ok": True,
        "rastrello_enabled": cleaned,
        "rastrello_applied": sorted(applied),
        "n": len(cleaned),
    }
