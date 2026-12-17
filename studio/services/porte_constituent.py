"""Un pezzo e' chiuso solo se consuma tutti i suoi token.

Il soggetto e' un gruppo nominale intero. Il predicato e' un solo verbo
finito, oppure un ausiliare o un modale con il verbo che regge.
Il complemento non si accetta per un prefisso.
"""
from __future__ import annotations

from studio.services.porte_argument_shape import ARTICLES, _FUSED, _PREPS

_SKIP = {"non", "sempre", "mai", "ancora"}
_CLITIC = {"mi", "ti", "ci", "vi", "lo", "la", "li", "le", "ne", "gli", "si"}
_ARTICLE_CLITIC = {"lo", "la", "li", "le", "gli"}
_MODAL = {"potere", "dovere", "volere", "sapere"}
_AUX = {"essere", "avere"}
_PERSON = {
    "io": "1", "tu": "2", "noi": "1", "voi": "2",
    "egli": "3", "ella": "3", "lui": "3", "lei": "3",
    "essi": "3", "esse": "3",
}


def _has(token, morph, upos, needle):
    for row in morph(token):
        if row.get("upos") == upos and needle in (row.get("feats") or ""):
            return True
    return False


def _nominal(token, morph, flex):
    if token in ARTICLES:
        return False
    for row in morph(token):
        if row.get("upos") in {"NOUN", "PROPN", "PRON"}:
            return True
    for row in flex(token):
        if "NOUN" in str(row.get("pos", "")).upper():
            return True
    return False


def _adj(token, morph):
    tags = {row.get("upos") for row in morph(token)}
    return "ADJ" in tags and "VERB" not in tags


def _post_adj(token, morph):
    """Dopo il nome, anche un participio o un aggettivo che e' pure verbo."""
    if _adj(token, morph):
        return True
    tags = {row.get("upos") for row in morph(token)}
    if "ADJ" in tags:
        return True
    if any(row.get("upos") == "VERB" and "VerbForm=Part" in (row.get("feats") or "") for row in morph(token)):
        return True
    return False


def _can_prenominal(tokens, index, morph):
    """Aggettivo prima del nome. Se la parola e' anche un nome, lo e' solo se segue un nome."""
    tags = {row.get("upos") for row in morph(tokens[index])}
    if "ADJ" not in tags:
        return False
    if "NOUN" not in tags and "VERB" not in tags:
        return True
    if index + 1 >= len(tokens):
        return False
    nxt = {row.get("upos") for row in morph(tokens[index + 1])}
    return "NOUN" in nxt or "PROPN" in nxt


def _adv(token, morph):
    return any(row.get("upos") == "ADV" for row in morph(token))


def _cardinal(token, morph) -> bool:
    return any(row.get("upos") == "NUM" and "NumType=Card" in (row.get("feats") or "") for row in morph(token))


def _prep(token, morph) -> bool:
    return token in _PREPS or token in _FUSED or any(row.get("upos") == "ADP" for row in morph(token))


def _finite(token, morph):
    return _has(token, morph, "VERB", "VerbForm=Fin") and (
        _has(token, morph, "VERB", "Mood=Ind")
        or _has(token, morph, "VERB", "Mood=Cnd")
        or _has(token, morph, "VERB", "Mood=Sub")
    )


def _lemma(token, morph):
    for row in morph(token):
        if row.get("upos") == "VERB" and row.get("lemma"):
            return row["lemma"]
    return ""


def np_end(tokens, start, morph, flex):
    i = start
    n = len(tokens)
    if i >= n:
        return None
    if tokens[i] in ARTICLES or _cardinal(tokens[i], morph):
        i += 1
        if i >= n:
            return None
    while i < n and _can_prenominal(tokens, i, morph):
        i += 1
    if i >= n or not _nominal(tokens[i], morph, flex):
        return None
    i += 1
    while i < n:
        if _adv(tokens[i], morph) and i + 1 < n and _post_adj(tokens[i + 1], morph):
            i += 2
            continue
        if _post_adj(tokens[i], morph):
            i += 1
            continue
        if _prep(tokens[i], morph) or _locative(tokens, i, morph):
            j = _phrase_end(tokens, i, morph, flex)
            if j is None:
                return None
            i = j
            continue
        if _adv(tokens[i], morph) and tokens[i] not in _SKIP:
            i += 1
            continue
        if tokens[i] == "che":
            return len(tokens) if relative_closed(tokens, i, morph) else None
        return i
    return i


def pp_end(tokens, start, morph, flex):
    i = start
    if i >= len(tokens) or not _prep(tokens[i], morph):
        return None
    i += 1
    if i < len(tokens) and _has(tokens[i], morph, "VERB", "VerbForm=Inf"):
        return _infinitive_end(tokens, i, morph, flex)
    return np_end(tokens, i, morph, flex)


def relative_closed(tokens, start, morph):
    rest = tokens[start + 1:]
    finites = [tok for tok in rest if _finite(tok, morph)]
    if len(finites) != 1 or not rest:
        return None
    if rest[-1] in _PREPS or rest[-1] in ARTICLES or rest[-1] in _FUSED:
        return None
    return len(tokens)


def closed_subject(tokens, morph, flex):
    return bool(tokens) and np_end(tokens, 0, morph, flex) == len(tokens)


def closed_infinitive(tokens, morph, flex):
    """Un infinito e' chiuso se il resto e' vuoto o e' fatto di gruppi interi."""
    return _infinitive_end(tokens, 0, morph, flex) == len(tokens)


def _infinitive_end(tokens, start, morph, flex):
    if start >= len(tokens) or not _has(tokens[start], morph, "VERB", "VerbForm=Inf"):
        return None
    i = start + 1
    lemma = _lemma(tokens[start], morph)
    if lemma in _AUX and i < len(tokens) and _has(tokens[i], morph, "VERB", "VerbForm=Part"):
        i += 1
    while i < len(tokens):
        nxt = _consume(tokens, i, morph, flex)
        if nxt is None or nxt <= i:
            break
        i = nxt
    return i


def _locative(tokens, index, morph) -> bool:
    if tokens[index] not in _LOC or index + 1 >= len(tokens):
        return False
    nxt = tokens[index + 1]
    return nxt in ARTICLES or nxt in _FUSED or _prep(nxt, morph)


def _phrase_end(tokens, index, morph, flex):
    if _locative(tokens, index, morph):
        return _phrase_end(tokens, index + 1, morph, flex)
    if _prep(tokens[index], morph):
        return pp_end(tokens, index, morph, flex)
    return np_end(tokens, index, morph, flex)


def _consume(tokens, index, morph, flex):
    if index >= len(tokens):
        return None
    if tokens[index] in _CLITIC:
        return index + 1
    if _prep(tokens[index], morph) or _locative(tokens, index, morph):
        return _phrase_end(tokens, index, morph, flex)
    if tokens[index] == "che":
        return len(tokens) if _clause(tokens[index + 1:], morph, flex) else None
    if _has(tokens[index], morph, "VERB", "VerbForm=Inf"):
        return _infinitive_end(tokens, index, morph, flex)
    if _adv(tokens[index], morph):
        return index + 1
    tags = {row.get("upos") for row in morph(tokens[index])}
    if "ADJ" in tags and "NOUN" not in tags and "PROPN" not in tags:
        return index + 1
    end = np_end(tokens, index, morph, flex)
    if end is not None and end > index:
        return end
    return None


def infinitive_heads(tokens, morph, flex) -> list[str]:
    """Testa di ogni gruppo retto dall'infinito. Il nome dentro una preposizione resta nella sua testa."""
    heads = []
    i = 1
    while i < len(tokens):
        if _prep(tokens[i], morph):
            j = pp_end(tokens, i, morph, flex)
            piece = tokens[i + 1:j] if j else []
        else:
            j = np_end(tokens, i, morph, flex)
            piece = tokens[i:j] if j else []
        if j is None or j <= i:
            break
        from studio.services.porte_contract import head_lemma
        found = head_lemma(piece, morph)
        if found:
            heads.append(found)
        i = j
    return heads


def closed_complement(tokens, morph, flex):
    if not tokens:
        return False
    if _prep(tokens[0], morph):
        return pp_end(tokens, 0, morph, flex) == len(tokens)
    return np_end(tokens, 0, morph, flex) == len(tokens)


def closed_predicate(tokens, morph):
    """La negazione vale solo prima del verbo. Dopo, resta sospesa."""
    index = 0
    clitics = []
    while index < len(tokens) and tokens[index] in _SKIP:
        index += 1
    while index < len(tokens) and tokens[index] in _CLITIC:
        clitics.append(tokens[index])
        index += 1
    if index >= len(tokens) or not _finite(tokens[index], morph):
        return False
    if any(tok in _ARTICLE_CLITIC for tok in clitics):
        if any(row.get("upos") == "NOUN" for row in morph(tokens[index])):
            return False
    rest = tokens[index + 1:]
    if any(tok in _SKIP for tok in rest):
        return False
    if not rest:
        return True
    if len(rest) == 1:
        lemma = _lemma(tokens[index], morph)
        if _has(rest[0], morph, "VERB", "VerbForm=Inf"):
            return lemma in _MODAL or lemma in _AUX
        if _has(rest[0], morph, "VERB", "VerbForm=Part"):
            return lemma in _AUX
    return False


def subject_person(tokens, morph, flex):
    if not closed_subject(tokens, morph, flex):
        return ""
    return _PERSON.get(tokens[0], "3")


_CLAUSE = {"quando", "se"}
_AFTER = {"dopo", "prima"}
_PREP_OPEN = {
    "nel", "nello", "nella", "nei", "nelle", "al", "allo", "alla", "ai", "alle",
    "a", "in", "da", "con", "su", "per", "tra", "fra", "durante",
}
_LOC = {"sopra", "sotto", "dentro", "fuori", "davanti", "dietro", "oltre", "vicino", "lungo", "presso", "intorno", "prima"}


def closed_circumstance(tokens, morph, flex=None) -> bool:
    """La circostanza non basta all'apertura: il resto deve chiudersi."""
    from studio.services.oracle_porte_verify import _flex
    flex = _flex if flex is None else flex
    if not tokens:
        return False
    if _has(tokens[0], morph, "VERB", "VerbForm=Ger"):
        return _tail(tokens, 1, morph, flex)
    if tokens[:3] == ["di", "fronte", "a"] or tokens[:2] == ["davanti", "a"]:
        start = 3 if tokens[0] == "di" else 2
        return np_end(tokens, start, morph, flex) == len(tokens)
    if tokens[:4] in (["al", "di", "là", "di"], ["al", "di", "la", "di"]):
        return np_end(tokens, 4, morph, flex) == len(tokens)
    first = tokens[0]
    if first in _CLAUSE:
        return _clause(tokens[1:], morph, flex)
    if first in _AFTER:
        rest = tokens[1:]
        if rest[:1] == ["che"]:
            return _clause(rest[1:], morph, flex)
        if rest[:1] == ["di"]:
            return _infinitive_end(rest, 1, morph, flex) == len(rest) or np_end(rest, 1, morph, flex) == len(rest)
        if rest and _has(rest[0], morph, "VERB", "VerbForm=Inf"):
            return _infinitive_end(rest, 0, morph, flex) == len(rest)
        return np_end(rest, 0, morph, flex) == len(rest) or _clause(rest, morph, flex)
    if first in _PREP_OPEN or first in _FUSED or _prep(first, morph):
        if len(tokens) > 1 and _has(tokens[1], morph, "VERB", "VerbForm=Inf"):
            return _infinitive_end(tokens, 1, morph, flex) == len(tokens)
        return np_end(tokens, 1, morph, flex) == len(tokens)
    return False


def _clause(tokens, morph, flex) -> bool:
    if not tokens:
        return False
    end = np_end(tokens, 0, morph, flex)
    start = end if end is not None and end < len(tokens) else 0
    while start < len(tokens) and tokens[start] in _CLITIC | _SKIP:
        start += 1
    if start >= len(tokens) or not _finite(tokens[start], morph):
        return False
    return _tail(tokens, start + 1, morph, flex)


def _tail(tokens, index, morph, flex) -> bool:
    while index < len(tokens):
        nxt = _consume(tokens, index, morph, flex)
        if nxt is None or nxt <= index:
            return False
        index = nxt
    return True


def closed_predication(tokens, morph, flex=None, articulated: bool = False) -> bool:
    """Un predicato articolato: verbo, eventuali clitici, poi solo gruppi chiusi."""
    from studio.services.oracle_porte_verify import _flex
    flex = _flex if flex is None else flex
    index = 0
    while index < len(tokens) and tokens[index] in _SKIP:
        index += 1
    while index < len(tokens) and tokens[index] in _CLITIC:
        index += 1
    if index >= len(tokens) or not _finite(tokens[index], morph):
        return False
    lemma = _lemma(tokens[index], morph)
    index += 1
    if lemma in _MODAL:
        if index >= len(tokens) or not _has(tokens[index], morph, "VERB", "VerbForm=Inf"):
            return False
        index += 1
    elif lemma in _AUX and index < len(tokens) and (
        _has(tokens[index], morph, "VERB", "VerbForm=Inf") or _has(tokens[index], morph, "VERB", "VerbForm=Part")
    ):
        index += 1
    if articulated and index >= len(tokens):
        return False
    return _tail(tokens, index, morph, flex)
