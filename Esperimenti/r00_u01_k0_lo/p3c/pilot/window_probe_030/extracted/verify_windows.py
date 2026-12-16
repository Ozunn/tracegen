"""Independent coverage checker, stdlib only. Run from any directory."""
import collections
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent
rows = json.loads((ROOT / 'CATALOG.json').read_text(encoding='utf-8'))
L = {tuple(row['forms']) for row in rows}
assert all(3 <= len(s) <= 8 and len(s) == len(set(s)) for s in L)
V = {w for s in L for w in s}
open_prefixes = {s[:i] for s in L for i in range(len(s))} - L
successors = {s: {t[len(s)] for t in L if len(t) > len(s) and t[:len(s)] == s} for s in open_prefixes}


def verify(pages, width):
    assert len(pages) == 100
    assert all(len(p) == len(set(p)) == 60 for p in pages)
    assert len(set(map(frozenset, pages))) == len(pages)
    assert set.union(*map(set, pages)) == V
    assert all(set(p) & successors[()] for p in pages)
    windows = 0
    for i in range(len(pages) - width + 1):
        available = set.union(*map(set, pages[i:i + width]))
        for pre in open_prefixes:
            # Direct catalogue scan; no assumption about the solver's matrix.
            assert any(t[:len(pre)] == pre and len(t) > len(pre) and t[len(pre)] in available and t[len(pre)] not in pre for t in L)
            windows += 1
    frequency = collections.Counter(w for p in pages for w in p)
    distances = collections.Counter()
    for i in range(len(pages)):
        for s in open_prefixes:
            distances[min(abs(i - j) for j, p in enumerate(pages) if set(p) & successors[s])] += 1
    return {'window':width,'n_pages':len(pages),'density':60,'distinct_pages':len(pages),'forms':len(V),'catalogue':len(L),'open_prefixes_including_root':len(open_prefixes),'start_forms':len(successors[()]),'window_checks':windows,'frequency_min':min(frequency.values()),'frequency_max':max(frequency.values()),'words_on_every_page':sum(v==len(pages) for v in frequency.values()),'starts_per_page_min':min(len(set(p)&successors[()]) for p in pages),'nearest_distance_counts':dict(sorted(distances.items())),'max_nearest_distance':max(distances),'first_closure_targets':sum(not any(t[:i] in L for i in range(1,len(t))) for t in L)}

if __name__ == '__main__':
    for name,width in [('PAGES.json',4),('PAGES_BALANCED.json',5)]:
        pages=json.loads((ROOT/name).read_text(encoding='utf-8'))
        print(json.dumps(verify(pages,width),ensure_ascii=False,indent=2))
