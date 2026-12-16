"""Conservative checks alongside metro_clause, not a complete grammar parser.
This module never promotes a heuristic PASS to a formal production PASS.
"""
from __future__ import annotations


def features(reading: dict) -> dict:
    return dict(piece.split('=', 1) for piece in str(reading.get('feats') or '').split('|') if '=' in piece)


def diagnose(tokens: list[dict], main_predicate: str) -> dict:
    words = [t for t in tokens if t.get('kind') == 'word']
    errors, unknown = [], []
    if not words:
        return {'formal': 'UNKNOWN', 'errors': [], 'unknown': ['EMPTY_INPUT']}
    for t in words:
        if not t.get('readings'):
            unknown.append('UNRESOLVED_TOKEN:' + str(t.get('form')))
    tail = words[-1]
    rr = tail.get('readings') or []
    if rr and all(r.get('upos') == 'DET' and features(r).get('PronType') == 'Art' for r in rr):
        errors.append('TRAILING_ARTICLE')
    # Restricted, unequivocal case: sentence-initial io/tu/noi/voi immediately
    # followed by the unique candidate finite verb (no subordinate or intervening NP).
    # More complex subjects require a real contextual analysis, not a guess.
    if len(tokens) >= 2 and tokens[0].get('kind') == tokens[1].get('kind') == 'word':
        a, b = tokens[:2]
        if a.get('form') in {'io', 'tu', 'noi', 'voi'} and b.get('form') == main_predicate:
            subject = {(features(r).get('Person'), features(r).get('Number'))
                       for r in a.get('readings', []) if r.get('upos') == 'PRON'}
            verbs = [r for r in b.get('readings', []) if r.get('upos') in {'VERB', 'AUX'} and features(r).get('VerbForm') == 'Fin']
            person = {(features(r).get('Person'), features(r).get('Number')) for r in verbs}
            if subject and person and all(p and n for p, n in subject | person) and not subject & person:
                errors.append('EXPLICIT_SUBJECT_PERSON_NUMBER_MISMATCH')
    return {'formal': 'FAIL' if errors else 'UNKNOWN', 'errors': errors,
            'unknown': unknown or ([] if errors else ['FULL_CONTRACT_NOT_PROVEN'])}


def annotate(metro_result: dict, tokens: list[dict]) -> dict:
    result = dict(metro_result)
    checked = diagnose(tokens, str(result.get('main_predicate') or ''))
    result['heuristic_formal'] = result.get('formal', 'UNKNOWN')
    result['production_formal'] = checked['formal']
    result['production_reasons'] = checked['errors'] + checked['unknown']
    result['production_admitted'] = False
    return result
