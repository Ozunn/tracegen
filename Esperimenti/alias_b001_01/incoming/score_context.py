"""Independent scoring contract: no parser, no model, no runtime dependency.
Usage: python -X utf8 score_context.py predictions.jsonl
Each prediction: id, text, formal (PASS/FAIL/UNKNOWN), main_predicate,
semantic (PASS/FAIL/UNKNOWN/REVIEW). Do not train or tune on these cases.
"""
import json, sys, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parent
STATES={'PASS','FAIL','UNKNOWN'}
SEM={'PASS','FAIL','UNKNOWN','REVIEW'}

def norm(s): return unicodedata.normalize('NFC',s).casefold()
def load():
    out={}
    for line in (ROOT/'benchmark.tsv').read_text(encoding='utf-8').splitlines():
        i,f,h,s,t=line.split('\t');out[i]={'id':i,'formal':f,'heads':h.split('|'),'semantic':s,'text':t}
    return out

def score(rows):
    gold=load(); seen=set(); report={'n':len(gold),'answered':0,'correct_decisions':0,'false_accept':0,'false_reject':0,'unknown':0,'root_mismatch':0,'root_missing':0,'policy_false_accept':0,'policy_review_bypassed':0,'missing':[],'errors':[]}
    for p in rows:
        i=p['id'];assert i in gold and i not in seen;seen.add(i);g=gold[i]
        assert p['text']==g['text'],f'{i}: text changed'
        f=p['formal'];s=p['semantic'];assert f in STATES and s in SEM
        if f=='UNKNOWN': report['unknown']+=1
        else:
            report['answered']+=1
            if f==g['formal']:report['correct_decisions']+=1
            else:
                k='false_accept' if f=='PASS' else 'false_reject';report[k]+=1;report['errors'].append([i,k])
        if g['formal']=='PASS' and f=='PASS':
            h=p.get('main_predicate','')
            if not h: report['root_missing']+=1;report['errors'].append([i,'root_missing'])
            elif norm(h) not in map(norm,g['heads']):report['root_mismatch']+=1;report['errors'].append([i,'root_mismatch'])
        if s=='PASS' and g['semantic'] in ('FAIL','REVIEW'):
            k='policy_false_accept' if g['semantic']=='FAIL' else 'policy_review_bypassed';report[k]+=1;report['errors'].append([i,k])
    report['missing']=sorted(set(gold)-seen)
    report['coverage']=report['answered']/report['n']
    report['accuracy_answered']=report['correct_decisions']/report['answered'] if report['answered'] else None
    report['gate_regression_only']=not report['missing'] and all(report[k]==0 for k in ('false_accept','false_reject','root_mismatch','root_missing','policy_false_accept','policy_review_bypassed')) and report['correct_decisions']==report['n']
    return report

def selftest():
    g=load(); base=[{'id':i,'text':r['text'],'formal':r['formal'],'main_predicate':r['heads'][0],'semantic':'UNKNOWN'} for i,r in g.items()]
    assert score(base)['gate_regression_only']
    assert not score([{**r,'formal':'UNKNOWN'} for r in base])['gate_regression_only']
    assert score([{**r,'formal':'PASS'} for r in base])['false_accept']==6
    wrong=[{**r,'main_predicate':'cambia'} if r['id']=='C01' else r for r in base]
    assert score(wrong)['root_mismatch']==1
    assert not score(base[:-1])['gate_regression_only']
    sem=[{**r,'semantic':'PASS'} for r in base]
    assert score(sem)['policy_false_accept']==3
    print('6 self-tests PASS (synthetic predictions, not parser evaluation)')
if __name__=='__main__':
    if len(sys.argv)==1: selftest()
    else: print(json.dumps(score([json.loads(l) for l in Path(sys.argv[1]).read_text(encoding='utf-8').splitlines() if l.strip()]),ensure_ascii=False,indent=2))
