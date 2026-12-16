"""Independent checks of the diagnostic layout and exact cartesian closure."""
import itertools, json, hashlib, pathlib, unicodedata, re
import fitz
ROOT=pathlib.Path(__file__).resolve().parents[1]

def canon(s):return ' '.join(unicodedata.normalize('NFC',s).casefold().replace('’',"'").split())

def verify():
    p=json.loads((ROOT/'data/pilot.json').read_text(encoding='utf8'))
    m=json.loads((ROOT/'page_manifest.json').read_text(encoding='utf8'))
    d=fitz.open(ROOT/'Oracolo_B001_01_DIAGNOSTICO.pdf')
    incoming=ROOT/'replay/incoming/alias_output.jsonl'
    assert hashlib.sha256(incoming.read_bytes()).hexdigest()==p['source_sha256']
    source={r['id']:r for r in map(json.loads,incoming.read_text(encoding='utf8').splitlines())}
    assert len(d)==100 and all(abs(x.rect.width-419.5276)<.01 and abs(x.rect.height-595.2756)<.01 for x in d)
    assert len(m)==96
    domains={f['letter']:f['banks'] for f in p['families']}
    assert len(domains)==24
    texts={}; fragments=[]; printed=0; links=0
    for k,f in enumerate(p['families']):
        letter,banks=f['letter'],f['banks']; cp=d[4+k]
        ch=m[k];assert ch['family']==letter and ch['counts']==list(map(len,banks))
        assert len(cp.get_links())==3+sum(map(len,banks))
        for role,bank in enumerate(banks):
            page=28+3*k+role; entry=m[24+3*k+role];pg=d[page]
            assert entry['page']==page+1 and entry['family']==letter and entry['role']==role
            assert [r['text'] for r in entry['records']]==bank
            # Exactly one printed record per bank entry, with ordered number in the same line.
            words=pg.get_text('words')
            for i,r in enumerate(entry['records'],1):
                x,y=r['x'],pg.rect.height-r['y']; right=x+r['label_width']+r['text_width']
                txt=pg.get_textbox(fitz.Rect(x-.3,y-14,right+.4,y+4)).strip()
                assert canon(txt)==canon(f'{i} {r["text"]}'),(letter,role,i,txt)
                printed+=1
            destinations=[l for l in cp.get_links() if l.get('page')==page or l.get('page')==str(page+1)]
            assert len(destinations)==len(bank)+1
            # Match number-link rectangles to printed digits; verify landing y near fragment.
            for l in destinations:
                rect=l['from']; lab=cp.get_textbox(rect).strip()
                if lab.startswith('p.'):continue
                assert lab.isdigit(),(letter,role,lab)
                n=int(lab);assert 1<=n<=len(bank)
                assert abs(l['to'].y-(pg.rect.height-min(pg.rect.height,entry['records'][n-1]['y']+20)))<1
                links+=1
            fragments.extend(bank)
        for ns in itertools.product(*(range(1,len(b)+1) for b in banks)):
            text=' '.join(banks[j][n-1] for j,n in enumerate(ns));assert canon(text) not in texts
            texts[canon(text)]=(letter,ns)
    assert len(fragments)==len(set(map(canon,fragments)))==25
    assert len(texts)==len(p['tuples'])==20
    assert {canon(t['text']) for t in p['tuples']}==set(texts)
    for r in p['originals']:
        assert r['text']==source[r['id']]['text'] and r['text_sha256']==source[r['id']]['text_sha256']
        assert texts[canon(r['text'])]==(r['door'],tuple(r['coordinates']))
    assert sum(t['type']=='ADVICE' for t in p['tuples'])==4
    assert all(t['production_allowed'] is False for t in p['tuples'])
    return {'pages':len(d),'populated_doors':5,'populated_text_pages':15,'empty_text_pages':57,'printed_fragments':printed,'verified_number_links':links,'distinct_fragments':len(fragments),'distinct_texts':len(texts),'originals_preserved':len(p['originals']),'reflections':16,'advice':4,'linguistic_contract':'UNKNOWN','editorial_approval':'NONE','production':False}
if __name__=='__main__':print(json.dumps(verify(),indent=2,ensure_ascii=False))
