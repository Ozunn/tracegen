"""Conservative argument-shape recognition; no claim of full syntax/semantics."""
from __future__ import annotations

ARTICLES = {'il','lo','la','l','un','una','uno','i','gli','le','ogni'}


def shape(tokens, morph, flex):
    if not tokens:
        return 'EMPTY'
    # Free relatives function as a nominal argument, not as a bare infinitive.
    if len(tokens) >= 3 and tuple(tokens[:2]) in {('ciò','che'),('quello','che'),('quella','che'),('quelli','che'),('quelle','che')}:
        return 'NP'
    if tokens[0] == 'che' and len(tokens) > 1:
        return 'CHE_CLAUSE'
    if tokens[0] in ARTICLES:
        # Do not let an infinitive nested in a nominal complement change its type.
        if len(tokens) < 2:
            return 'UNKNOWN'
        for token in tokens[1:]:
            readings = morph(token)
            tags = {r.get('upos') for r in readings}
            if tags & {'NOUN','PROPN'} or any('NOUN' in r.get('pos','').upper() for r in flex(token)):
                # Ambiguous finite verb/noun still needs contextual analysis.
                if 'VERB' in tags:
                    return 'UNKNOWN'
                return 'NP'
            if tags == {'ADJ'}:
                continue
            return 'UNKNOWN'
        return 'UNKNOWN'
    readings = morph(tokens[0])
    tags = {r.get('upos') for r in readings}
    inf = any(r.get('upos') == 'VERB' and 'VerbForm=Inf' in r.get('feats','').split('|') for r in readings)
    if inf and not tags & {'NOUN','PROPN','PRON','ADJ'}:
        return 'INF_CLAUSE'
    if tags and tags <= {'NOUN','PROPN','PRON'}:
        return 'NP'
    return 'UNKNOWN'


def slot_fits(slot, tokens, morph, flex):
    kind = shape(tokens, morph, flex)
    typ = slot.get('slot')
    if typ == 'object':
        return kind == 'NP'
    if typ == 'clausals':
        return kind in {'INF_CLAUSE','CHE_CLAUSE'}
    if typ == 'prep_compl':
        return len(tokens) > 1 and tokens[0] in set(slot.get('preps',[])) and shape(tokens[1:],morph,flex) not in {'EMPTY','UNKNOWN'}
    # Predicative complements and multi-slot patterns need a parse, not a guess.
    return False


def government(card, tokens, surface, lemma, morph, flex, reflexive):
    patterns = card.get('patterns',[])
    result = {'state':'UNKNOWN','patterns':len(patterns),'types':[]}
    if not card.get('found'):
        return result
    usable = [p for p in patterns if not reflexive(p.get('text',''),lemma) or surface.endswith('si')]
    for pat in usable:
        slots = pat.get('slots',[])
        required = [s for s in slots if not s.get('optional')]
        if len(required) > 1:
            continue  # no one-complement proof of a multi-argument pattern
        if not tokens and not required:
            return {**result,'state':'PASS'}
        candidates = required or slots
        for s in candidates:
            if slot_fits(s,tokens,morph,flex):
                return {**result,'state':'PASS','types':list(s.get('types',[]))}
    if not tokens and usable and all(any(not s.get('optional') for s in p.get('slots',[])) for p in usable):
        return {**result,'state':'NONE'}
    # Lack of a matching entry is not a proof of ungrammaticality.
    return result
