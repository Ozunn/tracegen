"""Unificatore HPSG-lite Studio (promosso da lab): multi-lettura, UNKNOWN≠PASS."""
from __future__ import annotations

from typing import Any

from studio.services.morph_map import parse_morphit_tag

_ROLE_UPOS = {
    "VERB": "VERB",
    "ADV": "ADV",
    "ADJ": "ADJ",
    "NOUN": "NOUN",
}


def readings_from_tags(
    tags: list[str],
    lemmas: list[str] | None = None,
) -> list[dict[str, Any]]:
    lemmas = list(lemmas or [])
    out: list[dict[str, Any]] = []
    for i, tag in enumerate(tags or []):
        traits = parse_morphit_tag(str(tag or ""))
        lem = lemmas[0] if len(lemmas) == 1 else (lemmas[i] if i < len(lemmas) else None)
        out.append(
            {
                "reading_id": f"r{i}:{lem or ''}:{tag}",
                "lemma": lem,
                "tag": tag,
                "traits": traits,
            }
        )
    return out


def transition(state: dict[str, Any], word: str, readings: list[dict[str, Any]]) -> dict[str, Any]:
    """Ogni lettura: conflitto elimina solo quella lettura (non tutta la parola)."""
    produced: list[dict[str, Any]] = []
    excluded: list[dict[str, Any]] = []
    for r in readings or []:
        traits = r.get("traits") or {}
        upos = traits.get("morphology.upos")
        mood = traits.get("morphology.mood")
        if isinstance(upos, list):
            upos = upos[0] if upos else None
        st_obs = list(state.get("obligations") or [])
        req_u = state.get("require_upos")
        if req_u and upos and upos != req_u:
            # AUX puo' soddisfare slot VERB del percorso se richiesto VERB
            if not (req_u == "VERB" and upos == "AUX"):
                excluded.append({"reading_id": r.get("reading_id"), "reason": "upos_conflict"})
                continue
        req_m = state.get("require_mood")
        if req_m and mood and mood != req_m:
            excluded.append({"reading_id": r.get("reading_id"), "reason": "mood_conflict"})
            continue
        new_obs = list(st_obs)
        opened: list[str] = []
        closed: list[str] = []
        if upos == "VERB" and mood == "Imp":
            opened.append("imperative_construction")
            if "needs_verb" in new_obs:
                new_obs.remove("needs_verb")
                closed.append("needs_verb")
        if upos == "NOUN":
            opened.append("nominal_construction")
            if "needs_noun" in new_obs:
                new_obs.remove("needs_noun")
                closed.append("needs_noun")
        if upos in {"VERB", "AUX"} and mood == "Ind":
            opened.append("indicative_clause")
        produced.append(
            {
                "word": word,
                "reading_id": r.get("reading_id"),
                "lemma": r.get("lemma"),
                "upos": upos,
                "mood": mood,
                "opened": opened,
                "closed": closed,
                "obligations_residual": new_obs,
                "status": "OK",
            }
        )
    return {
        "input_state": state,
        "word": word,
        "readings_considered": len(readings or []),
        "transitions": produced,
        "excluded_readings": excluded,
        "ok": len(produced) > 0,
    }


def token_fits_role(token: dict[str, Any], role: str) -> bool:
    """PASS solo se almeno una lettura Morph soddisfa require_upos del ruolo."""
    upos = _ROLE_UPOS.get(str(role or "").upper())
    if not upos:
        return False
    tags = [str(t) for t in (token.get("tags") or []) if t]
    if not tags:
        # senza tag: solo se lmp_ready e upos dichiarato sul token
        declared = token.get("lmp_upos") or []
        if isinstance(declared, str):
            declared = [declared]
        return upos in {str(x) for x in declared} or (
            upos == "VERB" and "AUX" in {str(x) for x in declared}
        )
    lemmas = list(token.get("lemmas") or [])
    rs = readings_from_tags(tags, lemmas)
    out = transition({"require_upos": upos}, str(token.get("form") or ""), rs)
    return bool(out.get("ok"))
