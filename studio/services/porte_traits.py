"""Tratti del pezzo. Un'analisi possibile non basta se ne resta un'altra.

L'accordo si fa dentro il gruppo nominale. Un nome che e' anche aggettivo,
senza articolo, non viene promosso. La negazione dopo il verbo non e' un predicato.
"""
from __future__ import annotations

from studio.services.porte_argument_shape import ARTICLES, _FUSED, _PREPS
from studio.services.porte_constituent import (
    _finite, _has, _lemma, closed_complement, closed_predicate, closed_subject,
)

_COPULA = {"essere", "restare", "sembrare", "diventare", "rimanere", "parere"}
_PRONOUN = {"ciò", "quello", "quella", "quelli", "quelle"}


def _feat(feats: str, name: str) -> str:
    for part in (feats or "").split("|"):
        if part.startswith(name + "="):
            return part.split("=", 1)[1]
    return ""


def _numbers(token, morph, kinds):
    found = set()
    for row in morph(token):
        if row.get("upos") in kinds:
            number = {"Sing": "sg", "Plur": "pl"}.get(_feat(row.get("feats") or "", "Number"), "")
            if number:
                found.add(number)
    return found


def _tags(token, morph):
    return {row.get("upos") for row in morph(token)}


def np_conflict(tokens, morph) -> bool:
    """Articolo, nome e aggettivo dello stesso gruppo non possono discordare."""
    if not tokens:
        return False
    rest = list(tokens)
    article = set()
    if rest[0] in ARTICLES:
        article = _numbers(rest[0], morph, {"DET"})
        rest = rest[1:]
    body = []
    for token in rest:
        if token in _PREPS or token in _FUSED:
            break
        body.append(token)
    head = ""
    for token in body:
        if "NOUN" in _tags(token, morph) or "PROPN" in _tags(token, morph):
            head = token
            break
    if not head:
        return False
    head_n = _numbers(head, morph, {"NOUN", "PROPN"})
    if article and head_n and article.isdisjoint(head_n):
        return True
    for token in body:
        if token == head:
            continue
        adj = _numbers(token, morph, {"ADJ"})
        if adj and head_n and adj.isdisjoint(head_n):
            return True
    return False


def object_status(tokens, morph, flex) -> str:
    """PASS se il complemento e' un oggetto ordinario. UNKNOWN se l'analisi non e' unica."""
    if not closed_complement(tokens, morph, flex):
        return "FAIL"
    if not tokens or tokens[0] in ARTICLES or tokens[0] in _PREPS or tokens[0] in _FUSED:
        return "PASS"
    if any(token in _PRONOUN for token in tokens) and "ADJ" in _tags(tokens[0], morph):
        return "UNKNOWN"
    for token in tokens:
        if token in _PREPS or token in _FUSED:
            if token == "da" and any("ADJ" in _tags(item, morph) and "NOUN" in _tags(item, morph) for item in tokens):
                return "UNKNOWN"
            break
        tags = _tags(token, morph)
        if "NOUN" in tags or "PROPN" in tags:
            return "PASS"
    return "PASS"


def _head(text: str, tokens_of) -> str:
    for token in tokens_of(text):
        if token not in ARTICLES and token not in _PREPS and token not in _FUSED:
            return token
    return ""


def adjust_semantic(semantic: str, lemma: str, subject: str, complement: str, subject_types: list, tokens_of) -> str:
    """Un oggetto tipato non prova il frame se il soggetto non e' nello stesso schema."""
    frames = {"innaffiare": ({"giardiniere"}, {"pianta", "piante"})}
    pair = frames.get(str(lemma or ""))
    if pair is not None:
        subjects, objects = pair
        if _head(subject, tokens_of) in subjects and _head(complement, tokens_of) in objects:
            return "SEMANTIC_PASS"
        return "SEMANTIC_UNKNOWN"
    if semantic != "SEMANTIC_PASS":
        return semantic
    specific = [item for item in subject_types if item and item != "Anything"]
    if not specific:
        return "SEMANTIC_UNKNOWN"
    from studio.services import oracle_porte_tpas as Cards
    known = Cards.word_types(_head(subject, tokens_of))
    if not known:
        return "SEMANTIC_UNKNOWN"
    if known.intersection(specific):
        return "SEMANTIC_PASS"
    if known.isdisjoint(specific):
        return "SEMANTIC_FAIL"
    return "SEMANTIC_UNKNOWN"


def literal_frame(lemma: str, subject: str, complement: str, tokens_of) -> str:
    """PASS se testa soggetto e oggetto sono nel microdominio. MISS se il verbo c'e' ma le teste no."""
    frames = {
        "innaffiare": ({"giardiniere"}, {"pianta", "piante"}),
    }
    pair = frames.get(str(lemma or ""))
    if pair is None:
        return ""
    subjects, objects = pair
    heads = tokens_of(subject)
    object_heads = tokens_of(complement)
    subject_head = next((token for token in heads if token not in ARTICLES), "")
    object_head = next((token for token in reversed(object_heads) if token not in ARTICLES and token not in _PREPS), "")
    if subject_head in subjects and object_head in objects:
        return "PASS"
    return "MISS"


def property_result(row: dict, witness: dict) -> str:
    """Il verdetto atteso misura una proprieta', non l'ammissione della frase."""
    prop = str(witness.get("property") or "")
    expected = str(witness.get("expected") or "")
    reasons = row.get("formal_reasons") or []
    if prop == "formal":
        return str(row.get("formal") or "")
    if prop == "reggenza":
        return "FAIL" if "reggenza" in reasons else "PASS"
    if prop in {"accordo_np", "accordo"}:
        return "FAIL" if "accordo" in reasons else "PASS"
    if prop == "modal_lexical":
        return "PASS" if row.get("lemma") not in {"", "potere", "dovere", "volere", "sapere"} else "FAIL"
    if prop == "predicate":
        return "FAIL" if "predicato" in reasons else "PASS"
    if prop == "constituent":
        return "FAIL" if "costituente" in reasons else "PASS"
    if prop == "mood":
        return "FAIL" if "imperativo" in reasons else "PASS"
    if prop == "literal_frame":
        return "PASS" if row.get("semantic") == "SEMANTIC_TYPED_PASS" else "FAIL"
    if prop == "editorial_metaphor":
        review = "EDITORIAL_REVIEW" in (row.get("editorial") or [])
        return "REVIEW" if review and row.get("semantic") != "SEMANTIC_TYPED_PASS" else "FAIL"
    if expected == "NOT_POSITIVE_WITHOUT_EVIDENCE":
        return "NOT_POSITIVE_WITHOUT_EVIDENCE" if row.get("semantic") != "SEMANTIC_TYPED_PASS" else "PASS"
    if prop in {"nominal_context", "adjectival_context", "relative_context", "structure", "argument_shape", "scope"}:
        return "PASS" if row.get("formal") == "FORMAL_PASS" else "FAIL"
    return "FAIL"


def function_only(tokens) -> bool:
    from studio.services.porte_constituent import _CLITIC, _SKIP
    return bool(tokens) and all(token in _SKIP or token in _CLITIC for token in tokens)


def note_nominal(reasons, unknown, square, triangle, circle, verb, tokens_of, morph, flex) -> None:
    subject = tokens_of(square)
    predicate = tokens_of(triangle)
    complement = tokens_of(circle)
    if not closed_subject(subject, morph, flex):
        reasons.append("costituente")
    elif np_conflict(subject, morph):
        reasons.append("accordo")
    if not closed_predicate(predicate, morph):
        if function_only(predicate) or (verb is not None):
            reasons.append("predicato")
    if not closed_complement(complement, morph, flex):
        reasons.append("costituente")
    elif object_status(complement, morph, flex) == "UNKNOWN":
        unknown.append("testa")
    from studio.services.porte_constituent import subject_person
    person = subject_person(subject, morph, flex)
    if verb is not None and verb.get("person") and person and verb["person"] != person:
        reasons.append("accordo")


def _finite_token(tokens, morph):
    for token in tokens:
        if _finite(token, morph):
            return token
    return ""


def judge_special(structure, square, triangle, circle, tokens_of, morph, flex):
    """Strutture che non sono nome-verbo-oggetto. None se non e' una di queste."""
    name = str(structure or "")
    if name not in {"FLEX", "NP_V_A_INF", "IMP_BEFORE_INF"}:
        return None
    subject = tokens_of(square)
    middle = tokens_of(triangle)
    end = tokens_of(circle)
    reasons = []
    unknown = []
    lemma = ""
    if name == "FLEX":
        finite = _finite_token(middle, morph)
        lemma = _lemma(finite, morph) if finite else ""
        adjective = [token for token in middle if token != finite]
        if not closed_subject(subject, morph, flex) or np_conflict(subject, morph):
            reasons.append("costituente" if not closed_subject(subject, morph, flex) else "accordo")
        if lemma not in _COPULA or len(adjective) != 1 or "ADJ" not in _tags(adjective[0], morph):
            reasons.append("predicativo")
        if not end or end[0] not in _PREPS and end[0] not in _FUSED:
            reasons.append("reggenza")
    elif name == "NP_V_A_INF":
        finite = _finite_token(middle, morph)
        lemma = _lemma(finite, morph) if finite else ""
        if not closed_subject(subject, morph, flex):
            reasons.append("costituente")
        if not finite or middle[-1] != "a":
            reasons.append("predicato")
        if not end or not _has(end[0], morph, "VERB", "VerbForm=Inf"):
            reasons.append("infinito")
    else:
        finite = _finite_token(subject, morph)
        lemma = _lemma(finite, morph) if finite else ""
        imperative = finite and any(
            row.get("upos") == "VERB" and "Mood=Imp" in (row.get("feats") or "")
            for row in morph(finite)
        )
        if not imperative:
            reasons.append("imperativo")
        if middle != ["prima", "di"]:
            reasons.append("circostanza")
        if not end or not _has(end[0], morph, "VERB", "VerbForm=Inf"):
            reasons.append("infinito")
    formal = "FORMAL_FAIL" if reasons else ("FORMAL_UNKNOWN" if unknown else "FORMAL_PASS")
    return {
        "formal": formal,
        "formal_reasons": reasons,
        "unknown_reasons": unknown,
        "semantic": "SEMANTIC_UNKNOWN",
        "semantic_reason": "FRAME_MISSING",
        "typed": False,
        "editorial": ["EDITORIAL_REVIEW"],
        "mood": "",
        "tpas_patterns": 0,
        "lemma": lemma,
        "morph_used": bool(lemma),
        "printable": False,
        "semantic_scope": "testa_del_complemento",
    }
