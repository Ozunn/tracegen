import csv,json,random,itertools,hashlib
from pathlib import Path
from collections import Counter,defaultdict
ROOT=Path(__file__).resolve().parent
rows=list(csv.DictReader((ROOT/'P001_symboli.csv').open(encoding='utf-8-sig'),delimiter=';'))
assert len(rows)==len({r['id'] for r in rows})==len({r['testo'] for r in rows})==1000
rng=random.Random(20261214)
# Shuffle entire record assignment, not each component independently.
rng.shuffle(rows)
entries=[]
for i,r in enumerate(rows):
    words=r['parole'].split(' | ')
    assert ' '.join(words).capitalize()+'.'==r['testo']
    cut=len(words)//2
    entries.append(dict(code=f'{i:03d}',id=r['id'],tipo=r['tipo'],text=r['testo'],a=' '.join(words[:cut]).capitalize(),b=' '.join(words[cut:])+'.',a_code=f'0{i:03d}',b_code=f'1{i:03d}'))
words=sorted({w for r in rows for w in r['parole'].split(' | ')})
ids={w:f'{i+1:03d}' for i,w in enumerate(words)}
lookup={e['code']:e for e in entries}
assert len(lookup)==1000
for a,b in itertools.product(range(100),range(10)):
    e=lookup[f'{a:02d}{b}'];assert e['a']+' '+e['b']==e['text']
# independent lookup from the two printed banks
bank_a={e['a_code']:e['a'] for e in entries}; bank_b={e['b_code']:e['b'] for e in entries}
recovered={bank_a['0'+f'{a:02d}{b}']+' '+bank_b['1'+f'{a:02d}{b}'] for a,b in itertools.product(range(100),range(10))}
assert recovered=={r['testo'] for r in rows}
# Factorized model: group and two independent indices; all other positions fixed.
groups=defaultdict(list)
for r in rows:groups[r['blocco']].append(r)
blocks=[]; factored=set()
group_keys=sorted(groups);rng.shuffle(group_keys)
for g,key in enumerate(group_keys):
    rr=groups[key]; tuples={tuple(r['parole'].split(' | ')) for r in rr}
    domains=[sorted({t[i] for t in tuples}) for i in range(len(next(iter(tuples))))]
    assert sorted(map(len,domains))==[1]*(len(domains)-2)+[5,5]
    assert set(itertools.product(*domains))==tuples
    assert len({r['tipo'] for r in rr})==1
    block={'code':f'{g:02d}','block':key,'tipo':rr[0]['tipo'],'domains':[[ids[w] for w in d] for d in domains]}
    blocks.append(block)
    for i,j in itertools.product(range(5),repeat=2):
        indices=iter([i,j]); seq=[d[next(indices)] if len(d)>1 else d[0] for d in domains];factored.add(' '.join(seq).capitalize()+'.')
assert factored==recovered
sel_a=[f'{i:02d}' for i in range(100)];sel_b=[str(i) for i in range(10)];rng.shuffle(sel_a);rng.shuffle(sel_b)
report={'source_sha256':hashlib.sha256((ROOT/'P001_symboli.csv').read_bytes()).hexdigest(),'seed':20261214,'D1':{'valid_keys':1000,'unique_outputs':len(recovered),'intruders':0,'missing':0,'types':dict(Counter(e['tipo'] for e in entries)),'chunk_entries':2000,'unique_chunks_A':len(set(bank_a.values())),'unique_chunks_B':len(set(bank_b.values()))},'D2_dictionary':{'forms':len(words),'word_refs':sum(int(r['lunghezza']) for r in rows),'index_rows':1000},'D3_factorized':{'keys':40*5*5,'unique_outputs':len(factored),'intruders':0,'missing':0,'groups':len(blocks),'domain_word_refs':sum(sum(map(len,b['domains'])) for b in blocks),'dictionary_forms':len(words),'types':dict(Counter(e['tipo'] for e in entries))},'examples':[lookup[i] for i in ('074','427','742','999')],'status':'EXPERIMENTAL_CANDIDATES_ONLY'}
for name,obj in [('REPORT.json',report),('decoder.json',{'entries':entries,'selection_a':sel_a,'selection_b':sel_b,'dictionary':{v:k for k,v in ids.items()},'blocks':blocks})]:
    (ROOT/name).write_text(json.dumps(obj,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2))
