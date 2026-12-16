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


# Bozza e draft sono stati storici gia' ammessi dal gate sotto, se non c'e' staging.
# Il guard li elenca tra i bloccati: non devono diventare un nuovo divieto.
_HISTORICAL_DRAFT = frozenset({"bozza", "draft"})


def historical_draft_without_staging(row: dict[str, Any] | None) -> bool:
    """True solo per una bozza storica, senza campi che tengono il testo fuori dal libro."""
    if not isinstance(row, dict):
        return False
    if row.get("staging_lot") or row.get("production_allowed") is False or row.get("productive") is False:
        return False
    from studio.services.alias_staging_guard import canon

    saw = False
    for field in ("status", "preview_state"):
        val = row.get(field)
        if val is None:
            continue
        if not isinstance(val, str):
            return False
        folded = canon(val)
        if not folded:
            continue
        if folded not in _HISTORICAL_DRAFT:
            return False
        saw = True
    return saw


def staging_pool_reason(card: dict[str, Any] | None, phrase: dict[str, Any] | None) -> str:
    """Motivo di esclusione dal pool. Vuoto se il veto non scatta.

    Il genitore e' la frase persistita. Si guarda prima di lei, perche' il guard
    si ferma sullo stato della scheda e non arriverebbe al genitore in staging.
    """
    from studio.services.alias_staging_guard import block_reason

    parent = phrase if isinstance(phrase, dict) else None
    alias = card if isinstance(card, dict) else {}
    if parent is None:
        return block_reason(alias, None, require_source=True) or "MISSING_PARENT_OR_ALIAS"
    parent_reason = block_reason(parent)
    if parent_reason and not historical_draft_without_staging(parent):
        return parent_reason
    reason = block_reason(alias, parent, require_source=True)
    if reason and not historical_draft_without_staging(alias):
        return reason
    return ""


def alias_eligible_for_productive_pool(alias: dict[str, Any]) -> bool:
    """True = puo' alimentare Spezza/Mix produttivo.

    Lock Alias = protezione da riscrittura/cascata, NON approvazione editoriale.
    REJECTED / SOSPESO_BLACK restano non eleggibili anche se locked.
    Il guard e' un veto, non un'autorizzazione.
    """
    from studio.services.alias_staging_guard import block_reason

    if block_reason(alias) and not historical_draft_without_staging(alias):
        return False
    status = str(alias.get("status") or "")
    if status in ("SOSPESO_BLACK", "REJECTED", "RIFIUTATO", "CANDIDATO", "AI_PROPOSED", "STAGING"):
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