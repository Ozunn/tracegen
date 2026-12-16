"""Independent standard-library replay. Reads the frozen decoder; does not regenerate it."""
import csv,json,itertools,hashlib
from collections import Counter
from pathlib import Path
R=Path(__file__).resolve().parent
raw=(R/'P001_symboli.csv').read_bytes()
rows=list(csv.DictReader(raw.decode('utf-8-sig').splitlines(),delimiter=';'))
corpus={r['testo']:r['tipo'] for r in rows}
d=json.loads((R/'decoder.json').read_text());report=json.loads((R/'REPORT.json').read_text())
assert hashlib.sha256(raw).hexdigest()==report['source_sha256']
assert len(rows)==len(corpus)==1000
assert sorted(d['selection_a'])==[f'{i:02d}' for i in range(100)]
assert sorted(d['selection_b'])==[str(i) for i in range(10)]
a={e['a_code']:e['a'] for e in d['entries']};b={e['b_code']:e['b'] for e in d['entries']}
assert len(a)==len(b)==1000
keys=[x+y for x,y in itertools.product(d['selection_a'],d['selection_b'])]
out=[a['0'+k]+' '+b['1'+k] for k in keys]
assert len(set(out))==len(out)==1000 and set(out)==set(corpus)
assert Counter(corpus[t] for t in out)=={'RIFLESSIONE':800,'CONSIGLIO_DIRETTO':200}
assert a['0742']+' '+b['1074'] not in corpus  # mismatched addresses are not legal choices
assert set(a)=={'0'+k for k in keys} and set(b)=={'1'+k for k in keys}
blocks={g['code']:g for g in d['blocks']};assert set(blocks)=={f'{i:02d}' for i in range(40)}
words=d['dictionary']; assert len(words)==len(set(words.values()))==291
out=[]
for g,i,j in itertools.product(blocks,range(1,6),range(1,6)):
    block=blocks[g];choices=iter([i-1,j-1]);seq=[]
    assert sorted(map(len,block['domains']))==[1]*(len(block['domains'])-2)+[5,5]
    for domain in block['domains']:
        seq.append(words[domain[next(choices) if len(domain)>1 else 0]])
    thought=' '.join(seq).capitalize()+'.';assert corpus[thought]==block['tipo'];out.append(thought)
assert len(set(out))==1000 and set(out)==set(corpus)
assert Counter(corpus[t] for t in out)=={'RIFLESSIONE':800,'CONSIGLIO_DIRETTO':200}
print('D1 + D3: 1000 legal keys each; 1000 exact distinct outputs; 0 missing, 0 outsiders; 800/200. Negative crossed-key control PASS.')
