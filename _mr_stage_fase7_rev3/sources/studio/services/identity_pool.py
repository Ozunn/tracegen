"""Pool produttivo alias/identity — FREEZE senza purge (036 REV.A)."""
from __future__ import annotations

from typing import Any


def identity_status_for_alias(alias: dict[str, Any]) -> str:
    """Deriva stato identity senza cancellare dati."""
    explicit = str(alias.get("identity_status") or "").strip()
    if explicit:
        return explicit
    author = str(alias.get("author") or "")
    if author.startswith("identity_") and alias.get("not_certified"):
        return "IDENTITY_UNREVIEWED"
    return ""


def alias_eligible_for_productive_pool(alias: dict[str, Any]) -> bool:
    """True = puo' alimentare Spezza/Mix produttivo.

    Lock Alias = protezione da riscrittura/cascata, NON approvazione editoriale.
    REJECTED / SOSPESO_BLACK restano non eleggibili anche se locked.
    """
    status = str(alias.get("status") or "")
    if status in ("SOSPESO_BLACK", "REJECTED", "RIFIUTATO"):
        return False
    st = identity_status_for_alias(alias)
    if st == "IDENTITY_UNREVIEWED":
        return False
    if alias.get("locked"):
        # eccezione cascata / anti-riscrittura, non bypass identity rifiutata
        if st.startswith("IDENTITY_") and st not in {
            "IDENTITY_RETAINED_WITH_REASON",
            "",
        }:
            if st == "IDENTITY_UNREVIEWED":
                return False
        return True
    if st == "IDENTITY_RETAINED_WITH_REASON":
        return True
    if st.startswith("IDENTITY_") and st not in {
        "IDENTITY_UNREVIEWED",
        "IDENTITY_RETAINED_WITH_REASON",
    }:
        return False
    return True


def annotate_aliases_identity(proj: dict[str, Any]) -> int:
    """Scrive identity_status mancante su alias batch identity_* (non destructive)."""
    aliases = proj.get("aliases")
    if not isinstance(aliases, dict):
        return 0
    n = 0
    for row in aliases.values():
        if not isinstance(row, dict):
            continue
        if row.get("identity_status"):
            continue
        author = str(row.get("author") or "")
        if author.startswith("identity_") and row.get("not_certified"):
            row["identity_status"] = "IDENTITY_UNREVIEWED"
            n += 1
    return n