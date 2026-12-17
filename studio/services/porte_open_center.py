"""Centro aperto: l'oggetto finale resta nella terza tessera.

Un nome nudo dentro il centro lo occupa gia'. Una preposizione a/di/per
regge l'infinito solo se la testa nominale o aggettivale che la precede
e' in una reggenza dimostrata. consentire regge di, non a e non per, e
non lascia parole fra il verbo e di. I centri gia' stampati restano.
"""
from __future__ import annotations

import unicodedata

from studio.services.porte_argument_shape import ARTICLES, _FUSED
from studio.services.porte_constituent import (
    _CLITIC, _LOC, _MODAL, _SKIP, _adv, _can_prenominal, _cardinal, _finite, _has,
    _infinitive_end, _lemma, _nominal, _post_adj, _prep, _tail,
    closed_circumstance, closed_predicate, np_end,
)
from studio.services.porte_scale16 import split_enclitic

_LEAD = {"anche", "solo", "pure", "gia", "già", "proprio", "poi", "cosi", "così"}
_CAUSE = {"fare", "lasciare"}
_BRIDGE_PREP = {"a", "di", "per"}
# Reggenza dell'infinito retto da un nome o da un aggettivo. Non e' una lista di frasi.
_BRIDGE = {
    "motivo": {"per"}, "ragione": {"per"}, "occasione": {"per"}, "intervallo": {"per"},
    "possibilita": {"di"}, "condizione": {"di"}, "liberta": {"di"}, "voglia": {"di"},
    "desiderio": {"di"}, "coraggio": {"di"}, "invito": {"a"}, "modo": {"di"},
    "importanza": {"di"}, "bisogno": {"di"}, "tempo": {"per"}, "strada": {"per"},
    "spinta": {"per"}, "passo": {"per"}, "necessita": {"di"}, "volonta": {"di"},
    "spazio": {"per"}, "pausa": {"per"}, "momento": {"per"}, "parentesi": {"per"},
    "disposizione": {"a"}, "disponibile": {"a"},
}
# Superfici gia' nel libro. Non autorizzano tessere nuove con la stessa forma.
_LEGACY_D = {
    "considera la possibilita di",
    "chiedi di precisare",
}


def _key(text: str) -> str:
    plain = unicodedata.normalize("NFD", str(text).casefold())
    return "".join(ch for ch in plain if unicodedata.category(ch) != "Mn")


def _surface(tokens) -> str:
    return _key(" ".join(tokens))


def main_negation(tokens, morph=None) -> bool:
    """Il non del predicato sta prima del verbo, non in una subordinata."""
    del morph
    for token in tokens:
        if token == "non":
            return True
        if token not in _SKIP:
            return False
    return False


def _infinitive(token, morph, allow_ci: bool):
    if _has(token, morph, "VERB", "VerbForm=Inf"):
        if token.endswith("ci") and len(token) > 4 and not allow_ci:
            return ""
        return _lemma(token, morph)
    parts = split_enclitic([token], morph)
    if len(parts) == 2 and parts[1] == "ci" and allow_ci and _has(parts[0], morph, "VERB", "VerbForm=Inf"):
        return _lemma(parts[0], morph)
    return ""


def _verb_group(tokens, morph, allow_ci: bool):
    index = 0
    while index < len(tokens) and tokens[index] in _SKIP:
        index += 1
    if index < len(tokens) and tokens[index] in _CLITIC:
        if not (allow_ci and tokens[index] == "ci"):
            return "", index
        index += 1
    if index >= len(tokens) or not _finite(tokens[index], morph):
        return "", index
    lemma = _lemma(tokens[index], morph)
    index += 1
    if lemma in _MODAL:
        if index >= len(tokens):
            return "", index
        lexical = _infinitive(tokens[index], morph, allow_ci)
        if not lexical:
            return "", index
        index += 1
        if lexical in _CAUSE and index < len(tokens):
            caused = _infinitive(tokens[index], morph, False)
            if not caused:
                return "", index
            lexical = caused
            index += 1
        return lexical, index
    if lemma in _CAUSE and index < len(tokens):
        caused = _infinitive(tokens[index], morph, False)
        if caused:
            return caused, index + 1
    return lemma, index


def _stops(token, morph) -> bool:
    return _prep(token, morph) or token in _LOC or token in {"quando", "se", "mentre", "sebbene", "prima", "dopo"}


def _np_stop(tokens, index, morph, flex):
    """Nome con i suoi articoli e aggettivi. La preposizione successiva resta fuori."""
    if index >= len(tokens) or _stops(tokens[index], morph):
        return None
    if tokens[index] in ARTICLES or _cardinal(tokens[index], morph):
        index += 1
    while index < len(tokens) and not _stops(tokens[index], morph) and _can_prenominal(tokens, index, morph):
        index += 1
    if index >= len(tokens) or _stops(tokens[index], morph) or not _nominal(tokens[index], morph, flex):
        return None
    tags = {row.get("upos") for row in morph(tokens[index])}
    if "NOUN" not in tags and "PROPN" not in tags and index + 1 < len(tokens) and not _stops(tokens[index + 1], morph):
        if _nominal(tokens[index + 1], morph, flex):
            index += 1
    index += 1
    while index < len(tokens) and not _stops(tokens[index], morph):
        if _adv(tokens[index], morph) and index + 1 < len(tokens) and _post_adj(tokens[index + 1], morph):
            index += 2
            continue
        if not _post_adj(tokens[index], morph):
            break
        index += 1
    return index


def _pp_span(tokens, index, morph, flex):
    token = tokens[index]
    if not (_prep(token, morph) or token in _LOC):
        return None
    if index + 1 < len(tokens) and token in _BRIDGE_PREP and _infinitive(tokens[index + 1], morph, True):
        return None
    if index + 1 < len(tokens) and _infinitive(tokens[index + 1], morph, True):
        end = _infinitive_end(tokens, index + 1, morph, flex)
        if end is None or (tokens[end - 1] in ARTICLES):
            return None
        return end
    return _np_stop(tokens, index + 1, morph, flex)


def _adjuncts(tokens, morph, flex) -> bool:
    index = 0
    while index < len(tokens):
        token = tokens[index]
        beyond = tokens[index:index + 3] == ["al", "di", "là"] and index + 3 < len(tokens) and (tokens[index + 3] in _FUSED or tokens[index + 3] == "di")
        plain = tokens[index:index + 4] in (["al", "di", "là", "di"], ["al", "di", "la", "di"])
        if beyond or plain:
            end = _np_stop(tokens, index + 4, morph, flex)
            if end is None and beyond and tokens[index + 3] in _FUSED:
                end = _np_stop(tokens, index + 3, morph, flex)
            if end is None:
                return False
            index = end
            continue
        if tokens[index:index + 3] == ["di", "fronte", "a"] or tokens[index:index + 2] == ["davanti", "a"]:
            start = index + 3 if token == "di" else index + 2
            end = _np_stop(tokens, start, morph, flex)
            if end is None:
                return False
            index = end
            continue
        if token in {"quando", "se", "mentre", "sebbene", "prima", "dopo"}:
            return closed_circumstance(tokens[index:], morph, flex)
        if token in _LEAD or (_adv(token, morph) and not _prep(token, morph)):
            index += 1
            continue
        if _prep(token, morph) or token in _LOC:
            end = _pp_span(tokens, index, morph, flex)
            if end is None or end <= index:
                return False
            index = end
            continue
        return False
    return True


def open_transitive(tokens, morph, flex) -> bool:
    head, index = _verb_group(tokens, morph, False)
    return bool(head) and _adjuncts(tokens[index:], morph, flex)


def open_imperative(tokens, morph, flex) -> bool:
    from studio.services.porte_scale16 import _imperative
    if not tokens or not _imperative(tokens[0], morph):
        return False
    return _adjuncts(tokens[1:], morph, flex)


def keeps_nominal_slot(tokens, morph, flex) -> bool:
    return closed_predicate(tokens, morph) or open_transitive(tokens, morph, flex)


def _upos_lemma(token, morph, kind: str) -> str:
    for row in morph(token):
        if row.get("upos") == kind and row.get("lemma"):
            return _key(row["lemma"])
    return ""


def _bridge_governor(tokens, morph) -> str:
    noun = ""
    adjective = ""
    for token in tokens:
        found = _upos_lemma(token, morph, "NOUN")
        if found:
            noun = found
            adjective = ""
            continue
        if not noun:
            adjective = _upos_lemma(token, morph, "ADJ") or adjective
    return noun or adjective


def _bare_consentire(tokens, morph) -> bool:
    """Il verbo occupa tutto il centro, fino alla preposizione finale."""
    if len(tokens) < 2:
        return False
    head, index = _verb_group(tokens[:-1], morph, True)
    return head == "consentire" and index == len(tokens) - 1


def _consentire_di(tokens, morph) -> bool:
    return bool(tokens) and tokens[-1] == "di" and _bare_consentire(tokens, morph)


def open_bridge(tokens, morph, flex) -> bool:
    if len(tokens) < 3 or tokens[-1] not in _BRIDGE_PREP:
        return False
    body = tokens[:-1]
    head, index = _verb_group(body, morph, True)
    if not head or not _tail(body, index, morph, flex):
        return False
    governor = _bridge_governor(body[index:], morph)
    return tokens[-1] in _BRIDGE.get(governor, ())


def nominal_center(tokens, morph, flex, lemmas) -> bool:
    from studio.services.porte_contract import _verbal
    if closed_predicate(tokens, morph):
        return _verbal(tokens, morph, lemmas)
    head, index = _verb_group(tokens, morph, False)
    if not head or head not in set(lemmas or []) or not _adjuncts(tokens[index:], morph, flex):
        return False
    return True


def imperative_center(tokens, morph, flex, lemmas) -> bool:
    from studio.services.porte_contract import _verbal
    if _surface(tokens) in _LEGACY_D:
        return _verbal(tokens, morph, lemmas, imperative=True)
    if not open_imperative(tokens, morph, flex):
        return False
    return _verbal(tokens, morph, lemmas, imperative=True)


def infinitive_bridge(tokens, morph, flex, lemmas) -> bool:
    from studio.services.porte_contract import _verbal
    known = set(lemmas or [])
    if _consentire_di(tokens, morph):
        return "consentire" in known
    old = bool(tokens) and tokens[-1] == "a" and closed_predicate(tokens[:-1], morph) and _verbal(tokens, morph, lemmas)
    if old and not _bare_consentire(tokens, morph):
        return True
    head, index = _verb_group(tokens[:-1], morph, True) if tokens else ("", 0)
    if not head or head not in known or not open_bridge(tokens, morph, flex):
        return False
    del index
    return True


def bridge_formal(tokens, morph, flex) -> bool:
    if _consentire_di(tokens, morph):
        return True
    old = bool(tokens) and tokens[-1] == "a" and closed_predicate(tokens[:-1], morph)
    if old and _bare_consentire(tokens, morph):
        old = False
    return old or open_bridge(tokens, morph, flex)


def d_gap(verb, triangle: str) -> str:
    if verb is None or verb.get("mood") != "Imp":
        return "imperativo"
    from studio.services.oracle_porte_verify import _flex, _morph, _tokens
    tokens = _tokens(triangle)
    if _surface(tokens) in _LEGACY_D or open_imperative(tokens, _morph, _flex):
        return ""
    return "predicato"
