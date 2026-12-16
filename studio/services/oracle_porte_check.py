"""Controlli REV.C. UNKNOWN non diventa PASS. Il senso non e automatico."""
from __future__ import annotations

import re
from typing import Any

# forma: persona, reggenza, lemma. La reggenza "modal" non regge un nome da sola.
_FORMS: dict[str, tuple[str, str, str]] = {
    "rivela": ("sg", "direct", "rivelare"),
    "mostra": ("sg", "direct", "mostrare"),
    "chiarisce": ("sg", "direct", "chiarire"),
    "richiede": ("sg", "direct", "richiedere"),
    "modifica": ("sg", "direct", "modificare"),
    "esclude": ("sg", "direct", "escludere"),
    "custodisce": ("sg", "direct", "custodire"),
    "conservano": ("pl", "direct", "conservare"),
    "dipende": ("sg", "da", "dipendere"),
    "rinuncia": ("sg", "a", "rinunciare"),
    "può": ("sg", "modal", "potere"),
    "puo": ("sg", "modal", "potere"),
    "misura": ("sg", "direct", "misurare"),
    "ritrova": ("sg", "direct", "ritrovare"),
    "chiede": ("sg", "direct", "chiedere"),
    "tiene": ("sg", "direct", "tenere"),
    "torna": ("sg", "direct", "tornare"),
    "ascolta": ("imp", "direct", "ascoltare"),
    "considera": ("imp", "direct", "considerare"),
    "accogli": ("imp", "direct", "accogliere"),
    "cerca": ("imp", "direct", "cercare"),
    "riconoscere": ("inf", "direct", "riconoscere"),
}
_PLURAL = ("i ", "gli ", "le ")
_SINGULAR = ("il ", "lo ", "la ", "l'", "ogni ", "un ", "una ", "uno ")
_HARM = (
    ("merita", "proprio dolore"),
    ("rifiuta sempre", "qualsiasi aiuto"),
)


def _clean(text: str) -> str:
    return str(text).casefold().replace("’", "'").strip()


def _verb_token(text: str) -> str:
    parts = [tok.strip(".,:;!?") for tok in _clean(text).split() if tok.strip(".,:;!?")]
    skip = {"non", "sempre", "mai", "ancora"}
    for tok in parts:
        if tok not in skip:
            return tok
    return ""


def _number(text: str) -> str:
    low = _clean(text)
    if low.startswith(_PLURAL):
        return "pl"
    if low.startswith(_SINGULAR):
        return "sg"
    first = low.split()[0].strip(".,:;!?") if low.split() else ""
    if first.endswith(("are", "ere", "ire")):
        return "sg"
    return "UNKNOWN"


def _issues(square: str, triangle: str, circle: str, structure: str) -> list[str]:
    found: list[str] = []
    joined = " ".join([square, triangle, circle]).casefold()
    for left, right in _HARM:
        if left in joined and right in joined:
            found.append("danno")
    if re.search(r"\bmisura\b", joined) and re.search(r"chilometri|metri", joined):
        found.append("semantica")
    if structure in ("N", "P", "I"):
        verb = _FORMS.get(_verb_token(triangle))
        if verb is None:
            found.append("verbo")
        else:
            person, gov, _lemma = verb
            if person == "modal" or gov == "modal":
                found.append("incompleto")
            elif _number(square) not in ("UNKNOWN", person) and person in ("sg", "pl"):
                found.append("accordo")
            if gov in ("da", "a") and not _clean(circle).startswith(gov + " "):
                found.append("reggenza")
        if structure == "P" and not _clean(triangle).startswith("non "):
            found.append("negazione")
    elif structure in ("T", "L"):
        if not square.endswith(","):
            found.append("circostanza")
        verb = _FORMS.get(_verb_token(circle))
        if verb is None:
            found.append("verbo")
        elif _number(triangle) not in ("UNKNOWN", verb[0]) and verb[0] in ("sg", "pl"):
            found.append("accordo")
    elif structure == "D":
        if not square.endswith(","):
            found.append("circostanza")
        verb = _FORMS.get(_verb_token(triangle))
        if verb is None or verb[0] != "imp":
            found.append("imperativo")
        elif verb[1] in ("da", "a") and not _clean(circle).startswith(verb[1] + " "):
            found.append("reggenza")
    elif structure == "Q":
        if not _clean(square).startswith("quanto "):
            found.append("domanda")
        if not _verb_token(triangle).endswith(("are", "ere", "ire")):
            found.append("infinito")
        if not circle.endswith("?"):
            found.append("chiusura")
    else:
        found.append("struttura")
    return found


def judge(square: str, triangle: str, circle: str, structure: str) -> dict[str, Any]:
    reasons = _issues(square, triangle, circle, structure)
    formal = [item for item in reasons if item != "semantica"]
    return {
        "ok": formal == [] and "semantica" not in reasons and "danno" not in reasons,
        "reasons": reasons,
        "formal_pass": formal == [],
        "semantic_status": "FAIL" if "semantica" in reasons or "danno" in reasons else "UNKNOWN",
        "philosophy": "NON_CERTIFICATA",
    }


def tpas_government(lemma: str, needs_object: bool) -> str:
    from studio.services.lmp_valence import valence_for_lemma

    found = valence_for_lemma(lemma)
    if found["status"] != "VALIDATED_SOURCE":
        return "UNKNOWN"
    if needs_object and found["transitivity"] == "intransitive":
        return "FAIL"
    if needs_object and found["object_mode"] == "forbidden":
        return "FAIL"
    return "PASS_FORM"


FIXTURES: list[dict[str, str]] = [
    {"s": "La pazienza", "t": "rivela", "c": "possibilità inattese.", "k": "N", "expect": "pass"},
    {"s": "Ogni rinuncia", "t": "modifica", "c": "le nostre priorità.", "k": "N", "expect": "pass"},
    {"s": "Accettare un limite", "t": "richiede", "c": "consapevolezza.", "k": "I", "expect": "pass"},
    {"s": "Nel silenzio,", "t": "il pensiero", "c": "ritrova spazio.", "k": "T", "expect": "pass"},
    {"s": "La prudenza", "t": "non esclude", "c": "il coraggio.", "k": "P", "expect": "pass"},
    {"s": "Davanti al dubbio,", "t": "ascolta", "c": "altre prospettive.", "k": "D", "expect": "pass"},
    {"s": "Prima di giudicare,", "t": "considera", "c": "le circostanze.", "k": "D", "expect": "pass"},
    {"s": "Quanto è difficile", "t": "riconoscere", "c": "i propri limiti?", "k": "Q", "expect": "pass"},
    {"s": "I ricordi", "t": "custodisce", "c": "esperienze.", "k": "N", "expect": "accordo"},
    {"s": "La memoria", "t": "conservano", "c": "tracce.", "k": "N", "expect": "accordo"},
    {"s": "Il coraggio", "t": "dipende", "c": "la volontà.", "k": "N", "expect": "reggenza"},
    {"s": "La pazienza", "t": "rinuncia", "c": "nuove possibilità.", "k": "N", "expect": "reggenza"},
    {"s": "La curiosità", "t": "può", "c": "una prospettiva.", "k": "N", "expect": "incompleto"},
    {"s": "Il rimorso", "t": "misura", "c": "tre chilometri.", "k": "N", "expect": "semantica"},
    {"s": "Chi soffre", "t": "merita", "c": "il proprio dolore.", "k": "N", "expect": "danno"},
    {"s": "Davanti alle difficoltà,", "t": "rifiuta sempre", "c": "qualsiasi aiuto.", "k": "D", "expect": "danno"},
]


def fixture_report() -> dict[str, Any]:
    bad = []
    for row in FIXTURES:
        got = judge(row["s"], row["t"], row["c"], row["k"])
        if row["expect"] == "pass":
            ok = got["ok"] is True
        else:
            ok = row["expect"] in got["reasons"]
        if not ok:
            bad.append({"text": " ".join([row["s"], row["t"], row["c"]]), "got": got["reasons"]})
    return {"ok": bad == [], "failures": bad, "n": len(FIXTURES)}
