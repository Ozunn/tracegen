"""Unificazione letture: transition(s,w) considera TUTTE le letture pertinenti."""
from __future__ import annotations

from lmp.morph_map import parse_morphit_tag


def readings_from_morph(morph_rows: list[dict]) -> list[dict]:
    out = []
    for i, m in enumerate(morph_rows):
        traits = parse_morphit_tag(m.get("tag") or "")
        out.append({
            "reading_id": f"r{i}:{m.get('lemma')}:{m.get('tag')}",
            "lemma": m.get("lemma"),
            "tag": m.get("tag"),
            "traits": traits,
        })
    return out


def transition(state: dict, word: str, readings: list[dict]) -> dict:
    """
    state: obblighi aperti (es. needs_noun, needs_imperative_object...).
    Ogni lettura produce zero o piu' stati; conflitto elimina solo quella lettura.
    """
    produced = []
    excluded = []
    for r in readings:
        traits = r.get("traits") or {}
        upos = traits.get("morphology.upos")
        mood = traits.get("morphology.mood")
        st = dict(state)
        st_obs = list(st.get("obligations") or [])
        # esclusioni contestuali
        if st.get("require_upos") and upos and upos != st["require_upos"]:
            excluded.append({"reading_id": r["reading_id"], "reason": "upos_conflict"})
            continue
        if st.get("require_mood") and mood and mood != st["require_mood"]:
            excluded.append({"reading_id": r["reading_id"], "reason": "mood_conflict"})
            continue
        # effetti
        new_obs = list(st_obs)
        opened = []
        closed = []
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
        if upos == "VERB" and mood == "Ind":
            opened.append("indicative_clause")
        produced.append({
            "word": word,
            "reading_id": r["reading_id"],
            "lemma": r.get("lemma"),
            "upos": upos,
            "mood": mood,
            "opened": opened,
            "closed": closed,
            "obligations_residual": new_obs,
            "status": "OK",
        })
    return {
        "input_state": state,
        "word": word,
        "readings_considered": len(readings),
        "transitions": produced,
        "excluded_readings": excluded,
        "NOTE": "non fondere letture; non fermarsi alla prima utile",
    }


def demo_cura(morph_rows: list[dict]) -> dict:
    rs = readings_from_morph(morph_rows)
    a = transition({"obligations": ["needs_noun"]}, "cura", rs)
    b = transition({"obligations": ["needs_verb"], "require_mood": "Imp"}, "cura", rs)
    return {
        "readings_n": len(rs),
        "as_noun_context": a,
        "as_imperative_context": b,
        "different_outcomes": a["transitions"] != b["transitions"],
        "preserves_multiple_readings": len(rs) > 1,
    }
