"""Independent P001 audit, Python stdlib only. No Tracegen writes.
Usage: python audit_rectangles.py P001_symboli.csv [report.json]
The proof assumes one independent Cartesian product per visible signature.
"""
import collections
import csv
import hashlib
import itertools
import json
import math
import pathlib
import sys
import unicodedata


def norm(s):
    return unicodedata.normalize('NFC', s).strip().casefold()


def domains(tuples):
    return [sorted(set(col)) for col in zip(*tuples)]


def count_product(tuples):
    return math.prod(map(len, domains(tuples)))


def graph_certificate(tuples):
    # Any closed rectangle is a clique: all pairwise hybrids must exist.
    universe = set(tuples)
    edges = [set() for _ in tuples]
    for i, a in enumerate(tuples):
        for j, b in enumerate(tuples[:i]):
            if all(t in universe for t in itertools.product(*(set(p) for p in zip(a, b)))):
                edges[i].add(j)
                edges[j].add(i)
    # A proper coloring bounds every clique, independently of optimality of coloring.
    colors = {}
    for i in sorted(range(len(tuples)), key=lambda i: (-len(edges[i]), i)):
        forbidden = {colors[j] for j in edges[i] if j in colors}
        colors[i] = next(c for c in range(len(tuples)) if c not in forbidden)
    assert all(colors[i] != colors[j] for i, adj in enumerate(edges) for j in adj)
    return dict(upper_bound=len(set(colors.values())), edges=sum(map(len, edges))//2,
                coloring=[colors[i] for i in range(len(tuples))])


def audit(path):
    with path.open(encoding='utf-8-sig', newline='') as f:
        rows = list(csv.DictReader(f, delimiter=';'))
    by_sig = collections.defaultdict(list)
    by_block = collections.defaultdict(list)
    by_symbol = collections.defaultdict(set)
    roles = collections.Counter()
    ids = set()
    tuples = set()
    for r in rows:
        t = tuple(norm(x) for x in r['parole'].split('|'))
        sig = tuple(r['simboli'].split())
        assert len(t) == len(sig) == int(r['lunghezza'])
        assert 3 <= len(t) <= 5 and all(t)
        assert sig[0] == 'square' and sig[-1] == 'circle' and len(set(sig)) == len(sig)
        assert tuple(norm(r['testo']).rstrip('.').split()) == t
        assert r['id'] not in ids and t not in tuples
        ids.add(r['id']); tuples.add(t)
        roles[r['tipo']] += 1
        by_sig[sig].append(t)
        by_block[(sig, r['blocco'])].append(t)
        for symbol, word in zip(sig, t):
            by_symbol[symbol].add(word)
    # Model with visible block keys: only choices from that block are legal.
    recovered = set()
    blocks = []
    for (sig, bid), ts in sorted(by_block.items()):
        d = domains(ts)
        product = set(itertools.product(*d))
        assert product == set(ts)
        recovered.update(product)
        blocks.append(dict(signature=sig, block=bid, n=len(ts), domains=d))
    assert recovered == tuples
    stats = []
    for sig, ts in sorted(by_sig.items(), key=lambda p: len(p[0])):
        d = domains(ts)
        local_product = math.prod(map(len, d))
        global_product = math.prod(len(by_symbol[s]) for s in sig)
        start_restricted_product = len(d[0]) * math.prod(len(by_symbol[s]) for s in sig[1:])
        cert = graph_certificate(ts)
        lower = max(b['n'] for b in blocks if tuple(b['signature']) == sig)
        stats.append(dict(signature=sig, sentences=len(ts), domain_sizes=list(map(len,d)),
                          signature_only_product=local_product, signature_only_intruders=local_product-len(ts),
                          global_symbol_product=global_product, start_signature_only_product=start_restricted_product,
                          max_rectangle_lower_bound=lower, max_rectangle_upper_bound=cert['upper_bound'],
                          exact_maximum=lower if lower==cert['upper_bound'] else None, certificate=cert))
    return dict(input_sha256=hashlib.sha256(path.read_bytes()).hexdigest(), rows=len(rows), roles=roles,
                unique_forms=len(set().union(*by_symbol.values())), signatures=stats,
                visible_block_model=dict(blocks=len(blocks), reachable=len(recovered), intruders=0, missing=0,
                                         caveat='Mathematical prototype only: requires visible signature AND block key on every selectable occurrence.'),
                blocks=blocks)


if __name__ == '__main__':
    result = audit(pathlib.Path(sys.argv[1]))
    text = json.dumps(result, ensure_ascii=False, indent=2)
    if len(sys.argv)>2:
        pathlib.Path(sys.argv[2]).write_text(text+'\n', encoding='utf-8')
    else:
        print(text)
