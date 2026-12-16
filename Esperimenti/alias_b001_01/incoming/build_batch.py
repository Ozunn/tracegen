"""Confeziona le riscritture editoriali esplicite; non genera testi."""
import collections, hashlib, json, re, sys, unicodedata, zipfile
from pathlib import Path
ROOT = Path(__file__).resolve().parent

def digest(b): return hashlib.sha256(b).hexdigest()
def canon(s):
    return ' '.join(unicodedata.normalize('NFC', s).casefold().replace('’', "'").split())
def write_jsonl(name, rows):
    (ROOT/name).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in rows),encoding='utf-8')

def main():
    path=Path(sys.argv[1])
    assert digest(path.read_bytes())=='e7820b544385d67e255707ba446b4c10d494c1c46f90d204dfe6b683cbc5a4cd'
    with zipfile.ZipFile(path) as z:
        raw=z.read('pensieri.jsonl')
    source={x['id']:x for x in map(json.loads,raw.splitlines())}
    assert len(source)==928
    output=[]; used=set()
    for row in (ROOT/'editorial.tsv').read_text(encoding='utf-8').splitlines():
        ids,kind,_old_hint,concept,text=row.split('\t')
        refs=['B001-'+f'{int(i):04d}' for i in ids.split(',')]
        assert not used.intersection(refs)
        used.update(refs)
        parts=[p.strip() for p in text.split('|')]; assert len(parts)==3 and all(parts)
        txt=' '.join(parts)
        assert kind in ('R','C') and txt[0].isupper() and txt.endswith(('.', '?'))
        sources=[{**{k:source[i][k] for k in ('id','author','source_title','source_url','edition','license','rights','provenance')}, 'source_text_sha256':digest(source[i]['text'].encode('utf-8'))} for i in refs]
        output.append({'id':'B001-GPT-'+refs[0][-4:], 'source_ids':refs,'text':txt,'text_sha256':digest(txt.encode()),'parts':parts,'editorial_type':'REFLECTION' if kind=='R' else 'ADVICE','concept':concept,'sources':sources,'origin':'EXTERNAL_AI_REINTERPRETATION','status':'AI_PROPOSED','human_approved':False,'rights_status':'SOURCE_DECLARED_ADMISSIBLE_RECHECK_REQUIRED','split_status':'PROPOSED_NOT_LMP_VERIFIED','formal_status':'UNKNOWN','semantic_recombination_status':'UNKNOWN','alias_instruction':'IMPORT_EXACT_NO_REWRITE','protected':False})
    assert len({canon(x['text']) for x in output})==len(output)
    assert len({canon(x['concept']) for x in output})==len(output)
    originals={canon(x['text']) for x in source.values()}
    assert not any(canon(x['text']) in originals for x in output)
    excluded={5:'RELIGIOUS_PUNISHMENT',25:'RELIGIOUS_DOCTRINE',63:'GENDER_STEREOTYPE',64:'GENDER_STEREOTYPE',117:'SUFFERING_ROMANTICIZATION_RISK',173:'RELIGIOUS_DOCTRINE',245:'METAPHYSICAL_ASSERTION',310:'OBSOLETE_MEDICAL_THEORY',419:'DEHUMANIZATION',438:'CLASS_STEREOTYPE'}
    context={3:'MISSING_REFERENT',39:'RELIGIOUS_METAPHOR_CONTEXT',41:'OCR_AND_CONTEXT',42:'DEPENDENT_ON_0041',76:'DIALOGUE_PAIR_0077',77:'DIALOGUE_PAIR_0076',94:'PAIR_0095',95:'PAIR_0094',98:'PAIR_0099',99:'PAIR_0098',107:'DIALOGUE_CONTEXT',127:'DEPENDENT_ON_0128',128:'DEPENDENT_ON_0127',146:'PAIR_0147',147:'PAIR_0146',160:'OCR_CONTEXT',197:'PAIR_0198',198:'PAIR_0197',202:'TRUNCATED_OCR',205:'TRUNCATED_OCR',224:'NEAR_DUPLICATE_0041',225:'NEAR_DUPLICATE_0042',248:'PAIR_0249',249:'PAIR_0248'}
    index={i:x['id'] for x in output for i in x['source_ids']}
    decisions=[]
    for i,x in source.items():
        n=int(i[-4:]); state='PENDING_REVIEW'; reason='NOT_ADJUDICATED_IN_SUBLOT_01'
        if i in index: state='REINTERPRETED';reason='AI_EDITORIAL_PROPOSAL'
        elif n in excluded: state='EXCLUDED_THIS_WAVE';reason=excluded[n]
        elif n in context: state='DEFER_CONTEXT';reason=context[n]
        decisions.append({'source_id':i,'status':state,'reason':reason,'output_id':index.get(i)})
    write_jsonl('alias_output.jsonl',output);write_jsonl('source_decisions.jsonl',decisions)
    (ROOT/'lettura.txt').write_text('\n'.join(f"{x['id']} — {' / '.join(x['source_ids'])} — {x['text']}" for x in output)+'\n',encoding='utf-8')
    parts=[p for x in output for p in x['parts']]
    words=re.findall(r"[^\W\d_]+(?:['’][^\W\d_]+)*",' '.join(x['text'] for x in output).casefold(),re.UNICODE)
    freq=collections.Counter(words)
    report={'source_sha256':digest(raw),'source_zip_sha256':digest(path.read_bytes()),'source_rows':len(source),'alias_rows':len(output),'source_decisions':dict(collections.Counter(x['status'] for x in decisions)),'editorial_type':dict(collections.Counter(x['editorial_type'] for x in output)),'authors':dict(collections.Counter(x['sources'][0]['author'] for x in output)),'word_tokens':len(words),'word_forms':len(freq),'fragments':len(parts),'distinct_fragments':len({canon(p) for p in parts}),'exact_alias_duplicates':0,'source_identity_aliases':0,'most_frequent':freq.most_common(20),'limits':['No LMP replay or semantic closure','No human approval','Rights inherited from source declaration; no legal certification','No comparison to all live aliases','No production book']}
    (ROOT/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8');print(json.dumps(report,ensure_ascii=False,indent=2))
if __name__=='__main__':main()
