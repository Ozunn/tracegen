from pathlib import Path
import itertools as it
import json, csv, random

ROOT=Path(__file__).resolve().parent
def dump(name, data):
 (ROOT/name).write_text(json.dumps(data,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')

def load_roles(profiles, grammar):
 roles={k:[] for k in grammar['role_constraints']}
 for p in profiles:
  if p['status']!='PILOT_SELECTED':continue
  for role in p['roles']:
   spec=grammar['role_constraints'][role]
   if any(p['features'].get(k)!=v for k,v in spec['features'].items()):continue
   if p['frame_kind'] not in spec['frame_kind'] or p['semantic_class'] not in spec['semantic_class']:continue
   roles[role].append(p['surface'])
 return roles

profiles=json.loads((ROOT/'CANDIDATE_PROFILES.json').read_text(encoding='utf-8'))
grammar=json.loads((ROOT/'GRAMMAR.json').read_text(encoding='utf-8'))
roles=load_roles(profiles,grammar)
patterns=grammar['patterns']
meanings=grammar['meaning_families']
with (ROOT/'CANDIDATE_PROFILES.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.DictWriter(f,fieldnames=list(profiles[0])); writer.writeheader(); writer.writerows([{**p,'roles':' / '.join(p['roles']),'rules':' / '.join(p['rules']),'features':json.dumps(p['features'],ensure_ascii=False)} for p in profiles])
# Single-property ablations: a changed profile cannot participate in its former role.
import copy
for field,value in [('status','REJECTED'),('frame_kind','WRONG'),('semantic_class','WRONG'),('features',{'category':'MOD','person':99,'number':'SG'})]:
 mutant=copy.deepcopy(profiles)
 next(p for p in mutant if p['surface']=='puoi')[field]=value
 assert 'puoi' not in load_roles(mutant,grammar)['M2']
L={}
for rid,p in patterns.items():
 for seq in it.product(*(roles[r] for r in p)):
  assert len(seq)==len(set(seq))
  L.setdefault(seq,[]).append(rid)
nexts={}
for seq in L:
 for k in range(len(seq)):
  nexts.setdefault(seq[:k],set()).add(seq[k])
# Distinct randomized content, deterministic seed; not an optimization claim.
rng=random.Random(20261210)
choices=list(it.product(roles['M2'],roles['M3'],roles['S'],roles['T'],roles['C'],roles['H'],it.combinations([w for w in roles['I'] if w not in roles['C'] and w not in roles['H']],4)))
rng.shuffle(choices)
pages=[]
for pnum,(m,a,s,t,c,h,ivs) in enumerate(choices[:200],1):
 words=[m,a,s,t,c,h,*ivs]; rng.shuffle(words)
 pages.append({'page':pnum,'words':words,'occurrences':[{'occ_id':f'p{pnum:03d}w{i:02d}','form':w} for i,w in enumerate(words)]})
dump('PAGES_200.json',pages)
# Verify every live prefix against every possible next page (not every next word).
report={}
for size in [50,100,200]:
 book=pages[:size]; inventory=set(w for p in book for w in p['words']); checks=0
 assert len({tuple(sorted(p['words'])) for p in book})==size
 assert all(len(p['words'])==len(set(p['words']))==10 for p in book)
 # Printed forms must all be legal initial forms. A prefix is checked even if not reached in this particular book.
 assert inventory <= nexts[()]
 for prefix,allowed in nexts.items():
  if prefix in L: continue
  for page in book:
   assert (set(page['words']) & allowed)-set(prefix), (prefix,page['page'])
   checks+=1
 reachable=[seq for seq in L if set(seq)<=inventory]
 # Free adversarial word selection is explicitly not guaranteed.
 bad=('puoi','potresti') if {'puoi','potresti'}<=inventory else ('cambiare','cambiare')
 assert bad not in L and bad not in nexts
 report[str(size)]={'pages':size,'occurrences':size*10,'distinct_forms':len(inventory),'repeated_occurrences_beyond_first':size*10-len(inventory),'unique_pages':size,'within_page_duplicates':0,'live_prefix_page_checks':checks,'reachable_surfaces':len(reachable),'compatible_policy_max_words':4,'P3_all_words':'FALSE','P3_counterexample':bad,'editorial_status':'PENDING'}
dump('PROOF_REPORT.json',report)
with (ROOT/'FORMULATIONS.csv').open('w',encoding='utf-8-sig',newline='') as f:
 writer=csv.writer(f); writer.writerow(['surface','rules','semantic_family','status']); writer.writerows([[' '.join(seq),','.join(ids),' / '.join(meanings[r] for r in ids),'EDITORIAL_PENDING'] for seq,ids in sorted(L.items())])
# HTML uses the exact language compiled above, not a second grammar.
data={'pages':pages,'closed':[' '.join(s) for s in sorted(L)],'next':{' '.join(s):sorted(ws) for s,ws in nexts.items()},'report':report}
html='''<!doctype html><html lang="it"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Oracolo — prova di scelta compatibile</title><style>
*{box-sizing:border-box}body{margin:0;background:#151819;color:#e8e8e6;font:15px system-ui}header{padding:18px 24px;border-bottom:1px solid #363b3e}h1{font-size:21px;margin:0 0 5px}small,.muted{color:#a7adad}main{max-width:1180px;margin:auto;padding:20px;display:grid;grid-template-columns: minmax(0,2fr) minmax(220px,1fr);gap:18px}.controls{display:flex;flex-wrap:wrap;gap:8px;align-items:center;margin-bottom:12px}button,select,input{font:inherit;border:1px solid #505654;border-radius:6px;padding:8px 11px;background:#282e2e;color:#eee}button{cursor:pointer}button:disabled{opacity:.35;cursor:default}input{width:75px}#spread{display:grid;grid-template-columns:1fr 1fr;gap:1px;background:#a49c88;box-shadow:0 8px 35px #0005;border:5px solid #33483f;border-radius:6px;min-height:430px}.page{position:relative;background:#f8f2e4;color:#292821;padding:40px 23px 65px;display:flex;align-items:center;justify-content:center;aspect-ratio:3/4}.words{text-align:justify;line-height:2.1;font:clamp(16px,2.1vw,25px)/2.1 Georgia,serif;width:100%;text-align-last:center}.word{display:inline;padding:0 2px;background:none;border:0;color:inherit;font:inherit;border-radius:3px}.word:not(:disabled):hover{background:#dce7d7}.word.ok{background:#c9e6c5}.num{position:absolute;bottom:15px;font:12px system-ui;color:#776e5e}.side{background:#1e2424;padding:18px;border:1px solid #363b3e;border-radius:8px}#trace{font:26px/1.5 Georgia,serif;min-height:120px;overflow-wrap:anywhere}.status{padding:12px 0;color:#c5cfbf}.note{font-size:13px;line-height:1.55}.bad{color:#ffc1ae}.good{color:#b4deb0}@media(max-width:700px){main{grid-template-columns:1fr;padding:10px}.page{padding:20px 10px 40px;min-height:260px}#spread{min-height:0}}
</style><header><h1>L’Oracolo delle tracce — prova di navigazione libera</h1><small>Variante sperimentale: qualsiasi pagina, scelta compatibile. Non è P3 universale. Nessuna approvazione editoriale definitiva.</small></header><main><section><div class="controls"><label>Libro <select id="size"><option>50</option><option selected>100</option><option>200</option></select></label><button id="prev">‹</button><button id="next">›</button><button id="rand">Apri a caso</button><input id="jump" type="number" min="1" value="1" aria-label="pagina"><button id="go">Vai</button></div><div id="spread"></div><p id="counter" class="muted"></p></section><aside class="side"><h2>La traccia</h2><div id="trace">Scegli una parola.</div><div id="state" class="status"></div><div class="controls"><button id="reset">Nuova traccia</button><label><input id="lab" type="checkbox" style="width:auto"> Laboratorio</label></div><p id="hint" class="note"></p><p class="note muted">In Lettore tutte le occorrenze inutilizzate sono cliccabili. Nessuna parola viene corretta, aggiunta o riordinata. In Laboratorio si evidenziano le continuazioni compatibili. Il pilota usa ripetizioni globali e una grammatica limitata: non rappresenta il libro definitivo.</p></aside></main><script>
const D=__DATA__;const closed=new Set(D.closed);let pos=0,trace=[],used=new Set();const $=id=>document.getElementById(id);const size=()=>Number($('size').value);function render(){const prefix=trace.map(x=>x.form).join(' '),allowed=new Set(D.next[prefix]||[]),lab=$('lab').checked;let el=$('spread');el.replaceChildren();for(let j=pos;j<Math.min(pos+2,size());j++){let p=D.pages[j],page=document.createElement('div');page.className='page';let words=document.createElement('div');words.className='words';p.occurrences.forEach(o=>{let b=document.createElement('button');b.className='word'+(lab&&allowed.has(o.form)&&!used.has(o.occ_id)?' ok':'');b.textContent=o.form;b.disabled=used.has(o.occ_id);b.onclick=()=>{trace.push(o);used.add(o.occ_id);render()};words.append(b,document.createTextNode(' '))});let n=document.createElement('span');n.className='num';n.textContent=p.page;page.append(words,n);el.append(page)}$('counter').textContent=`Pagine ${pos+1}–${Math.min(pos+2,size())} / ${size()}`;$('jump').value=pos+1;$('trace').textContent=prefix||'Scegli una parola.';$('state').textContent=lab?(closed.has(prefix)?'CLOSED — formulazione del pilota':allowed.size?'OPEN — continuazione compatibile disponibile':'DEAD — nessuna continuazione nel pilota'):'';$('hint').textContent=lab?(allowed.size?'Ogni pagina contiene almeno una continuazione tra: '+[...allowed].join(', '):closed.has(prefix)?'Pensiero completo; puoi ricominciare.':'Questa scelta libera non è garantita dalla grammatica del pilota.'):'Apri qualsiasi pagina e cerca una parola che prosegua naturalmente ciò che hai già raccolto.'}function move(v){pos=Math.min(size()-2,Math.max(0,2*Math.floor(v/2)));render()}$('prev').onclick=()=>move(pos-2);$('next').onclick=()=>move(pos+2);$('rand').onclick=()=>move(Math.floor(Math.random()*size()));$('go').onclick=()=>move(Number($('jump').value)-1);$('reset').onclick=()=>{trace=[];used.clear();render()};$('lab').onchange=render;$('size').onchange=()=>{trace=[];used.clear();pos=0;render()};render();</script></html>'''
(ROOT/'ORACOLO_PROVA_100_PAGINE.html').write_text(html.replace('__DATA__',json.dumps(data,ensure_ascii=False,separators=(',',':'))),encoding='utf-8')
print(json.dumps(report,ensure_ascii=False,indent=2)); print('L',len(L),'profiles',len(profiles),'prefixes',len(nexts))
