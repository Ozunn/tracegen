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
    # Porte Morph OBSERVED (solo fatti noti; niente inventare UNKNOWN)
    doors = {
        k: {"status": "OBSERVED", "value": v}
        for k, v in sorted(observed.items())
    }
    from studio.services import lmp_valence as LVAL

    valence = LVAL.valence_for_token(
        {
            "form": form,
            "tags": list(tags or []),
            "lemmas": list(lemmas or []),
            "lmp_upos": sorted(upos_set) if upos_set else [],
        }
    )
    return {
        "lmp_observed_n": len(observed),
        "lmp_upos": sorted(upos_set) if upos_set else [],
        "lmp_ready": ready,
        "lmp_note": "morph_observed" if ready else "morph_no_upos_unknown_not_pass",
        "lmp_doors_morph": doors,
        "lmp_valence": valence,
        "form": form,
    }


def mix_token_ok(token: dict[str, Any], *, role: str | None = None) -> bool:
    """Pool Mix: lmp_ready + (opz.) unifier ruolo. Pre-fase4 senza chiave = ammesso."""
    if "lmp_ready" not in token:
        return True
    if not bool(token.get("lmp_ready")):
        return False
    if not role:
        return True
    from studio.services import lmp_unifier as UNI

    return UNI.token_fits_role(token, role)
