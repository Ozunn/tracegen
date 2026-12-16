"""Build direct lookup and prove domain coverage and textual injectivity."""
from pathlib import Path
import json, random, math, itertools
from collections import Counter
from build_banks import candidates, norm
ROOT=Path(__file__).parent

def build():
    refl,adv,core,end=candidates()
    initial=[(x,'RIFLESSIONE') for x in refl]+[(x,'CONSIGLIO') for x in adv]
    random.Random(12).shuffle(initial)
    rows=[]; choices=[]
    for bank, items in enumerate([initial,[(x,None) for x in core],[(x,None) for x in end]],1):
        ids=[]
        for text,kind in items:
            n=len(rows)+1; ids.append(n)
            rows.append({'id':n,'bank':bank,'text':text,'type':kind,'status':'AI_PROPOSED'})
        random.Random(20261214+bank).shuffle(ids);choices.append(ids)
    return {'schema':'D4_DIRECT_DENSE_V1','rows':rows,'choices':choices}

def check(d):
    rows=d['rows'];choices=d['choices']; lookup={r['id']:r for r in rows}
    assert list(lookup)==list(range(1,len(rows)+1))
    assert len(set(norm(r['text']) for r in rows))==len(rows)
    for i, ids in enumerate(choices,1):
        assert len(set(ids))==len(ids)
        assert set(ids)=={r['id'] for r in rows if r['bank']==i}
        seqs={tuple(norm(lookup[k]['text']).split()) for k in ids}
        if i<3:
            assert all(not any(s[:j] in seqs for j in range(1,len(s))) for s in seqs), 'not prefix-free'
    assert all(r['text'].endswith(':') if r['type']=='RIFLESSIONE' else not r['text'].endswith(':') for r in rows if r['bank']==1)
    assert all(r['text'].endswith('.') for r in rows if r['bank']==3)
    sizes=list(map(len,choices)); total=math.prod(sizes)
    counts=Counter(r['type'] for r in rows if r['bank']==1)
    kind_counts={k:v*sizes[1]*sizes[2] for k,v in counts.items()}
    assert kind_counts['RIFLESSIONE']*5==total*4
    words=[w for r in rows for w in r['text'].split()]
    return {'banks':sizes,'fragments':len(rows),'text_words':len(words), 'distinct_normalized_whitespace_tokens':len(set(norm(w).strip('.,:;!?') for w in words)), 'distinct_complete_formulations':total,'proof':'prefix-free first and second banks; unique third bank; direct product; no filtering', 'editorial_intent_counts':kind_counts,'semantic_status':'NOT_CERTIFIED','construction':'controlled templates; not individually authored or reviewed'}

def decode(d,ids):
    assert len(ids)==3 and all(n in g for n,g in zip(ids,d['choices']))
    return ' '.join(d['rows'][n-1]['text'] for n in ids)

if __name__=='__main__':
    d=build(); report=check(d)
    (ROOT/'dictionary.json').write_text(json.dumps(d,ensure_ascii=False,indent=2),encoding='utf-8')
    (ROOT/'report_model.json').write_text(json.dumps(report,ensure_ascii=False,indent=2),encoding='utf-8')
    rng=random.Random(44); sample=[{'ids':ids,'text':decode(d,ids)} for _ in range(100) for ids in [[rng.choice(g) for g in d['choices']]]]
    (ROOT/'sample100.json').write_text(json.dumps(sample,ensure_ascii=False,indent=2),encoding='utf-8')
    print(report)
