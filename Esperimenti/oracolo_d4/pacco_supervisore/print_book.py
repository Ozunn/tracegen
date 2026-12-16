"""A5, exactly 100 interior pages, direct lookup; no hidden routing."""
import json, math
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).parent
W,H=148*mm,210*mm
INNER,OUTER=15*mm,12*mm
TOP,BOTTOM=18*mm,16*mm
WIDTH=W-INNER-OUTER
for name,file in [('Text','LiberationSerif-Regular.ttf'),('TextBold','LiberationSerif-Bold.ttf'),('Number','LiberationSans-Regular.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/liberation/'+file))
D=json.loads((ROOT/'dictionary.json').read_text(encoding='utf-8'))
ROWS=D['rows']; PAGES=82

def partition(rows,n):
    out=[]; pos=0; remain=sum(len(r['text'].split()) for r in rows)
    for i in range(n):
        target=remain/(n-i); chunk=[]; count=0
        while pos<len(rows):
            v=len(rows[pos]['text'].split())
            if i<n-1 and chunk and abs(count-target)<abs(count+v-target): break
            chunk.append(rows[pos]);count+=v;pos+=1
        out.append(chunk);remain-=count
    assert pos==len(rows) and all(out)
    return out

def layout(rows,size):
    leading=size*1.22; numsize=size*.78
    space=pdfmetrics.stringWidth(' ','Text',size)
    gap=space*2.7
    lines=[[]]; x=0
    for r in rows:
        ws=r['text'].split(); label=f'{r["id"]:04d}'
        nw=pdfmetrics.stringWidth(label,'Number',numsize)
        first=pdfmetrics.stringWidth(ws[0],'Text',size)
        if x and x+gap+nw+space+first>WIDTH: lines.append([]);x=0
        elif x:x+=gap
        lines[-1].append((x,label,'Number',numsize,r['id']));x+=nw+space
        for word in ws:
            tw=pdfmetrics.stringWidth(word,'Text',size)
            if x+tw>WIDTH: lines.append([]);x=0
            lines[-1].append((x,word,'Text',size,r['id']));x+=tw+space
    return lines,leading

def header(c,p,title,sub=''):
    x=INNER if p%2 else OUTER
    c.setFillColorRGB(.20,.20,.20);c.setFont('Number',8)
    c.drawString(x,H-12*mm,title)
    if sub:c.drawRightString(x+WIDTH,H-12*mm,sub)
    c.setStrokeColorRGB(.77,.77,.77);c.line(x,H-14*mm,x+WIDTH,H-14*mm)
    c.setFont('Number',8);c.drawCentredString(W/2,9*mm,str(p))
    return x

def intro(c,p,title,paragraphs):
    x=header(c,p,'L’ORACOLO DELLE TRACCE','PROTOTIPO D4')
    c.setFont('TextBold',24);c.drawString(x,H-42*mm,title)
    y=H-61*mm
    for para in paragraphs:
        c.setFont('Text',13); line=''
        for w in para.split():
            nxt=(line+' '+w).strip()
            if pdfmetrics.stringWidth(nxt,'Text',13)>WIDTH:
                c.drawString(x,y,line);y-=19;line=w
            else:line=nxt
        if line:c.drawString(x,y,line);y-=19
        y-=13
    assert y>BOTTOM
    c.showPage()

def create():
    groups=partition(ROWS,PAGES)
    sizes=[10.5,10.25,10,9.75,9.5,9.25,9]
    for size in sizes:
        lays=[layout(g,size) for g in groups]
        if all((len(ls)-1)*lead+size<=H-TOP-BOTTOM for ls,lead in lays):break
    else:raise ValueError('geometry cannot fit')
    c=canvas.Canvas(str(ROOT/'Oracolo_D4_100p_A5_DIAGNOSTICO.pdf'),pagesize=(W,H))
    c.setTitle('L’Oracolo delle tracce — prova D4, 100 pagine')
    intro(c,1,'L’Oracolo delle tracce',['Tre numeri, un pensiero.','Edizione diagnostica: prova di impaginazione e di corrispondenza numerica. I frammenti sono candidati originali costruiti con strutture ripetibili, non ancora approvati per la pubblicazione.'])
    intro(c,2,'Il gesto',['Pensa a una domanda oppure lascia che sia la giornata a suggerirti un pensiero.','Scegli un solo numero nella prima sezione; poi un solo numero nella seconda; infine un solo numero nella terza. Puoi scegliere da qualunque pagina di ciascuna sezione.','Cerca i tre numeri nelle pagine successive, in ordine crescente. Leggi i tre frammenti nell’ordine della scelta. Non sommare i numeri e non scegliere tre numeri della stessa sezione.'])
    intro(c,3,'Le tre scelte',['Prima scelta: pagine 5–9.','Seconda scelta: pagine 10–14.','Terza scelta: pagine 15–18.','I frammenti sono nelle pagine 19–100. In alto, ogni pagina indica il primo e l’ultimo numero che contiene. I numeri iniziali sono mescolati; il dizionario segue l’ordine crescente.','I numeri piccoli segnano l’inizio di un frammento, che termina prima del numero successivo.'])
    example=[D['choices'][i][0] for i in range(3)]
    intro(c,4,'Una prova',['Se scegli '+', '.join(f'{v:04d}' for v in example)+', cerca queste tre voci.',' '.join(ROWS[v-1]['text'] for v in example),'L’esempio serve a comprendere il meccanismo. Non è necessario ripeterlo durante la consultazione.'])
    p=5;manifest=[]
    for i,ids in enumerate(D['choices'],1):
        for j in range(0,len(ids),300):
            chunk=ids[j:j+300];x=header(c,p,f'SCELTA {i}',f'{j//300+1}/{math.ceil(len(ids)/300)}')
            c.setFont('Number',10.5); c.setFillColorRGB(.14,.14,.14)
            for k,v in enumerate(chunk):
                xx=x+(k%10+.5)*WIDTH/10;yy=H-TOP-7*mm-(k//10)*16.2
                assert yy>BOTTOM
                c.drawCentredString(xx,yy,f'{v:04d}')
            manifest.append({'page':p,'kind':'choice','bank':i,'ids':chunk});c.showPage();p+=1
    assert p==19
    for g,(ls,lead) in zip(groups,lays):
        x=header(c,p,'TRACCE',f'{g[0]["id"]:04d} – {g[-1]["id"]:04d}')
        y=H-TOP-size
        for line in ls:
            for xx,t,font,sz,rid in line:
                c.setFont(font,sz);c.setFillColorRGB(*((.29,.29,.29) if font=='Number' else (.08,.08,.08)))
                assert x+xx+pdfmetrics.stringWidth(t,font,sz)<=x+WIDTH+.01 and y>=BOTTOM
                c.drawString(x+xx,y,t)
            y-=lead
        ws=[w for r in g for w in r['text'].split()]
        manifest.append({'page':p,'kind':'dictionary','ids':[r['id'] for r in g], 'words':len(ws),'distinct_tokens':len(set(w.casefold().strip('.,:;!?') for w in ws)), 'lines':len(ls),'font_pt':size})
        c.showPage();p+=1
    assert p==101;c.save()
    (ROOT/'page_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf-8')
    print('font',size,'words',min(m['words'] for m in manifest if m['kind']=='dictionary'),max(m['words'] for m in manifest if m['kind']=='dictionary'),'lines',max(m['lines'] for m in manifest if m['kind']=='dictionary'))

if __name__=='__main__':create()
