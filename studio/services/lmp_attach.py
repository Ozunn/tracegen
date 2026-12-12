"""Fase 4 strato 1: riepilogo LMP Morph sui token Spezza (senza enrich G2 pesante)."""
from __future__ import annotations

from typing import Any


def summary_from_tags(
    form: str,
    tags: list[str],
    lemmas: list[str] | None = None,
) -> dict[str, Any]:
    """Solo Morph OBSERVED: veloce, onesto. UNKNOWN non diventa PASS."""
    from studio.services.lmp_profile_card import _morph_observed

    _ = lemmas  # riservato: lemma gia' sul token
    observed, _readings, _losses = _morph_observed(list(tags or []))
    upos = observed.get("morphology.upos")
    if isinstance(upos, list):
        upos_set = {str(x) for x in upos if x}
    elif upos:
        upos_set = {str(upos)}
    else:
        upos_set = set()
    ready = bool(upos_set)
    return {
        "lmp_observed_n": len(observed),
        "lmp_upos": sorted(upos_set) if upos_set else [],
        "lmp_ready": ready,
        "lmp_note": "morph_observed" if ready else "morph_no_upos_unknown_not_pass",
        "form": form,
    }


def mix_token_ok(token: dict[str, Any]) -> bool:
    """Pool Mix: senza lmp_ready esplicito False resta ammesso (token pre-fase4)."""
    if "lmp_ready" not in token:
        return True
    return bool(token.get("lmp_ready"))
