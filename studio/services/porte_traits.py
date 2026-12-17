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


def _genders(token, morph, kinds):
    found = set()
    for row in morph(token):
        if row.get("upos") in kinds:
            gender = _feat(row.get("feats") or "", "Gender")
            if gender in {"Masc", "Fem"}:
                found.add(gender)
    return found


def _tags(token, morph):
    return {row.get("upos") for row in morph(token)}


def agreement_state(tokens, morph) -> str:
    """PASS solo se numero e genere sono noti e concordano. FAIL se discordano."""
    if not tokens:
        return ""
    rest = list(tokens)
    article_n = set()
    article_g = set()
    if rest[0] in ARTICLES:
        article_n = _numbers(rest[0], morph, {"DET"})
        article_g = _genders(rest[0], morph, {"DET"})
        rest = rest[1:]
    body = []
    for index, token in enumerate(rest):
        nxt = rest[index + 1] if index + 1 < len(rest) else ""
        if token in _PREPS or token in _FUSED:
            break
        tags = _tags(token, morph)
        nxt_tags = _tags(nxt, morph) if nxt else set()
        adverb = "ADV" in tags and "NOUN" not in tags and "PROPN" not in tags
        if adverb and (nxt in _PREPS or nxt in _FUSED or nxt in ARTICLES or "ADJ" in nxt_tags or "ADV" in nxt_tags):
            continue
        body.append(token)
    head = ""
    for token in body:
        if "NOUN" in _tags(token, morph) or "PROPN" in _tags(token, morph):
            head = token
            break
    if not head:
        return ""
    head_n = _numbers(head, morph, {"NOUN", "PROPN"})
    head_g = _genders(head, morph, {"NOUN", "PROPN"})
    if article_n and head_n and article_n.isdisjoint(head_n):
        return "FAIL"
    if article_g and head_g and article_g.isdisjoint(head_g):
        return "FAIL"
    for token in body:
        if token == head:
            continue
        adj_n = _numbers(token, morph, {"ADJ"})
        adj_g = _genders(token, morph, {"ADJ"})
        if adj_n and head_n and adj_n.isdisjoint(head_n):
            return "FAIL"
        if adj_n and article_n and adj_n.isdisjoint(article_n):
            return "FAIL"
        if adj_g and head_g and adj_g.isdisjoint(head_g):
            return "FAIL"
        if adj_g and article_g and adj_g.isdisjoint(article_g):
            return "FAIL"
    if article_n and not head_n:
        return "PASS"
    if head_n and not head_g and (not article_n or article_n.intersection(head_n)):
        return "PASS"
    if head_n and head_g and (not article_n or article_n) and (not article_g or head_g):
        if not article_n or article_n.intersection(head_n):
            if not article_g or article_g.intersection(head_g):
                return "PASS"
    return ""


def np_conflict(tokens, morph) -> bool:
    """Articolo, nome e aggettivo dello stesso gruppo non possono discordare."""
    return agreement_state(tokens, morph) == "FAIL"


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
    """Un tipo generico o un dato mancante non e' evidenza positiva."""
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
    """Il microdominio sta nel contratto dichiarativo, non nel codice."""
    return ""


def property_result(row: dict, witness: dict) -> str:
    """Il verdetto atteso misura una proprieta', non l'ammissione della frase."""
    prop = str(witness.get("property") or "")
    expected = str(witness.get("expected") or "")
    reasons = row.get("formal_reasons") or []
    if prop == "formal":
        return str(row.get("formal") or "")
    if prop == "reggenza":
        if "reggenza" in reasons:
            return "FAIL"
        return "PASS" if row.get("government") == "PASS" else "NOT_POSITIVE_WITHOUT_EVIDENCE"
    if prop in {"accordo_np", "accordo"}:
        if "accordo" in reasons or row.get("agreement") == "FAIL":
            return "FAIL"
        return "PASS" if row.get("agreement") == "PASS" else "NOT_POSITIVE_WITHOUT_EVIDENCE"
    if prop == "modal_lexical":
        return "PASS" if row.get("lemma") not in {"", "potere", "dovere", "volere", "sapere"} else "FAIL"
    if prop == "predicate":
        if "predicato" in reasons:
            return "FAIL"
        return "PASS" if row.get("predicate_evidence") == "PASS" else "NOT_POSITIVE_WITHOUT_EVIDENCE"
    if prop == "constituent":
        if "costituente" in reasons:
            return "FAIL"
        return "PASS" if row.get("constituent_evidence") == "PASS" else "NOT_POSITIVE_WITHOUT_EVIDENCE"
    if prop == "mood":
        if "imperativo" in reasons:
            return "FAIL"
        return "PASS" if row.get("mood_evidence") == "PASS" else "NOT_POSITIVE_WITHOUT_EVIDENCE"
    if prop == "literal_frame":
        return "PASS" if row.get("semantic") == "SEMANTIC_TYPED_PASS" else "FAIL"
    if prop == "editorial_metaphor":
        review = "EDITORIAL_REVIEW" in (row.get("editorial") or [])
        return "REVIEW" if review and row.get("semantic") != "SEMANTIC_TYPED_PASS" else "FAIL"
    if expected == "NOT_POSITIVE_WITHOUT_EVIDENCE":
        return "NOT_POSITIVE_WITHOUT_EVIDENCE" if row.get("semantic") != "SEMANTIC_TYPED_PASS" else "PASS"
    if prop in {"nominal_context", "adjectival_context", "relative_context", "structure", "argument_shape", "scope"}:
        return "PASS" if row.get("formal") == "FORMAL_PASS" and row.get("analysis") == "CLOSED" else "FAIL"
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
    from studio.services.porte_open_center import keeps_nominal_slot
    if not keeps_nominal_slot(predicate, morph, flex):
        if any(not morph(token) for token in predicate):
            unknown.append("verbo")
        elif function_only(predicate) or (verb is not None):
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
    if name not in {"FLEX", "NP_V_A_INF", "IMP_BEFORE_INF", "NP_VP_ADJ", "CIRC_IMP_ADJ"}:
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
    elif name in {"NP_VP_ADJ", "CIRC_IMP_ADJ"}:
        from studio.services.porte_scale16 import judge_frame
        return judge_frame(name, square, triangle, circle)
    elif name == "NP_V_A_INF":
        from studio.services.porte_constituent import closed_infinitive
        from studio.services.porte_contract import _clashes
        from studio.services.porte_open_center import bridge_formal
        finite = _finite_token(middle, morph)
        lemma = _lemma(finite, morph) if finite else ""
        if not closed_subject(subject, morph, flex):
            reasons.append("costituente")
        elif agreement_state(subject, morph) == "FAIL":
            reasons.append("accordo")
        if not bridge_formal(middle, morph, flex):
            reasons.append("predicato")
        elif _clashes(subject, middle, morph):
            reasons.append("accordo")
        if not closed_infinitive(end, morph, flex):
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
    from studio.services.porte_contract import finish_contract
    return finish_contract({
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
        "government": "PASS" if name == "FLEX" and formal == "FORMAL_PASS" else "",
    }, name, square, triangle, circle)
