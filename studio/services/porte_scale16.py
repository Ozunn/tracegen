"""Due strutture con il nucleo gia' completo e un'aggiunta facoltativa.

NP_VP_ADJ: soggetto, predicazione chiusa, espansione.
CIRC_IMP_ADJ: circostanza, comando con i suoi argomenti, espansione.
L'aggiunta non e' un secondo oggetto. Non e' un elenco di frasi accettate.
"""
from __future__ import annotations

from studio.services.porte_argument_shape import ARTICLES
from studio.services.porte_constituent import (
    _CLITIC, _LOC, _clause, _prep, closed_circumstance, closed_predication, closed_subject,
)

_LEAD = {"anche", "solo", "pure", "ben", "perfino"}
_ENDS = ("glielo", "gliela", "glieli", "gliele", "melo", "mela", "telo", "tela", "gliene", "ti", "si", "lo", "la", "li", "le", "mi", "ci", "vi", "ne", "gli")


def split_enclitic(tokens, morph):
    """Stacca il clitico solo se la parola intera e' sconosciuta e il tema e' un verbo."""
    if not tokens or morph(tokens[0]):
        return list(tokens)
    word = tokens[0]
    for end in _ENDS:
        if word.endswith(end) and len(word) > len(end) + 2 and morph(word[: -len(end)]):
            return [word[: -len(end)], end, *tokens[1:]]
    return list(tokens)


def closed_adjunct(tokens, morph, flex) -> bool:
    """Espansione chiusa. Un gruppo nominale nudo e' un secondo argomento, non un'aggiunta."""
    if not tokens:
        return False
    index = 0
    while index < len(tokens) and tokens[index] in _LEAD:
        index += 1
    rest = tokens[index:]
    if not rest or rest[0] in ARTICLES:
        return False
    if rest[0] in {"quando", "se", "mentre", "sebbene"}:
        return _clause(rest[1:], morph, flex)
    if _prep(rest[0], morph) or rest[0] in _LOC:
        return closed_circumstance(rest, morph, flex)
    return False


def _imperative(token, morph) -> str:
    for row in morph(token):
        feats = row.get("feats") or ""
        if row.get("upos") == "VERB" and "Mood=Imp" in feats and "Person=2" in feats and "Number=Sing" in feats:
            return str(row.get("lemma") or "")
    return ""


def closed_command(tokens, morph, flex) -> tuple[bool, str]:
    """Comando di seconda singolare con almeno un argomento dopo il verbo."""
    from studio.services.porte_constituent import _tail
    tokens = split_enclitic(tokens, morph)
    if not tokens:
        return False, ""
    lemma = _imperative(tokens[0], morph)
    if not lemma or not _tail(tokens, 1, morph, flex):
        return False, lemma
    if not [token for token in tokens[1:] if token not in _CLITIC]:
        return False, lemma
    return True, lemma


def _frame_reasons(name, square, triangle, circle, tokens, morph, flex) -> tuple[list, str]:
    reasons = []
    lemma = ""
    if name == "NP_VP_ADJ":
        subject, predication, adjunct = tokens(square), tokens(triangle), tokens(circle)
        if not closed_subject(subject, morph, flex):
            reasons.append("costituente")
        elif __agreement(subject, morph) == "FAIL":
            reasons.append("accordo")
        if not closed_predication(predication, morph, flex, articulated=True):
            reasons.append("predicato")
        elif __clash(subject, predication, morph):
            reasons.append("accordo")
        lemma = __lemma(predication, morph)
        if adjunct and adjunct[0] in ARTICLES:
            reasons.append("argomento")
        elif not closed_adjunct(adjunct, morph, flex):
            reasons.append("espansione")
    else:
        circumstance, command, adjunct = tokens(square), tokens(triangle), tokens(circle)
        if not str(square).rstrip().endswith(",") or not closed_circumstance(circumstance, morph, flex):
            reasons.append("circostanza")
        ok, lemma = closed_command(command, morph, flex)
        if not ok:
            reasons.append("imperativo" if not lemma else "predicato")
        if adjunct and adjunct[0] in ARTICLES:
            reasons.append("argomento")
        elif not closed_adjunct(adjunct, morph, flex):
            reasons.append("espansione")
    return reasons, lemma


def __agreement(tokens, morph) -> str:
    from studio.services.porte_traits import agreement_state
    return agreement_state(tokens, morph)


def __clash(subject, predicate, morph) -> bool:
    from studio.services.porte_contract import _clashes
    return _clashes(subject, predicate, morph)


def __lemma(tokens, morph) -> str:
    from studio.services.porte_contract import lexical_lemma
    return lexical_lemma(tokens, morph)


def judge_frame(name, square, triangle, circle):
    from studio.services.oracle_porte_verify import _flex, _morph, _tokens
    from studio.services.porte_contract import finish_contract
    reasons, lemma = _frame_reasons(name, square, triangle, circle, _tokens, _morph, _flex)
    formal = "FORMAL_FAIL" if reasons else "FORMAL_PASS"
    return finish_contract({
        "formal": formal,
        "formal_reasons": reasons,
        "unknown_reasons": [],
        "semantic": "SEMANTIC_UNKNOWN",
        "semantic_reason": "FRAME_MISSING",
        "typed": False,
        "editorial": ["EDITORIAL_REVIEW"],
        "mood": "Imp" if name == "CIRC_IMP_ADJ" else "",
        "tpas_patterns": 0,
        "lemma": lemma,
        "morph_used": bool(lemma),
        "printable": False,
        "semantic_scope": "nucleo_completo",
        "government": "",
    }, name, square, triangle, circle)


def match_frame(structure, sense, square, triangle, circle) -> str:
    if structure not in {"NP_VP_ADJ", "CIRC_IMP_ADJ"}:
        return ""
    from studio.services.oracle_porte_verify import _flex, _morph, _tokens
    from studio.services.porte_contract import _listed, _numbers_agree, head_lemma, lexical_lemma
    reasons, lemma = _frame_reasons(structure, square, triangle, circle, _tokens, _morph, _flex)
    if reasons:
        return "MISS"
    if structure == "NP_VP_ADJ":
        subject = _tokens(square)
        if not _listed(head_lemma(subject, _morph), sense.get("subject")):
            return "MISS"
        if not _listed(lexical_lemma(_tokens(triangle), _morph), sense.get("predicate")):
            return "MISS"
        if not _numbers_agree(subject, _tokens(triangle), _morph):
            return "MISS"
        return "MATCH"
    if not _listed(lemma, sense.get("predicate")):
        return "MISS"
    return "MATCH"


def closed_adjunct_text(text, morph, flex) -> bool:
    from studio.services.oracle_porte_verify import _tokens
    return closed_adjunct(_tokens(text), morph, flex)
