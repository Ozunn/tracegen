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
    if "NOUN" in tags or "PROPN" in tags:
        return False
    return any(row.get("upos") == "VERB" and "VerbForm=Part" in (row.get("feats") or "") for row in morph(token))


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
    if tokens[i] in ARTICLES:
        i += 1
        if i >= n:
            return None
    while i < n and _can_prenominal(tokens, i, morph):
        i += 1
    if i >= n or not _nominal(tokens[i], morph, flex):
        return None
    i += 1
    while i < n:
        if _post_adj(tokens[i], morph):
            i += 1
            continue
        if _adv(tokens[i], morph) and i + 1 < n and _post_adj(tokens[i + 1], morph):
            i += 2
            continue
        if tokens[i] in _PREPS or tokens[i] in _FUSED:
            j = pp_end(tokens, i, morph, flex)
            if j is None:
                return None
            i = j
            continue
        if tokens[i] == "che":
            return len(tokens) if relative_closed(tokens, i, morph) else None
        return i
    return i


def pp_end(tokens, start, morph, flex):
    i = start
    if i >= len(tokens):
        return None
    if tokens[i] in _FUSED or tokens[i] in _PREPS:
        i += 1
    else:
        return None
    if i < len(tokens) and _has(tokens[i], morph, "VERB", "VerbForm=Inf"):
        return i + 1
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
    if not tokens or not _has(tokens[0], morph, "VERB", "VerbForm=Inf"):
        return False
    i = 1
    while i < len(tokens):
        if tokens[i] in _PREPS or tokens[i] in _FUSED:
            j = pp_end(tokens, i, morph, flex)
        else:
            j = np_end(tokens, i, morph, flex)
        if j is None or j <= i:
            return False
        i = j
    return True


def infinitive_heads(tokens, morph, flex) -> list[str]:
    """Testa di ogni gruppo retto dall'infinito. Il nome dentro una preposizione resta nella sua testa."""
    heads = []
    i = 1
    while i < len(tokens):
        if tokens[i] in _PREPS or tokens[i] in _FUSED:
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
    if tokens[0] in _PREPS or tokens[0] in _FUSED:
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
