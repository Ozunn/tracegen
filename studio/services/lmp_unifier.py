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
            if "needs_object" in new_obs:
                new_obs.remove("needs_object")
                closed.append("needs_object")
        if upos in {"VERB", "AUX"} and mood == "Ind":
            opened.append("indicative_clause")
        # Valenza T-PAS (solo VALIDATED): apre obblighi; UNKNOWN non inventa
        if upos in {"VERB", "AUX"}:
            val = state.get("lmp_valence")
            if not isinstance(val, dict) and r.get("lemma"):
                from studio.services import lmp_valence as LVAL

                val = LVAL.valence_for_lemma(str(r.get("lemma") or ""))
            if isinstance(val, dict) and val.get("status") == "VALIDATED_SOURCE":
                for ob in val.get("obligations_open") or []:
                    ob_s = str(ob)
                    if ob_s and ob_s not in new_obs:
                        new_obs.append(ob_s)
                        opened.append(ob_s)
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


def compose_path(steps: list[dict[str, Any]]) -> dict[str, Any]:
    """Unifica un percorso Spezza/Mix (ruoli in ordine): obblighi residui = FAIL.

    UNKNOWN valenza non apre obblighi. Solo VALIDATED (es. needs_object) vincola.
    """
    state: dict[str, Any] = {"obligations": []}
    trace: list[dict[str, Any]] = []
    for i, step in enumerate(steps or []):
        role = str(step.get("role") or "").upper()
        upos = _ROLE_UPOS.get(role)
        if not upos:
            return {
                "ok": False,
                "reason": "unknown_role",
                "step": i,
                "role": role,
                "trace": trace,
                "obligations_residual": list(state.get("obligations") or []),
            }
        form = str(step.get("form") or "")
        tags = [str(t) for t in (step.get("tags") or []) if t]
        lemmas = list(step.get("lemmas") or [])
        if tags:
            rs = readings_from_tags(tags, lemmas)
        else:
            # lettura sintetica da lmp_upos dichiarato
            declared = step.get("lmp_upos") or [upos]
            if isinstance(declared, str):
                declared = [declared]
            rs = [
                {
                    "reading_id": f"decl:{form}",
                    "lemma": lemmas[0] if lemmas else form,
                    "tag": "",
                    "traits": {"morphology.upos": declared[0] if declared else upos},
                }
            ]
        st = {
            "obligations": list(state.get("obligations") or []),
            "require_upos": upos,
            "lmp_valence": step.get("lmp_valence"),
        }
        out = transition(st, form, rs)
        if not out.get("ok"):
            return {
                "ok": False,
                "reason": "no_compatible_reading",
                "step": i,
                "form": form,
                "role": role,
                "excluded": out.get("excluded_readings") or [],
                "trace": trace,
                "obligations_residual": list(state.get("obligations") or []),
            }
        produced = list(out.get("transitions") or [])
        best = min(
            produced,
            key=lambda t: len(t.get("obligations_residual") or []),
        )
        state = {"obligations": list(best.get("obligations_residual") or [])}
        trace.append(best)
    residual = list(state.get("obligations") or [])
    return {
        "ok": len(residual) == 0,
        "reason": "" if not residual else "obligations_residual",
        "obligations_residual": residual,
        "trace": trace,
        "steps_n": len(trace),
    }
