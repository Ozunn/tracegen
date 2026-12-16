"""Funzione del frammento intero. Non basta la prima lettura di un token.

Una parola puo essere nome e verbo. Se l'articolo chiude il gruppo
nominale, la lettura verbale non lo trasforma in predicato.
Due analisi complete sullo stesso pezzo restano un dubbio: non e un via libera.
Fonti: UD italiano (nsubj, obj, det) e schede T-PAS per gli argomenti.
"""
from __future__ import annotations

import re
from functools import lru_cache
from typing import Any

from studio.services import oracle_porte_verify as V

_TAILS = (
    "glielo", "gliela", "glieli", "gliele", "gliene", "mene", "tene", "cene",
    "vene", "melo", "mela", "telo", "tela", "selo", "sela", "mi", "ti", "si",
    "ci", "vi", "lo", "la", "li", "le", "ne", "gli",
)
_MODAL = {"potere", "dovere", "volere"}
_CAUSATIVE = {"fare", "lasciare"}
_ASPECTUAL = {"riuscire", "provare"}
_WORD = re.compile(r"[^\s]+")


def clear_cache() -> None:
    analyze.cache_clear()
    _readings.cache_clear()


def _feat(feats: str, name: str) -> str:
    return V._feat(feats, name)


@lru_cache(maxsize=8192)
def _readings(form: str) -> tuple[dict[str, str], ...]:
    if form == "un'":
        return ({
            "lemma": "uno",
            "upos": "DET",
            "feats": "Definite=Ind|Gender=Fem|Number=Sing|PronType=Art",
        },)
    if form == "l'":
        return ({
            "lemma": "il",
            "upos": "DET",
            "feats": "Definite=Def|Number=Sing|PronType=Art",
        },)
    found = tuple(V._morph(form))
    if found:
        return found
    for tail in _TAILS:
        if form.endswith(tail) and len(form) - len(tail) >= 4:
            stem = form[: -len(tail)]
            for guess in (stem + "e", stem, stem + "re"):
                found = tuple(V._morph(guess))
                if found:
                    return found
    return tuple()


def _explode(core: str) -> list[str]:
    low = core.casefold().replace("’", "'").replace("'", "'")
    if low.startswith("un'") and len(low) > 3:
        return ["un'", low[3:]]
    if low.startswith("l'") and len(low) > 2:
        return ["l'", low[2:]]
    return [low]


def _pieces(text: str) -> list[dict[str, Any]]:
    found = []
    for raw in _WORD.findall(V._clean(text)):
        core = raw
        punct = ""
        while core and core[-1] in ".,:;!?":
            punct = core[-1] + punct
            core = core[:-1]
        for form in _explode(core) if core else []:
            found.append({"kind": "word", "form": form, "readings": _readings(form)})
        if punct:
            found.append({"kind": "punct", "form": punct, "readings": tuple()})
    return found


def _upos(tok: dict[str, Any], name: str) -> list[dict[str, str]]:
    return [row for row in tok["readings"] if row["upos"] == name]


def _art(tok: dict[str, Any]) -> dict[str, str] | None:
    for row in _upos(tok, "DET"):
        if _feat(row["feats"], "PronType") == "Art":
            return row
    return None


def _poss(tok: dict[str, Any]) -> dict[str, str] | None:
    for row in _upos(tok, "DET"):
        if _feat(row["feats"], "Poss") == "Yes":
            return row
    return None


def _match(row: dict[str, str], gender: str, number: str) -> bool:
    got_g = _feat(row["feats"], "Gender")
    got_n = _feat(row["feats"], "Number")
    if gender and got_g and got_g != gender:
        return False
    if number and got_n and got_n != number:
        return False
    return True


def _noun(tok: dict[str, Any], gender: str, number: str) -> dict[str, str] | None:
    for row in _upos(tok, "NOUN") + _upos(tok, "PROPN"):
        if _match(row, gender, number):
            return row
    return None


def _adj(tok: dict[str, Any], gender: str, number: str) -> dict[str, str] | None:
    for row in _upos(tok, "ADJ"):
        if _match(row, gender, number):
            return row
    return None


def _only_adv(tok: dict[str, Any]) -> bool:
    rows = list(tok["readings"])
    return bool(rows) and all(row["upos"] == "ADV" for row in rows)


def _finite(tok: dict[str, Any]) -> dict[str, str] | None:
    for row in _upos(tok, "VERB") + _upos(tok, "AUX"):
        if _feat(row["feats"], "VerbForm") == "Fin" and _feat(row["feats"], "Mood") == "Ind":
            return row
    return None


def _infinitive(tok: dict[str, Any]) -> dict[str, str] | None:
    for row in _upos(tok, "VERB") + _upos(tok, "AUX"):
        if _feat(row["feats"], "VerbForm") == "Inf":
            return row
    return None


def _adp(tok: dict[str, Any]) -> bool:
    return bool(_upos(tok, "ADP"))


def _num(raw: str) -> str:
    return {"Sing": "sg", "Plur": "pl"}.get(raw, "")


def _boundary(pieces: list[dict[str, Any]]) -> str:
    marks = [tok["form"] for tok in pieces if tok["kind"] == "punct"]
    if not marks:
        return ""
    if len(marks) > 1 or marks[0] not in {".", "?", "!"}:
        return "internal"
    if pieces[-1]["kind"] != "punct":
        return "internal"
    return "final"


def _nominal(pieces: list[dict[str, Any]]) -> dict[str, Any] | None:
    words = [tok for tok in pieces if tok["kind"] == "word"]
    if not words:
        return None
    index = 0
    fillers = 0
    while index < len(words) and _only_adv(words[index]):
        fillers += 1
        index += 1
    while index < len(words) and _adp(words[index]):
        hopped = _pp(words, index)
        if hopped is None:
            break
        nxt, _particle = hopped
        if nxt < len(words) and _art(words[nxt]) is not None:
            fillers += 1
            index = nxt
            continue
        break
    if index >= len(words):
        return None
    from studio.services.oracle_porte_phrase import bare_noun, cio_phrase, fronted_noun, indef_row, inf_object, infinitive_noun, nominal_head, post_nominal, pre_nominal, prep_nominal, quantifier_art, relative_end, whoever_end

    index = quantifier_art(words, index)
    art = _art(words[index]) or indef_row(words, index)
    if art is None:
        return infinitive_noun(words) or cio_phrase(words) or bare_noun(words) or fronted_noun(words) or prep_nominal(words)
    gender = _feat(art["feats"], "Gender")
    number = _feat(art["feats"], "Number")
    index += 1
    if index < len(words) and _poss(words[index]) is not None:
        poss = _poss(words[index]) or {}
        if not _match(poss, gender, number):
            return None
        index += 1
    while index < len(words) and pre_nominal(words, index, gender, number):
        index += 1
    head = nominal_head(words, index, gender, number) if index < len(words) else None
    if head is None:
        return None
    blocked = []
    if _finite(words[index]) or any(_feat(row["feats"], "VerbForm") == "Fin" for row in _upos(words[index], "VERB")):
        blocked.append(words[index]["form"])
    index += 1
    index = post_nominal(words, index, gender, number, blocked)
    while index < len(words) and _adp(words[index]):
        index += 1
        if index < len(words) and _art(words[index]) is not None:
            inner = _art(words[index]) or {}
            gender_i = _feat(inner["feats"], "Gender")
            number_i = _feat(inner["feats"], "Number")
            index += 1
        else:
            gender_i = ""
            number_i = ""
        if index >= len(words):
            return None
        if whoever_end(words, index) or inf_object(words, index):
            index = len(words)
            continue
        if _poss(words[index]) is not None and index + 1 < len(words) and _noun(words[index + 1], gender_i, number_i) is not None:
            index += 1
        if _noun(words[index], gender_i, number_i) is None:
            if not _upos(words[index], "PRON"):
                return None
            index += 1
            continue
        if any(row["upos"] == "VERB" for row in words[index]["readings"]):
            blocked.append(words[index]["form"])
        index += 1
        index = post_nominal(words, index, gender_i, number_i, blocked)
    if relative_end(words, index) != len(words):
        return None
    return {
        "head": head.get("lemma") or "",
        "gender": gender,
        "number": _num(number),
        "person": "3",
        "fillers": fillers,
        "blocked_verbs": blocked,
    }


def _pp(words: list[dict[str, Any]], index: int) -> tuple[int, str] | None:
    if index >= len(words) or not _adp(words[index]):
        return None
    start = words[index]["form"]
    index += 1
    if index < len(words) and _infinitive(words[index]) is not None and start in {"a", "di", "per"}:
        return None
    gender = ""
    number = ""
    if index < len(words) and _art(words[index]) is not None:
        art = _art(words[index]) or {}
        gender = _feat(art["feats"], "Gender")
        number = _feat(art["feats"], "Number")
        index += 1
    if index >= len(words):
        return None
    noun = _noun(words[index], gender, number)
    if noun is None:
        return None
    particle = str(noun.get("lemma") or words[index]["form"])
    index += 1
    while index < len(words) and _adj(words[index], gender, number) is not None:
        index += 1
    return index, particle


def _predicate(pieces: list[dict[str, Any]]) -> dict[str, Any] | None:
    from studio.services.oracle_porte_phrase import adverbial, object_end

    words = [tok for tok in pieces if tok["kind"] == "word"]
    if not words:
        return None
    index = 0
    fillers = 0
    finite = None
    governor = ""
    wrapper = "none"
    expect_inf = False
    expect_a = False
    fallback = ""
    particles: list[str] = []
    while index < len(words):
        while index < len(words) and adverbial(words[index], finite is not None, expect_inf):
            fillers += 1
            index += 1
        if index >= len(words):
            break
        hopped = _pp(words, index)
        if hopped is not None and finite is None and not expect_inf:
            index, particle = hopped
            if particle == "volta":
                fillers += 1
            else:
                particles.append(particle)
            continue
        if expect_a and _adp(words[index]) and words[index]["form"] == "a":
            expect_a = False
            expect_inf = True
            index += 1
            continue
        if expect_inf and _infinitive(words[index]) is not None:
            inf = _infinitive(words[index]) or {}
            lemma = str(inf.get("lemma") or "")
            nxt = index + 1
            if lemma in _CAUSATIVE and nxt < len(words) and _infinitive(words[nxt]) is not None:
                fallback = lemma
                index += 1
                continue
            governor = lemma
            expect_inf = False
            index += 1
            continue
        if finite is None and _finite(words[index]) is not None:
            finite = _finite(words[index])
            lemma = str(finite.get("lemma") or "")
            index += 1
            if lemma in _MODAL:
                wrapper = "modal"
                expect_inf = True
            elif lemma in _CAUSATIVE:
                governor = lemma
                if index < len(words) and _infinitive(words[index]) is not None:
                    wrapper = "causative"
                    expect_inf = True
            elif lemma in _ASPECTUAL:
                wrapper = "aspectual"
                expect_a = True
                governor = lemma
            else:
                governor = lemma
            continue
        hopped = _pp(words, index)
        if hopped is not None:
            index, particle = hopped
            if particle == "volta":
                fillers += 1
            else:
                particles.append(particle)
            continue
        end = object_end(words, index, finite, expect_inf, expect_a)
        if end is not None:
            index = end
            continue
        return None
    if finite is None or expect_inf or expect_a or not governor:
        return None
    return {
        "head": governor,
        "governor": governor,
        "finite_lemma": str(finite.get("lemma") or ""),
        "wrapper": wrapper,
        "person": _feat(finite.get("feats") or "", "Person"),
        "number": _num(_feat(finite.get("feats") or "", "Number")),
        "mood": _feat(finite.get("feats") or "", "Mood"),
        "particles": particles,
        "fillers": fillers,
        "fallback": fallback,
        "blocked_verbs": [],
    }


@lru_cache(maxsize=4096)
def analyze(text: str) -> dict[str, Any]:
    pieces = _pieces(text)
    edge = _boundary(pieces)
    if edge == "internal":
        return {"function": "broken", "boundary": "internal", "text": V._clean(text)}
    nominal = _nominal(pieces)
    verbal = _predicate(pieces)
    closes = edge == "final"
    words = [tok for tok in pieces if tok["kind"] == "word"]
    bare = False
    if verbal and len(words) == 1:
        kinds = int(_finite(words[0]) is not None) + int(_noun(words[0], "", "") is not None)
        kinds += int(any(row["upos"] == "ADV" for row in words[0]["readings"]))
        bare = kinds > 1
    if (nominal and verbal) or bare:
        return {
            "function": "ambiguous",
            "boundary": edge,
            "closes": closes,
            "text": V._clean(text),
        }
    if nominal:
        return {"function": "nominal", "boundary": edge, "closes": closes, "text": V._clean(text), **nominal}
    if verbal:
        return {"function": "predicate", "boundary": edge, "closes": closes, "text": V._clean(text), **verbal}
    return {"function": "unknown", "boundary": edge, "closes": closes, "text": V._clean(text)}
