"""Independent tiny exhaustive fixtures; not a Tracegen patch or linguistic verifier."""
from itertools import product, permutations
from collections import Counter
import json
import unicodedata
from pathlib import Path


def norm(s):
    return ' '.join(unicodedata.normalize('NFC', s).replace('’', "'").casefold().split())


def domains(anchors):
    return tuple(tuple(sorted({a['parts'][r] for a in anchors})) for r in range(3))


def sentences(anchors):
    return [norm(' '.join(t)) for t in product(*domains(anchors))]


def audit(before, after):
    a = [x for g in before.values() for x in g]
    b = [x for g in after.values() for x in g]
    assert Counter(x['id'] for x in a) == Counter(x['id'] for x in b)
    assert all(len(g) > 0 for g in after.values())
    original = {norm(' '.join(x['parts'])) for x in a}
    previous = set(s for g in before.values() for s in sentences(g))
    current_list = [s for g in after.values() for s in sentences(g)]
    current = set(current_list)
    moved = sum(x['origin'] != door for door, g in after.items() for x in g)
    mixed = sum(len({x['origin'] for x in g}) > 1 for g in after.values())
    return {'anchors': len(a), 'preserved': len(original & current),
            'moved': moved, 'mixed_doors': mixed,
            'paths': len(current_list), 'distinct': len(current),
            'old_paths_distinct': len(previous),
            'new_texts': len(current - previous), 'lost_old_texts': len(previous-current)}


def make(n):
    # Synthetic distinct tokens; explicitly not Italian or editorial evidence.
    return {str(i): [{'id': f'{i}:{j}', 'origin': str(i),
                     'parts': [f'a{i}{j}', f'b{i}{j}', f'c{i}{j}.']}
                    for j in range(2)] for i in range(n)}


def exhaustive_mixed_max(before):
    keys = list(before)
    anchors = [x for g in before.values() for x in g]
    best = None
    for p in permutations(anchors):
        after = {k: list(p[2*i:2*i+2]) for i,k in enumerate(keys)}
        r = audit(before, after)
        if r['mixed_doors'] == len(keys) and (best is None or r['moved'] > best['moved']):
            best = r
    return best


def run():
    two = exhaustive_mixed_max(make(2))
    three = exhaustive_mixed_max(make(3))
    assert two == {'anchors':4,'preserved':4,'moved':2,'mixed_doors':2,'paths':16,'distinct':16,'old_paths_distinct':16,'new_texts':12,'lost_old_texts':12}
    assert three == {'anchors':6,'preserved':6,'moved':6,'mixed_doors':3,'paths':24,'distinct':24,'old_paths_distinct':24,'new_texts':18,'lost_old_texts':18}
    # Pairwise projection accepts all pairs, but a ternary constraint fails.
    all_t = set(product(range(2),repeat=3))
    permitted = all_t - {(1,1,1)}
    assert all(len({(t[i],t[j]) for t in permitted}) == 4 for i,j in [(0,1),(0,2),(1,2)])
    assert all_t - permitted == {(1,1,1)}
    # Unique fragments alone do not ensure unique assembled texts.
    # Exact same ending in a second door would already violate fragment uniqueness;
    # use a boundary shift across the final two roles as well.
    parts = [('La','cura cambia','ogni cosa.'),('La cura','cambia ogni','cosa.')]
    assert len({norm(x) for t in parts for x in t}) == 6
    assert len({norm(' '.join(t)) for t in parts}) == 1
    # Reference capacities are illustrative, not semantic proof.
    r,c = 19*100*80*100, 5*76*100*100
    assert r == 4*c
    return {'status':'PASS_FIXTURES_ONLY', 'two_doors':two,'three_doors':three,
            'pairwise_counterexample':{'paths':8,'forbidden':1,'all_pairs_present':True},
            'boundary_duplicate':{'unique_fragments':6,'paths':2,'texts':1},
            'reference':{'pages':100,'fragment_slots':19*280+5*276,'paths':r+c,'reflection_paths':r,'advice_paths':c,'uniform_door_advice_probability':5/24},
            'limits':'Synthetic exhaustive fixtures, no LMP, no semantic or Windows GUI evidence.'}

if __name__ == '__main__':
    print(json.dumps(run(), ensure_ascii=False, indent=2))
