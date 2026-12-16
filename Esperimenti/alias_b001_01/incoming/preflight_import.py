"""Preflight pure Python. Does not write Tracegen's live database."""
import hashlib,json,sys,unicodedata,zipfile,collections
from pathlib import Path
ROOT=Path(__file__).resolve().parent

def require(ok,msg):
    if not ok: raise ValueError(msg)
def sha(s): return hashlib.sha256(s.encode('utf-8')).hexdigest()
def canon(s): return ' '.join(unicodedata.normalize('NFC',s).casefold().replace('’',"'").split())
def load(p): return [json.loads(l) for l in p.read_text(encoding='utf-8').splitlines() if l.strip()]
def plan(source, proposed, decisions, existing=()):
    require(len({x['id'] for x in source})==len(source),'duplicate source ID')
    src={x['id']:x for x in source};live={x['id']:x for x in existing}
    require(len(live)==len(existing),'duplicate live ID')
    require(len(decisions)==len(src) and {x['source_id'] for x in decisions}==set(src),'decision coverage')
    did={x['source_id']:x for x in decisions};seen=set();texts=set();used=set();adds=[];same=[];fragments=collections.defaultdict(list)
    for r in proposed:
        i=r['id'];t=r['text'];parts=r['parts'];refs=r['source_ids']
        require(i not in seen and canon(t) not in texts,'duplicate alias');seen.add(i);texts.add(canon(t))
        require(sha(t)==r['text_sha256'],'alias text hash')
        require(len(parts)==3 and all(p and p==p.strip() for p in parts) and ' '.join(parts)==t,'split mismatch')
        require(r['status']=='AI_PROPOSED' and r['human_approved'] is False and r['protected'] is False,'unexpected promotion')
        require(r['formal_status']=='UNKNOWN' and r['semantic_recombination_status']=='UNKNOWN','unexpected linguistic certification')
        require(r['editorial_type'] in ('REFLECTION','ADVICE') and r['alias_instruction']=='IMPORT_EXACT_NO_REWRITE','alias contract')
        require(len(refs)>0 and len(refs)==len(set(refs)) and not used.intersection(refs),'duplicate source use');used.update(refs)
        require(len(r['sources'])==len(refs) and {x['id'] for x in r['sources']}==set(refs),'source links')
        for link in r['sources']:
            j=link['id'];require(j in src,'source absent');orig=src[j]
            require(orig['rights']=='ADMISSIBLE' and link['rights']==orig['rights'],'rights mismatch')
            require(link['source_text_sha256']==sha(orig['text']),'source hash mismatch')
            require(did[j]['status']=='REINTERPRETED' and did[j]['output_id']==i,'decision mismatch')
        for k,p in enumerate(parts): fragments[canon(p)].append([i,k+1])
        if i in live:
            require(live[i]==r,'existing ID conflict; no overwrite');same.append(i)
        else:
            require(not any(canon(x['text'])==canon(t) for x in live.values()),'live text duplicate; review')
            adds.append(i)
    require(used=={x['source_id'] for x in decisions if x['status']=='REINTERPRETED'},'orphan decision')
    return {'insert_ids':adds,'unchanged_ids':same,'fragment_conflicts':{k:v for k,v in fragments.items() if len(v)>1},'production_allowed':False,'mode':'STAGING_ONLY'}

def main():
    with zipfile.ZipFile(sys.argv[1]) as z:source=list(map(json.loads,z.read('pensieri.jsonl').splitlines()))
    proposed=load(ROOT/'alias_output.jsonl');decisions=load(ROOT/'source_decisions.jsonl')
    a=plan(source,proposed,decisions);b=plan(source,proposed,decisions,proposed)
    require(len(a['insert_ids'])==len(proposed) and not b['insert_ids'] and len(b['unchanged_ids'])==len(proposed),'idempotence')
    for changed in ({**proposed[0],'text':proposed[0]['text']+'!'}, {**proposed[0],'human_approved':True}):
        try: plan(source,[changed]+proposed[1:],decisions)
        except ValueError: pass
        else: raise AssertionError('adversarial case accepted')
    print(json.dumps({'preflight':'PASS','idempotence':'PASS','negative_tests':2,'plan':a},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
