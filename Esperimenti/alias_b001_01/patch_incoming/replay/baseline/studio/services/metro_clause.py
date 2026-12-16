"""Misura della frase: tiene insieme le letture. Non e' un parser nuovo.

Una lettura di nome non cancella una lettura di verbo finito.
Il predicato e' quello della proposizione principale.
Un taglio che ricompone il testo non dimostra la grammatica.
"""
from __future__ import annotations

from typing import Any

from studio.services import oracle_porte_context as Ctx

_BLOCK = {"NOUN", "PROPN", "DET", "ADJ"}
_SUB = {
    "se", "quando", "perche", "perché", "mentre", "qualora",
    "benche", "benché", "sebbene", "purche", "purché",
    "finche", "finché", "poiche", "poiché", "siccome",
}
_REL = {"che", "cui", "chi"}
_MODAL = {"potere", "dovere", "volere"}
_OBLIQUE = {
    "dipendere": "da",
    "appartenere": "a",
    "consistere": "in",
    "rinunciare": "a",
    "dubitare": "di",
    "provvedere": "a",
    "ricorrere": "a",
}
_PREP_MARK = {"di", "a", "da", "in", "con", "su", "per", "tra", "fra"}


def _finite_rows(tok: dict[str, Any]) -> list[dict[str, str]]:
    found = []
    for row in tok.get("readings") or []:
        if row.get("upos") in {"VERB", "AUX"} and Ctx._feat(row.get("feats") or "", "VerbForm") == "Fin":
            found.append(row)
    return found


def _blocked(tok: dict[str, Any]) -> bool:
    return any((row.get("upos") in _BLOCK) for row in (tok.get("readings") or []))


def finite_reading_survives(readings: list[dict[str, Any]], *, drop_if_nominal: bool) -> bool:
    """La regola «se e' anche nome, non e' verbo» non e' la verita'."""
    fake = {"readings": readings}
    if not _finite_rows(fake):
        return False
    if drop_if_nominal and _blocked(fake):
        return False
    return True


def finite_candidates(text: str, *, drop_if_nominal: bool = False) -> list[str]:
    found = []
    for tok in Ctx._pieces(text):
        if tok.get("kind") != "word":
            continue
        if not _finite_rows(tok):
            continue
        if drop_if_nominal and _blocked(tok):
            continue
        found.append(str(tok.get("form") or ""))
    return found


def _has(tok: dict[str, Any], name: str) -> bool:
    return any(row.get("upos") == name for row in tok.get("readings") or [])


def _closed(tokens: list[dict[str, Any]], index: int) -> bool:
    """Il determinante chiude il nome. Non attraversa un altro nome o un verbo."""
    j = index - 1
    hops = 0
    while j >= 0 and hops < 4:
        tok = tokens[j]
        if tok.get("kind") != "word":
            return False
        if _has(tok, "NOUN") or _has(tok, "PROPN") or _finite_rows(tok):
            return False
        if _has(tok, "DET") or Ctx._art(tok) is not None:
            return True
        if Ctx._poss(tok) is not None or Ctx._adj(tok, "", "") is not None:
            j -= 1
            hops += 1
            continue
        return False
    return False


def _same(row: dict[str, str], other: dict[str, str], name: str) -> bool:
    left = Ctx._feat(row.get("feats") or "", name)
    right = Ctx._feat(other.get("feats") or "", name)
    return not left or not right or left == right


def _extends_nominal(tokens: list[dict[str, Any]], index: int) -> bool:
    """Aggettivo subito dopo un nome: resta nel gruppo, non diventa predicato."""
    tok = tokens[index]
    adjectives = [row for row in tok.get("readings") or [] if row.get("upos") == "ADJ"]
    if not adjectives:
        return False
    j = index - 1
    if j < 0 or tokens[j].get("kind") != "word":
        return False
    nouns = [row for row in tokens[j].get("readings") or [] if row.get("upos") in {"NOUN", "PROPN"}]
    for adj in adjectives:
        for noun in nouns:
            if _same(adj, noun, "Gender") and _same(adj, noun, "Number"):
                return True
    return False


def _embedded(tokens: list[dict[str, Any]]) -> set[int]:
    embedded: set[int] = set()
    i = 0
    while i < len(tokens):
        tok = tokens[i]
        if tok.get("kind") == "word" and tok.get("form") in _SUB:
            j = i
            while j < len(tokens):
                embedded.add(j)
                if tokens[j].get("kind") == "punct" and tokens[j].get("form") == ",":
                    break
                j += 1
            i = j + 1
            continue
        i += 1
    return embedded


def _two_sentences(tokens: list[dict[str, Any]]) -> bool:
    ended = False
    for tok in tokens:
        if ended and tok.get("kind") == "word":
            return True
        if tok.get("kind") == "punct" and str(tok.get("form") or "")[:1] in ".?!":
            ended = True
    return False


def _nominal_left(tokens: list[dict[str, Any]], index: int) -> bool:
    j = index - 1
    while j >= 0 and tokens[j].get("kind") != "word":
        j -= 1
    if j < 0:
        return False
    tok = tokens[j]
    if tok.get("form") in {"cio", "ciò", "quello", "quanto", "chi"}:
        return True
    return any(row.get("upos") in {"NOUN", "PROPN", "PRON", "DET", "ADJ"} for row in tok.get("readings") or [])


def _adjunct_start(tokens: list[dict[str, Any]], end: int) -> bool:
    for tok in tokens[:end]:
        if tok.get("kind") != "word":
            continue
        if tok.get("form") in _SUB or Ctx._adp(tok) or _has(tok, "ADV"):
            return True
        return False
    return False


def _drop_fronted(tokens: list[dict[str, Any]], cands: list[int]) -> list[int]:
    commas = [i for i, tok in enumerate(tokens) if tok.get("kind") == "punct" and tok.get("form") == ","]
    if not commas:
        return cands
    last = commas[-1]
    if not any(c > last for c in cands):
        return cands
    if not _adjunct_start(tokens, last):
        return cands
    return [c for c in cands if c > last]


def _drop_adverbs(tokens: list[dict[str, Any]], cands: list[int]) -> list[int]:
    plain = [c for c in cands if not _has(tokens[c], "ADV")]
    if not plain:
        return cands
    return plain


def _drop_relatives(tokens: list[dict[str, Any]], cands: list[int]) -> list[int]:
    drop: set[int] = set()
    for index, tok in enumerate(tokens):
        if tok.get("kind") != "word" or tok.get("form") not in _REL:
            continue
        if tok.get("form") != "chi" and not _nominal_left(tokens, index):
            continue
        after = [c for c in cands if c > index]
        if len(after) >= 2:
            drop.add(after[0])
    return [c for c in cands if c not in drop]


def _in_pp(tokens: list[dict[str, Any]], index: int) -> bool:
    j = index - 1
    while j >= 0 and tokens[j].get("kind") == "word":
        tok = tokens[j]
        if Ctx._adp(tok):
            return True
        if Ctx._art(tok) is not None or Ctx._poss(tok) is not None or Ctx._adj(tok, "", "") is not None:
            j -= 1
            continue
        return False
    return False


def _noun_number(tok: dict[str, Any]) -> str:
    for row in tok.get("readings") or []:
        if row.get("upos") in {"NOUN", "PROPN"}:
            number = Ctx._feat(row.get("feats") or "", "Number")
            if number:
                return number
    return ""


def _subject_number(tokens: list[dict[str, Any]], index: int, embedded: set[int]) -> str:
    j = index - 1
    saw_inf = False
    while j >= 0:
        tok = tokens[j]
        if tok.get("kind") == "punct" and tok.get("form") == ",":
            break
        if j in embedded or tok.get("kind") != "word":
            j -= 1
            continue
        if Ctx._infinitive(tok) is not None and not _in_pp(tokens, j):
            saw_inf = True
        number = _noun_number(tok)
        if number and not _in_pp(tokens, j):
            return number
        j -= 1
    if saw_inf:
        return "Sing"
    return ""


def _verb_numbers(tok: dict[str, Any]) -> set[str]:
    found = set()
    for row in _finite_rows(tok):
        number = Ctx._feat(row.get("feats") or "", "Number")
        if number:
            found.add(number)
    return found


def _lemmas(tok: dict[str, Any]) -> list[str]:
    return [str(row.get("lemma") or "") for row in _finite_rows(tok)]


def _bare_np(tokens: list[dict[str, Any]], index: int) -> bool:
    k = index + 1
    while k < len(tokens) and tokens[k].get("kind") == "word" and Ctx._only_adv(tokens[k]):
        k += 1
    if k >= len(tokens) or tokens[k].get("kind") != "word":
        return False
    return Ctx._art(tokens[k]) is not None or bool(_noun_number(tokens[k]))


def _oblique_clash(tokens: list[dict[str, Any]], index: int) -> bool:
    for lemma in _lemmas(tokens[index]):
        prep = _OBLIQUE.get(lemma)
        if not prep:
            continue
        k = index + 1
        while k < len(tokens) and tokens[k].get("kind") == "word" and Ctx._only_adv(tokens[k]):
            k += 1
        if k >= len(tokens) or tokens[k].get("kind") != "word":
            return False
        form = str(tokens[k].get("form") or "")
        if form == prep or form.startswith(prep):
            return False
        return _bare_np(tokens, index)
    return False


def _modal_without_infinitive(tokens: list[dict[str, Any]], index: int) -> bool:
    if not any(lemma in _MODAL for lemma in _lemmas(tokens[index])):
        return False
    k = index + 1
    while k < len(tokens):
        tok = tokens[k]
        if tok.get("kind") == "word" and Ctx._infinitive(tok) is not None:
            return False
        if tok.get("kind") == "punct" and str(tok.get("form") or "")[:1] in ".?!":
            break
        k += 1
    return True


def _neg_imperative(tokens: list[dict[str, Any]], embedded: set[int]) -> str:
    for i, tok in enumerate(tokens):
        if i in embedded or tok.get("kind") != "word" or tok.get("form") != "non":
            continue
        j = i - 1
        while j >= 0 and tokens[j].get("kind") != "word":
            j -= 1
        if j >= 0 and tokens[j].get("form") in _PREP_MARK:
            continue
        k = i + 1
        while k < len(tokens) and tokens[k].get("kind") == "word" and Ctx._only_adv(tokens[k]):
            k += 1
        if k < len(tokens) and Ctx._infinitive(tokens[k]) is not None:
            return str(tokens[k].get("form") or "")
    return ""


def _candidates_idx(tokens: list[dict[str, Any]], embedded: set[int], *, drop_if_nominal: bool) -> list[int]:
    found = []
    for i, tok in enumerate(tokens):
        if tok.get("kind") != "word" or i in embedded:
            continue
        if not _finite_rows(tok):
            continue
        if _closed(tokens, i) or _extends_nominal(tokens, i):
            continue
        if drop_if_nominal and _blocked(tok):
            continue
        found.append(i)
    found = _drop_fronted(tokens, found)
    found = _drop_adverbs(tokens, found)
    return _drop_relatives(tokens, found)


def measure_sentence(text: str, *, drop_if_nominal: bool = False) -> dict[str, Any]:
    """formal PASS/FAIL/UNKNOWN. semantic resta UNKNOWN: qui non si giudica il senso."""
    tokens = Ctx._pieces(text)
    base = {
        "text": text,
        "formal": "UNKNOWN",
        "main_predicate": "",
        "semantic": "UNKNOWN",
        "reason": "",
    }
    if not tokens:
        base["reason"] = "vuoto"
        return base
    if _two_sentences(tokens):
        base["formal"] = "FAIL"
        base["reason"] = "due_frasi"
        return base
    embedded = _embedded(tokens)
    cands = _candidates_idx(tokens, embedded, drop_if_nominal=drop_if_nominal)
    if len(cands) > 1:
        base["formal"] = "FAIL"
        base["reason"] = "predicati_giustapposti"
        return base
    if len(cands) == 1:
        index = cands[0]
        tok = tokens[index]
        if _modal_without_infinitive(tokens, index):
            base["formal"] = "FAIL"
            base["reason"] = "modale_senza_infinito"
            return base
        if _oblique_clash(tokens, index):
            base["formal"] = "FAIL"
            base["main_predicate"] = str(tok.get("form") or "")
            base["reason"] = "reggenza"
            return base
        subject = _subject_number(tokens, index, embedded)
        numbers = _verb_numbers(tok)
        if subject and numbers and subject not in numbers:
            base["formal"] = "FAIL"
            base["main_predicate"] = str(tok.get("form") or "")
            base["reason"] = "accordo"
            return base
        base["formal"] = "PASS"
        base["main_predicate"] = str(tok.get("form") or "")
        base["reason"] = "principale"
        return base
    imperative = _neg_imperative(tokens, embedded)
    if imperative:
        base["formal"] = "PASS"
        base["main_predicate"] = imperative
        base["reason"] = "imperativo_implicito"
        return base
    base["formal"] = "FAIL"
    base["reason"] = "senza_predicato"
    return base


def measure_tsv(path: str, *, drop_if_nominal: bool) -> list[dict[str, str]]:
    rows = []
    for line in open(path, encoding="utf-8"):
        if not line.strip():
            continue
        ident, _formal, _heads, _semantic, text = line.rstrip("\n").split("\t")
        got = measure_sentence(text, drop_if_nominal=drop_if_nominal)
        rows.append({
            "id": ident,
            "text": text,
            "formal": got["formal"],
            "main_predicate": got["main_predicate"],
            "semantic": "UNKNOWN",
        })
    return rows
