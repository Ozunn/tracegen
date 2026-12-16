"""Forma dell'argomento e reggenza. Non e' un'analisi completa della frase.

La preposizione articolata si scompone solo per il confronto (dalla = da + la).
Il testo stampato non cambia. Uno schema con piu' complementi obbligatori
non si prova con un solo pezzo: resta non deciso, non diventa un rifiuto.
"""
from __future__ import annotations

import re

ARTICLES = {'il','lo','la','l','un','una','uno','i','gli','le','ogni'}
_PREPS = {'a','da','di','in','con','su','per','tra','fra','senza'}
_FUSED = {
    'dal': ('da', 'il'), 'dallo': ('da', 'lo'), 'dalla': ('da', 'la'), 'dall': ('da', 'l'),
    'dai': ('da', 'i'), 'dagli': ('da', 'gli'), 'dalle': ('da', 'le'),
    'del': ('di', 'il'), 'dello': ('di', 'lo'), 'della': ('di', 'la'), 'dell': ('di', 'l'),
    'dei': ('di', 'i'), 'degli': ('di', 'gli'), 'delle': ('di', 'le'),
    'al': ('a', 'il'), 'allo': ('a', 'lo'), 'alla': ('a', 'la'), 'all': ('a', 'l'),
    'ai': ('a', 'i'), 'agli': ('a', 'gli'), 'alle': ('a', 'le'),
    'nel': ('in', 'il'), 'nello': ('in', 'lo'), 'nella': ('in', 'la'), 'nell': ('in', 'l'),
    'nei': ('in', 'i'), 'negli': ('in', 'gli'), 'nelle': ('in', 'le'),
    'sul': ('su', 'il'), 'sullo': ('su', 'lo'), 'sulla': ('su', 'la'), 'sull': ('su', 'l'),
    'sui': ('su', 'i'), 'sugli': ('su', 'gli'), 'sulle': ('su', 'le'),
    'col': ('con', 'il'), 'coi': ('con', 'i'),
}


def shape(tokens, morph, flex):
    if not tokens:
        return 'EMPTY'
    from studio.services.porte_constituent import np_end, relative_closed
    if tokens[0] in {'ciò','quello','quella','quelli','quelle'} and len(tokens) > 2 and tokens[1] == 'che':
        if relative_closed(tokens, 1, morph):
            return 'NP'
    if tokens[0] == 'che' and len(tokens) > 1 and relative_closed(tokens, 0, morph):
        return 'CHE_CLAUSE'
    if np_end(tokens, 0, morph, flex) == len(tokens):
        return 'NP'
    readings = morph(tokens[0])
    tags = {r.get('upos') for r in readings}
    inf = any(r.get('upos') == 'VERB' and 'VerbForm=Inf' in r.get('feats','').split('|') for r in readings)
    if inf and not tags & {'NOUN','PROPN','PRON','ADJ'}:
        return 'INF_CLAUSE'
    return 'UNKNOWN'


def unwrap(tokens):
    """Scompone la prima parola articolata. Non riscrive la frase."""
    if tokens and tokens[0] in _FUSED:
        prep, art = _FUSED[tokens[0]]
        return [prep, art, *tokens[1:]]
    return list(tokens)


def _prep_of(tokens):
    seen = unwrap(tokens)
    if len(seen) > 1 and seen[0] in _PREPS:
        return seen[0], seen[1:]
    return '', list(tokens)


def slot_fits(slot, tokens, morph, flex):
    kind = shape(tokens, morph, flex)
    typ = slot.get('slot')
    if typ == 'object':
        return kind == 'NP'
    if typ == 'clausals':
        return kind in {'INF_CLAUSE','CHE_CLAUSE'}
    if typ == 'prep_compl':
        seen = unwrap(tokens)
        return len(seen) > 1 and seen[0] in set(slot.get('preps', [])) and shape(seen[1:], morph, flex) not in {'EMPTY','UNKNOWN'}
    return False


def _contradicts(slot, tokens, morph, flex):
    """Il pezzo e' incompatibile con questo schema, non soltanto sconosciuto."""
    if slot_fits(slot, tokens, morph, flex):
        return False
    prep, rest = _prep_of(tokens)
    observed = shape(rest if prep else tokens, morph, flex)
    kind = slot.get('slot')
    if kind == 'prep_compl':
        allowed = set(slot.get('preps') or [])
        if not tokens:
            return True
        if prep and prep not in allowed:
            return True
        if not prep and observed == 'NP':
            return True
        return False
    if kind == 'object':
        if prep:
            return True
        return observed in {'INF_CLAUSE', 'CHE_CLAUSE'}
    if kind == 'clausals':
        return observed == 'NP' or bool(prep)
    return False


def _anchors(text, lemma):
    """Parole fisse dello schema, per esempio 'dentro' in 'andare dentro'."""
    bare = re.sub(r"\[[^\]]*\]", " ", text or "")
    bare = re.sub(r"\{([^}]*)\}", lambda item: " " + item.group(1) + " ", bare)
    bare = bare.replace("|", " ").replace("(", " ").replace(")", " ")
    found = []
    for raw in bare.split():
        word = raw.strip(".,;:").casefold()
        if not word or word == lemma or word in _PREPS or word in ARTICLES:
            continue
        found.append(word)
    return found


def government(card, tokens, surface, lemma, morph, flex, reflexive):
    patterns = card.get('patterns', [])
    result = {'state': 'UNKNOWN', 'patterns': len(patterns), 'types': [], 'property': 'reggenza'}
    if not card.get('found'):
        return result
    usable = [p for p in patterns if not reflexive(p.get('text', ''), lemma) or surface.endswith('si')]
    if not usable:
        return result
    if not tokens and all(any(not s.get('optional') for s in p.get('slots', [])) for p in usable):
        return {**result, 'state': 'NONE'}
    checkable = 0
    contradicted = 0
    opaque = 0
    hits = []
    present = set(tokens)
    present.add(surface)
    for pat in usable:
        if any(word not in present for word in _anchors(pat.get('text') or '', lemma)):
            continue
        slots = pat.get('slots', [])
        required = [s for s in slots if not s.get('optional')]
        if len(required) > 1:
            opaque += 1
            continue
        targets = required or [s for s in slots if s.get('slot') in {'object', 'prep_compl', 'clausals'}]
        if not targets:
            opaque += 1
            continue
        if not tokens and not required:
            return {**result, 'state': 'PASS'}
        hit = next((s for s in targets if slot_fits(s, tokens, morph, flex)), None)
        if hit is not None:
            hits.append((pat, hit))
            continue
        checkable += 1
        if all(_contradicts(s, tokens, morph, flex) for s in targets):
            contradicted += 1
        else:
            opaque += 1
    if hits:
        return _choose_sense(result, hits, tokens)
    if checkable and contradicted == checkable and opaque == 0:
        return {**result, 'state': 'FAIL'}
    return result


def _choose_sense(result, hits, tokens):
    """Tra le accezioni sintatticamente possibili sceglie quella compatibile coi tipi noti."""
    from studio.services.oracle_porte_tpas import word_types
    known = set()
    for token in reversed(tokens):
        if token in ARTICLES or token in _PREPS or token in _FUSED:
            continue
        found = {item for item in (word_types(token) or []) if item and item != 'Anything'}
        if found:
            known = found
            break
    ranked = []
    for pat, hit in hits:
        types = [item for item in hit.get('types', []) if item and item != 'Anything']
        if not known or not types:
            score = 0
        elif known.intersection(types):
            score = 2
        elif known.isdisjoint(types):
            score = -1
        else:
            score = 0
        ranked.append((score, pat, hit))
    ranked.sort(key=lambda item: item[0], reverse=True)
    _score, pat, hit = ranked[0]
    return {
        **result,
        'state': 'PASS',
        'types': list(hit.get('types', [])),
        'subject_types': list(pat.get('subject_types') or []),
        'senses_seen': len(hits),
    }


def elided(token: str) -> list[str]:
    """l' si stacca sempre. un' e d' si staccano se la forma intera non esiste e il resto e' nominale."""
    if token.startswith("l'") and len(token) > 2:
        return ["l", token[2:]]
    if token.startswith("un'") and len(token) > 3:
        return _split_un(token)
    if token.startswith("d'") and len(token) > 2:
        return _split_if_nominal(token, "di")
    return []


def _split_un(token: str) -> list[str]:
    """un' e' una se il nome e' femminile, un se il nome e' solo maschile."""
    from studio.services.oracle_porte_verify import _feat, _morph
    if _morph(token):
        return []
    rest = token.split("'", 1)[1]
    genders = set()
    for row in _morph(rest):
        if row.get("upos") not in {"NOUN", "PROPN"}:
            continue
        gender = _feat(row.get("feats") or "", "Gender")
        if gender in {"Masc", "Fem"}:
            genders.add(gender)
    if genders == {"Masc"}:
        return ["un", rest]
    if "Fem" in genders:
        return ["una", rest]
    return []


def _split_if_nominal(token: str, left: str) -> list[str]:
    from studio.services.oracle_porte_verify import _morph
    if _morph(token):
        return []
    rest = token.split("'", 1)[1]
    if any(row.get("upos") in {"NOUN", "PROPN", "ADJ"} for row in _morph(rest)):
        return [left, rest]
    return []
