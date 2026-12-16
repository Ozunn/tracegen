"""Schede profilo sulle parole del pilota. Una coppia compatibile non prova la tripla."""
from __future__ import annotations

from typing import Any

from studio.services.oracle_d4_revb import _tokens, load

_STOP = {"il", "lo", "la", "i", "gli", "le", "un", "una", "di", "a", "da", "in", "con", "su", "per", "che", "non", "e"}


def _content(text: str) -> list[str]:
    found = []
    for token in _tokens(text):
        if len(token) > 2 and token not in _STOP and token not in found:
            found.append(token)
    return found


def summarize() -> dict[str, Any]:
    from studio.services.lmp_profile_card import profile_form
    from studio.services.lmp_valence import patterns_for_lemma

    words: list[str] = []
    seen: set[str] = set()
    for row in load()["rows"]:
        for token in _content(row["text"]):
            if token not in seen:
                seen.add(token)
                words.append(token)
    cards = []
    unknown = 0
    observed = 0
    for word in words:
        snap = profile_form(word)
        upos = "UNKNOWN"
        status = "UNKNOWN"
        lemma = word
        if snap.get("ok") is False:
            unknown += 1
        else:
            for door in snap.get("doors") or []:
                if door.get("field_id") == "morphology.upos":
                    upos = str(door.get("value") or "UNKNOWN")
                    status = str(door.get("status") or "UNKNOWN")
            for door in snap.get("doors") or []:
                if door.get("field_id") == "identity.lemma" and isinstance(door.get("value"), str):
                    lemma = str(door["value"])
            if status == "UNKNOWN" or upos in ("", "UNKNOWN"):
                unknown += 1
            else:
                observed += 1
        valence = "UNKNOWN"
        if upos in ("VERB", "AUX"):
            valence = "OSSERVATA" if patterns_for_lemma(lemma) else "UNKNOWN"
        cards.append({"form": word, "lemma": lemma, "upos": upos, "status": status, "valence": valence})
    return {
        "ok": True,
        "forms": len(cards),
        "observed": observed,
        "unknown": unknown,
        "cards": cards,
        "triple_note": "La scheda di due parole non dimostra che la frase di tre pezzi stia in piedi.",
        "philosophy": "NON_CERTIFICATA",
        "certified": False,
    }
