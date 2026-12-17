"""Contratti semantici. Una combinazione e' tipata solo se un solo senso regge tutti i ruoli."""
from __future__ import annotations

from functools import lru_cache

_OPENERS = {
    "quando", "prima", "dopo", "durante", "nel", "nello", "nella", "nei", "nelle",
    "al", "allo", "alla", "ai", "alle", "se", "a", "in", "da",
}


_SOURCE = ""


def contract_source(path: str = "") -> str:
    """Vuoto: contratto canonico. Un percorso vale solo per una misura, non e' una promozione."""
    global _SOURCE
    previous = _SOURCE
    _SOURCE = path
    _load_contracts.cache_clear()
    return previous


@lru_cache(maxsize=4)
def _load_contracts(path: str) -> dict:
    from studio.services.contract_files import read_contracts
    return read_contracts(path)


def load_contracts() -> dict:
    return _load_contracts(_SOURCE)


def _feat(feats: str, name: str) -> str:
    for part in (feats or "").split("|"):
        if part.startswith(name + "="):
            return part.split("=", 1)[1]
    return ""


def _services():
    from studio.services.oracle_porte_verify import _flex, _morph, _tokens
    from studio.services.porte_argument_shape import ARTICLES, _FUSED, _PREPS
    from studio.services.porte_constituent import _finite, _has, _lemma, closed_complement, closed_subject
    from studio.services.porte_traits import _genders, _numbers, agreement_state
    return {
        "tokens": _tokens, "morph": _morph, "flex": _flex, "articles": ARTICLES,
        "preps": _PREPS, "fused": _FUSED, "finite": _finite, "has": _has, "lemma": _lemma,
        "closed_subject": closed_subject, "closed_complement": closed_complement,
        "agreement": agreement_state, "numbers": _numbers, "genders": _genders,
    }


def head_lemma(tokens, morph) -> str:
    svc = _services()
    from studio.services.porte_constituent import _can_prenominal
    i = 1 if tokens and tokens[0] in svc["articles"] else 0
    while i < len(tokens) and _can_prenominal(tokens, i, morph):
        i += 1
    if i >= len(tokens) or tokens[i] in svc["preps"] or tokens[i] in svc["fused"]:
        return ""
    for row in morph(tokens[i]):
        if row.get("upos") in {"NOUN", "PROPN"}:
            return str(row.get("lemma") or tokens[i]).casefold()
    return ""


def lexical_lemma(tokens, morph) -> str:
    svc = _services()
    finite = next((token for token in tokens if svc["finite"](token, morph)), "")
    if not finite:
        return ""
    lemma = svc["lemma"](finite, morph)
    if lemma in {"potere", "dovere", "volere", "sapere"}:
        for token in tokens:
            if svc["has"](token, morph, "VERB", "VerbForm=Inf"):
                return svc["lemma"](token, morph)
    return lemma


def _preferred_finite(tokens, morph):
    svc = _services()
    rank = {"Ind": 0, "Cnd": 1, "Sub": 2, "Imp": 3}
    for token in tokens:
        if not svc["finite"](token, morph):
            continue
        rows = [
            row for row in morph(token)
            if row.get("upos") == "VERB" and "VerbForm=Fin" in (row.get("feats") or "")
        ]
        if rows:
            return min(rows, key=lambda row: rank.get(_feat(row.get("feats") or "", "Mood"), 4))
    return None


def _verb_number(tokens, morph) -> str:
    row = _preferred_finite(tokens, morph)
    return "" if not row else {"Sing": "sg", "Plur": "pl"}.get(_feat(row.get("feats") or "", "Number"), "")


def _head_number(tokens, morph) -> str:
    svc = _services()
    rest = list(tokens)
    if rest and rest[0] in svc["articles"]:
        numbers = svc["numbers"](rest[0], morph, {"DET"})
        if len(numbers) == 1:
            return next(iter(numbers))
    lemma_token = ""
    body = rest[1:] if rest and rest[0] in svc["articles"] else rest
    for token in body:
        if token in svc["preps"] or token in svc["fused"]:
            break
        if any(row.get("upos") in {"NOUN", "PROPN"} for row in morph(token)):
            lemma_token = token
            break
    if not lemma_token:
        return ""
    numbers = svc["numbers"](lemma_token, morph, {"NOUN", "PROPN"})
    if len(numbers) == 1:
        return next(iter(numbers))
    return ""


def _numbers_agree(subject, predicate, morph) -> bool:
    left = _head_number(subject, morph)
    right = _verb_number(predicate, morph)
    return bool(left and right and left == right)


def _verb_person(tokens, morph) -> str:
    row = _preferred_finite(tokens, morph)
    if not row:
        return ""
    return _feat(row.get("feats") or "", "Person")


def _clashes(subject, predicate, morph) -> bool:
    """Numero o persona noti e diversi. Un tratto mancante non e' un contrasto."""
    from studio.services.porte_constituent import subject_person
    left_n = _head_number(subject, morph)
    right_n = _verb_number(predicate, morph)
    if left_n and right_n and left_n != right_n:
        return True
    left_p = subject_person(subject, morph, _services()["flex"])
    right_p = _verb_person(predicate, morph)
    return bool(left_p and right_p and left_p != right_p)


def _circumstance(tokens, morph) -> bool:
    from studio.services.porte_constituent import closed_circumstance
    return closed_circumstance(tokens, morph)


def _listed(lemma: str, words) -> bool:
    return bool(lemma) and lemma in set(words or [])


def _unbound_clitic(tokens, morph) -> bool:
    """Un clitico nel pezzo non ha un antecedente: non e' evidenza di oggetto chiuso."""
    svc = _services()
    loose = {"lo", "la", "li", "le", "ne", "mi", "ti", "ci", "vi", "si", "gli"}
    for token in tokens:
        if token in loose and token not in svc["articles"]:
            return True
        if any(row.get("upos") == "VERB" and token.endswith(("lo", "la", "li", "le", "ne")) for row in morph(token)):
            return True
    return False


def _plain(tokens) -> bool:
    svc = _services()
    return not any(token in svc["preps"] or token in svc["fused"] or token == "che" for token in tokens)


def _starts_nominal(tokens) -> bool:
    svc = _services()
    return bool(tokens) and tokens[0] in svc["articles"]


def _verbal(tokens, morph, lemmas, imperative: bool = False) -> bool:
    """Il predicato comincia dal verbo. Un nome che sembra un verbo non basta."""
    svc = _services()
    if not tokens or tokens[0] in svc["articles"] or tokens[0] in svc["preps"] or tokens[0] in svc["fused"]:
        return False
    if tokens[0].casefold() in _OPENERS:
        return False
    from studio.services.porte_constituent import _CLITIC, _SKIP
    cursor = 0
    while cursor < len(tokens) and (tokens[cursor] in _CLITIC or tokens[cursor] in _SKIP):
        cursor += 1
    if cursor >= len(tokens) or not svc["finite"](tokens[cursor], morph):
        return False
    if imperative:
        return _listed(_imperative(tokens[cursor:cursor + 1], morph), lemmas)
    return _listed(lexical_lemma(tokens, morph), lemmas)


def _match_infinitive(sense: dict, square: str, triangle: str, circle: str) -> str:
    svc = _services()
    tokens, morph, flex = svc["tokens"], svc["morph"], svc["flex"]
    from studio.services.porte_constituent import closed_infinitive, infinitive_heads
    from studio.services.porte_open_center import infinitive_bridge
    subject, middle, end = tokens(square), tokens(triangle), tokens(circle)
    if not _starts_nominal(subject) or not svc["closed_subject"](subject, morph, flex):
        return "MISS"
    if svc["agreement"](subject, morph) != "PASS" or _clashes(subject, middle, morph):
        return "MISS"
    if not infinitive_bridge(middle, morph, flex, sense.get("predicate")) or not closed_infinitive(end, morph, flex):
        return "MISS"
    if not _listed(head_lemma(subject, morph), sense.get("subject")):
        return "MISS"
    if not end or not _listed(svc["lemma"](end[0], morph), sense.get("object")):
        return "MISS"
    wanted = sense.get("complement")
    if not wanted:
        return "MATCH"
    heads = infinitive_heads(end, morph, flex)
    if heads and all(_listed(item, wanted) for item in heads):
        return "MATCH"
    return "INCOMPATIBLE" if heads else "MISS"


def apply_sense(structure: str, sense: dict, square: str, triangle: str, circle: str) -> str:
    """MATCH, INCOMPATIBLE o MISS. Il divieto di un senso non chiude gli altri."""
    svc = _services()
    tokens = svc["tokens"]
    morph = svc["morph"]
    flex = svc["flex"]
    if structure == "P":
        from studio.services.porte_open_center import main_negation
        if not main_negation(tokens(triangle), morph):
            return "MISS"
        return apply_sense("N", sense, square, triangle, circle)
    if structure == "N":
        subject, predicate, obj = tokens(square), tokens(triangle), tokens(circle)
        if not _starts_nominal(subject) or not _starts_nominal(obj):
            return "MISS"
        if not svc["closed_subject"](subject, morph, flex) or not svc["closed_complement"](obj, morph, flex):
            return "MISS"
        if svc["agreement"](subject, morph) != "PASS" or svc["agreement"](obj, morph) != "PASS":
            return "MISS"
        if sense.get("form") == "np_semplice" and (not _plain(subject) or not _plain(obj)):
            return "MISS"
        from studio.services.porte_open_center import nominal_center
        if not nominal_center(predicate, morph, flex, sense.get("predicate")):
            return "MISS"
        sub_l, obj_l = head_lemma(subject, morph), head_lemma(obj, morph)
        if not _listed(sub_l, sense.get("subject")):
            return "MISS"
        if sub_l and obj_l and sub_l == obj_l:
            return "INCOMPATIBLE"
        if not _numbers_agree(subject, predicate, morph):
            return "MISS"
        if _unbound_clitic(obj, morph):
            return "MISS"
        if _listed(obj_l, sense.get("forbid_object")):
            return "INCOMPATIBLE"
        if _listed(obj_l, sense.get("object")):
            return "MATCH"
        return "INCOMPATIBLE" if obj_l else "MISS"
    if structure == "T":
        if not str(square).rstrip().endswith(",") or not _circumstance(tokens(square), morph):
            return "MISS"
        subject = tokens(triangle)
        if not _starts_nominal(subject) or not svc["closed_subject"](subject, morph, flex):
            return "MISS"
        if svc["agreement"](subject, morph) != "PASS":
            return "MISS"
        if not _listed(head_lemma(subject, morph), sense.get("subject")):
            return "MISS"
        if not _verbal(tokens(circle), morph, sense.get("predicate")):
            return "MISS"
        from studio.services.porte_constituent import closed_predication
        if sense.get("form") == "predicazione" and not closed_predication(tokens(circle), morph, articulated=True):
            return "MISS"
        return "MATCH" if _numbers_agree(subject, tokens(circle), morph) else "MISS"
    if structure == "D":
        if not str(square).rstrip().endswith(",") or not _circumstance(tokens(square), morph):
            return "MISS"
        from studio.services.porte_open_center import imperative_center
        if not imperative_center(tokens(triangle), morph, flex, sense.get("predicate")):
            return "MISS"
        obj = tokens(circle)
        if not _starts_nominal(obj) or _unbound_clitic(obj, morph) or not svc["closed_complement"](obj, morph, flex) or svc["agreement"](obj, morph) != "PASS":
            return "MISS"
        obj_l = head_lemma(obj, morph)
        if _listed(obj_l, sense.get("object")):
            return "MATCH"
        return "INCOMPATIBLE" if obj_l else "MISS"
    if structure == "NP_V_A_INF":
        return _match_infinitive(sense, square, triangle, circle)
    from studio.services.porte_scale16 import match_frame
    return match_frame(structure, sense, square, triangle, circle) or "MISS"


def match_contract(structure: str, square: str, triangle: str, circle: str) -> dict:
    """Prova ogni senso. Il primo senso incompatibile non impedisce il secondo."""
    found = ""
    for contract in load_contracts().get("contracts") or []:
        if contract.get("structure") != structure:
            continue
        for sense in contract.get("senses") or []:
            status = apply_sense(structure, sense, square, triangle, circle)
            if status == "MATCH":
                return {
                    "status": "TYPED",
                    "contract_id": contract.get("id") or "",
                    "sense_id": sense.get("id") or "",
                    "family": contract.get("family") or "",
                    "provenance": contract.get("provenance") or "",
                }
            if status == "INCOMPATIBLE":
                found = contract.get("id") or found
    if found:
        return {"status": "INCOMPATIBLE", "contract_id": found}
    return {"status": "NONE"}


def _imperative(tokens, morph) -> str:
    for token in tokens:
        for row in morph(token):
            feats = row.get("feats") or ""
            if row.get("upos") == "VERB" and "Mood=Imp" in feats and "VerbForm=Fin" in feats:
                return str(row.get("lemma") or "")
    return ""


def fragment_role(structure: str, sense: dict, role: str, text: str) -> bool:
    """Un pezzo riempie un ruolo solo con evidenza grammaticale e lemma previsto."""
    svc = _services()
    morph = svc["morph"]
    flex = svc["flex"]
    tokens = svc["tokens"](text)
    if role == "circumstance":
        return str(text).rstrip().endswith(",") and _circumstance(tokens, morph)
    if role == "subject":
        return bool(
            _starts_nominal(tokens)
            and svc["closed_subject"](tokens, morph, flex)
            and svc["agreement"](tokens, morph) == "PASS"
            and _listed(head_lemma(tokens, morph), sense.get("subject"))
        )
    if role == "predicate":
        if structure == "NP_V_A_INF" and (not tokens or tokens[-1] != "a"):
            return False
        return _verbal(tokens, morph, sense.get("predicate"), imperative=structure == "D") and bool(_verb_number(tokens, morph) or structure == "D")
    if role == "object":
        if structure == "NP_V_A_INF":
            return bool(
                tokens
                and svc["has"](tokens[0], morph, "VERB", "VerbForm=Inf")
                and not any(svc["finite"](token, morph) for token in tokens[1:])
                and _listed(svc["lemma"](tokens[0], morph), sense.get("object"))
            )
        return bool(
            _starts_nominal(tokens)
            and svc["closed_complement"](tokens, morph, flex)
            and svc["agreement"](tokens, morph) == "PASS"
            and not _unbound_clitic(tokens, morph)
            and _listed(head_lemma(tokens, morph), sense.get("object"))
        )
    return False


def finish_contract(result: dict, structure: str, square: str, triangle: str, circle: str) -> dict:
    """Il senso tipato arriva solo da un contratto. L'editoriale resta revisione."""
    from studio.services.oracle_porte_verify import _morph, _tokens
    from studio.services.porte_traits import agreement_state
    done = dict(result)
    done["analysis"] = "CLOSED" if done.get("formal") == "FORMAL_PASS" else ""
    subject = _tokens(square if structure not in {"T", "L"} else triangle)
    done["agreement"] = agreement_state(subject, _morph) if structure in {"N", "P", "I", "T", "L", "NP_V_A_INF", "NP_VP_ADJ"} else ""
    hit = match_contract(structure, square, triangle, circle)
    done["contract_id"] = hit.get("contract_id", "")
    done["sense_id"] = hit.get("sense_id", "")
    unknown = set(done.get("unknown_reasons") or [])
    open_grammar = bool(unknown - {"scheda_o_reggenza"})
    if done.get("semantic") == "SEMANTIC_TYPED_PASS" and hit.get("status") != "TYPED":
        done["semantic"] = "SEMANTIC_UNKNOWN"
        done["semantic_reason"] = "CONTRACT_MISSING"
        done["typed"] = False
    if done.get("formal") != "FORMAL_FAIL" and not open_grammar and hit.get("status") == "TYPED":
        done["semantic"] = "SEMANTIC_TYPED_PASS"
        done["semantic_reason"] = ""
        done["typed"] = True
        done["provenance"] = hit.get("provenance", "")
        done["government"] = "PASS"
        done["government_source"] = "contratto"
        rest = [item for item in (done.get("unknown_reasons") or []) if item != "scheda_o_reggenza"]
        done["unknown_reasons"] = rest
        if not rest:
            done["formal"] = "FORMAL_PASS"
            done["analysis"] = "CLOSED"
    elif hit.get("status") == "INCOMPATIBLE":
        done["semantic"] = "SEMANTIC_FAIL"
        done["semantic_reason"] = "FRAME_MISMATCH"
        done["typed"] = False
    done["printable"] = False
    return done
