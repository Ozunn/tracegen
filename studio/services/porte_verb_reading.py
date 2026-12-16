"""Scelta del verbo da giudicare. Non promuove una lettura a caso.

Il verbo finito serve per l'accordo. Se e' un modale seguito da un infinito,
la reggenza si misura sull'infinito lessicale, non sul modale.
Un infinito annidato in un soggetto con articolo non rende singolare il soggetto.
"""
from __future__ import annotations

MODALS = {"potere", "dovere", "volere", "sapere"}


def subject_number(text: str, tokens_of, morph, feat, phrase_number, singular, plural, skip) -> str:
    tokens = tokens_of(text)
    if not tokens:
        return ""
    head = tokens[0]
    if head in skip and len(tokens) > 1:
        head = tokens[1]
    if tokens[0] not in singular and tokens[0] not in plural:
        for row in morph(head):
            if row.get("upos") == "VERB" and feat(row.get("feats", ""), "VerbForm") == "Inf":
                if not any(item.get("upos") in {"NOUN", "PROPN"} for item in morph(head)):
                    return "sg"
    return phrase_number(text)


def lexical_verb(text: str, verb: dict | None, tokens_of, morph, feat) -> dict | None:
    if verb is None or verb.get("lemma") not in MODALS:
        return verb
    for token in tokens_of(text):
        if token == verb.get("token"):
            continue
        for row in morph(token):
            if row.get("upos") == "VERB" and feat(row.get("feats", ""), "VerbForm") == "Inf":
                copied = dict(verb)
                copied["modal"] = verb["lemma"]
                copied["lemma"] = row["lemma"]
                return copied
    return verb
