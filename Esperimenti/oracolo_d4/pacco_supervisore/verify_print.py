"""Independent comparison of the printed PDF against the exact dictionary.
Requires PyMuPDF. Does not assess philosophical quality or paper ergonomics.
"""
import collections, itertools, json, math, re, unicodedata
from pathlib import Path
import fitz
ROOT=Path(__file__).parent

def normalized(s):
    return ' '.join(unicodedata.normalize('NFC',s).casefold().replace('’',"'").split())

def check():
    d=json.loads((ROOT/'dictionary.json').read_text(encoding='utf-8'))
    man=json.loads((ROOT/'page_manifest.json').read_text(encoding='utf-8'))
    doc=fitz.open(ROOT/'Oracolo_D4_100p_A5_DIAGNOSTICO.pdf')
    assert len(doc)==100
    lookup={r['id']:r for r in d['rows']}
    assert sorted(lookup)==list(range(1,4201)) and len(d['rows'])==4200
    assert [m['page'] for m in man]==list(range(5,101))
    observed_choices=[[],[],[]];printed={}; overlaps=[]; bounds=[]
    for m in man:
        page=doc[m['page']-1]; assert abs(page.rect.width-148*72/25.4)<.02 and abs(page.rect.height-210*72/25.4)<.02
        # Crop body, excluding the running header and page number.
        words=page.get_text('words',clip=fitz.Rect(0,16*72/25.4,page.rect.width,page.rect.height-14*72/25.4),sort=False)
        tokens=[w[4] for w in words]
        if m['kind']=='choice':
            assert all(re.fullmatch(r'\d{4}',t) for t in tokens), (m['page'],tokens[:10])
            nums=list(map(int,tokens));assert nums==m['ids'],m['page']
            observed_choices[m['bank']-1].extend(nums)
        else:
            entries={}; rid=None
            for tok in tokens:
                if re.fullmatch(r'\d{4}',tok):
                    rid=int(tok); assert rid not in entries; entries[rid]=[]
                else:
                    assert rid is not None;entries[rid].append(tok)
            assert list(entries)==m['ids'],m['page']
            for k,ts in entries.items():
                assert k not in printed
                s=' '.join(ts); assert s==lookup[k]['text'],(m['page'],k,s,lookup[k]['text'])
                printed[k]=s
            assert sum(map(len,entries.values()))==m['words']
        # Detect visible text boxes crossing content area or materially intersecting.
        left=15*72/25.4 if m['page']%2 else 12*72/25.4
        right=page.rect.width-(12 if m['page']%2 else 15)*72/25.4
        ordered=sorted(words,key=lambda w:w[1])
        for i,w in enumerate(ordered):
            x0,y0,x1,y1=w[:4]
            if x0<left-.5 or x1>right+.5 or y0<16*72/25.4-.5 or y1>page.rect.height-14*72/25.4+.5:bounds.append([m['page'],w[4]])
            for v in ordered[i+1:]:
                X0,Y0,X1,Y1=v[:4]
                if Y0>=y1:break
                area=max(0,min(x1,X1)-max(x0,X0))*max(0,min(y1,Y1)-max(y0,Y0))
                if area>0.05*min((x1-x0)*(y1-y0),(X1-X0)*(Y1-Y0)):overlaps.append([m['page'],w[4],v[4]])
    assert observed_choices==d['choices']
    assert list(printed)==list(range(1,4201))
    assert not overlaps,overlaps[:5]
    assert not bounds,bounds[:5]
    assert len(set(map(normalized,printed.values())))==4200
    # Proof: a prefix-free bank uniquely determines its first fragment. Repeat for bank 2.
    for i,ids in enumerate(observed_choices):
        seqs={tuple(normalized(printed[k]).split()) for k in ids}
        assert len(seqs)==len(ids)
        if i<2: assert not any(t[:j] in seqs for t in seqs for j in range(1,len(t)))
    assert set(itertools.chain.from_iterable(observed_choices))==set(printed)
    dims=list(map(len,observed_choices)); total=math.prod(dims)
    first=collections.Counter(lookup[k]['type'] for k in observed_choices[0])
    types={k:v*dims[1]*dims[2] for k,v in first.items()}
    assert types['RIFLESSIONE']*5==total*4
    pages=[m for m in man if m['kind']=='dictionary']
    result={'pdf_pages':len(doc),'choice_pages':14,'dictionary_pages':len(pages),'intro_pages':4,'printed_ids_exact':len(printed),'choice_ids_exact':sum(dims),'unreachable_entries':0,'text_mismatches':0,'significant_box_overlaps':len(overlaps),'bounds_errors':len(bounds),'distinct_combinations_proven':total,'intent_counts':types,'words_min':min(m['words'] for m in pages),'words_max':max(m['words'] for m in pages),'words_mean':sum(m['words'] for m in pages)/len(pages),'distinct_tokens_min':min(m['distinct_tokens'] for m in pages),'distinct_tokens_max':max(m['distinct_tokens'] for m in pages),'distinct_tokens_mean':sum(m['distinct_tokens'] for m in pages)/len(pages),'font_pt':pages[0]['font_pt'],'semantic_approval':'NOT_TESTED','paper_user_test':'NOT_TESTED'}
    (ROOT/'verification.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8');print(json.dumps(result,ensure_ascii=False,indent=2))

if __name__=='__main__':check()
