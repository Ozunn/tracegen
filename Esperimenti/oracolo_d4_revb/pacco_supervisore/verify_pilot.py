import json,itertools,collections,re,csv,math
from pathlib import Path
ROOT=Path(__file__).parent
F=[
('A','RIFLESSIONE', ['L’ascolto','La pazienza','La curiosità','La gentilezza','La disponibilità'], ['rende visibili','fa emergere','lascia affiorare','può svelare','aiuta a riconoscere'], ['bisogni inespressi.','sfumature inattese.','possibilità trascurate.','ragioni profonde.','differenze sottili.']),
('B','RIFLESSIONE',['Cambiare idea','Accettare un limite','Riconoscere un errore','Rivedere una scelta','Ammettere un dubbio'],['non significa','non vuol dire','non implica necessariamente','non comporta per forza','non presuppone'],['rinunciare a sé.','perdere dignità.','tradire i propri valori.','essere incoerenti.','smettere di credere.']),
('C','RIFLESSIONE',['Un incontro','Una perdita','Un’attesa','Una distanza','Un cambiamento'],['può modificare','talvolta cambia','contribuisce a ridefinire','può trasformare','influenza'],['ciò che conta.','il senso delle priorità.','il nostro sguardo.','la percezione del tempo.','le nostre aspettative.']),
('D','RIFLESSIONE',['La quiete','L’attesa','La distanza','La rinuncia','L’esitazione'],['non coincide necessariamente con','non è sempre','non implica per forza','non corrisponde sempre a','non va confusa con'],['una resa.','una chiusura.','un rifiuto.','un segno di debolezza.','una perdita di tempo.']),
('E','CONSIGLIO',['Prima di giudicare,','Nel dubbio,','Quando qualcosa ti sorprende,','Se incontri un ostacolo,','Davanti a una scelta,'],['osserva','ascolta','rifletti','esplora altre prospettive','cerca un confronto'],['con calma.','senza pregiudizi.','con curiosità.','senza imporre risposte.','con rispetto.'])]
def norm(s):return ' '.join(s.casefold().split())
def tok(s):return [w.casefold().strip('.,:;!?') for w in s.split()]
rows=[];phr=[]
for letter,kind,*banks in F:
    for i,bank in enumerate(banks):
        for j,text in enumerate(bank,1):rows.append(dict(family=letter,role=['SQUARE','TRIANGLE','CIRCLE'][i],number=j,text=text,intent=kind,status='AI_PROPOSED'))
    for xyz in itertools.product(range(5),repeat=3):
        s=' '.join(banks[i][j] for i,j in enumerate(xyz));phr.append(dict(family=letter,a=xyz[0]+1,b=xyz[1]+1,c=xyz[2]+1,text=s,intent=kind))
assert len({norm(x['text']) for x in phr})==len(phr)==625
assert len({(x['family'],x['role'],x['number']) for x in rows})==75
words=[w for x in rows for w in tok(x['text'])]
report=dict(fragments=len(rows),words=len(words),distinct_words=len(set(words)),length_counts=dict(sorted(collections.Counter(len(tok(x['text'])) for x in rows).items())),mean_length=len(words)/len(rows),choices=len(phr),distinct_texts=len({norm(x['text']) for x in phr}),intent_counts=dict(collections.Counter(x['intent'] for x in phr)),unrestricted_global_paths=25**3,unrestricted_cross_family_paths=25**3-625,semantic_status='AI_PROPOSED_NOT_CERTIFIED',note='Five local products. Cross-family choices not permitted by proposed visible page rule. No assertion of semantic quality.')
for filename,data in [('fragments.jsonl',rows),('combinations.csv',phr)]:
    if filename.endswith('jsonl'):(ROOT/filename).write_text(''.join(json.dumps(x,ensure_ascii=False)+'\n' for x in data),encoding='utf-8')
    else:
        with (ROOT/filename).open('w',encoding='utf-8-sig',newline='') as f:w=csv.DictWriter(f,fieldnames=data[0].keys());w.writeheader();w.writerows(data)
(ROOT/'report.json').write_text(json.dumps(report,indent=2,ensure_ascii=False),encoding='utf-8');print(json.dumps(report,indent=2,ensure_ascii=False))
