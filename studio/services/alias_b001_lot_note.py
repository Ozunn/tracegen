"""Nota Spezza del lotto in attesa. Non promuove il metro a contratto."""
from __future__ import annotations

from typing import Any

from studio.services.metro_clause import measure_sentence
from studio.services.metro_safety import annotate
from studio.services.oracle_porte_context import _pieces

_LABELS = {
    "TRAILING_ARTICLE": "articolo finale",
    "EXPLICIT_SUBJECT_PERSON_NUMBER_MISMATCH": "accordo io/tu",
    "FULL_CONTRACT_NOT_PROVEN": "contratto non provato",
    "EMPTY_INPUT": "contratto non provato",
}


def reason_labels(reasons: list[Any]) -> list[str]:
    found: list[str] = []
    seen: set[str] = set()
    for item in reasons:
        text = str(item)
        if text.startswith("UNRESOLVED_TOKEN"):
            label = "token senza letture"
        else:
            label = _LABELS.get(text, "")
        if label and label not in seen:
            seen.add(label)
            found.append(label)
    return found


def diagnose_sentence(text: str) -> dict[str, Any]:
    """Metro storico accanto al veto. Mai un passaggio formale di produzione."""
    raw = measure_sentence(text)
    diag = annotate(raw, _pieces(text))
    formal = str(diag.get("production_formal") or "UNKNOWN")
    if formal not in {"FAIL", "UNKNOWN"}:
        formal = "UNKNOWN"
    reasons = [str(item) for item in (diag.get("production_reasons") or [])]
    return {
        "heuristic_formal": diag.get("heuristic_formal", raw.get("formal")),
        "production_formal": formal,
        "production_admitted": False,
        "production_reasons": reasons,
        "labels": reason_labels(reasons),
        "contract_verified": False,
    }


def lot_preview_extra(text: str, note: str, recomposes: bool) -> dict[str, Any]:
    diag = diagnose_sentence(text)
    contract = False
    labels = list(diag["labels"])
    extra = " Taglio da revisionare."
    if recomposes:
        extra += " Proposta completa."
    if labels:
        extra += " Motivo: " + ", ".join(labels) + "."
    return {
        "staging_note": str(note) + extra,
        "review_label": "Taglio da revisionare" if not contract else "Contratto verificato",
        "proposal_complete": bool(recomposes),
        "contract_verified": contract,
        "needs_review": True,
        "production_formal": diag["production_formal"],
        "production_admitted": False,
    }
