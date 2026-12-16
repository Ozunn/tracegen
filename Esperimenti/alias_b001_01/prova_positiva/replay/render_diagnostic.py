import json, random, pathlib, math, collections, argparse, hashlib
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A5
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.lib.colors import HexColor
parser=argparse.ArgumentParser(description="Renderer di riferimento 24 porte; non certifica il contenuto.")
parser.add_argument("--families",type=pathlib.Path,required=True)
parser.add_argument("--out",type=pathlib.Path,required=True)
parser.add_argument("--garamond",type=pathlib.Path,required=True)
parser.add_argument("--noto",type=pathlib.Path,required=True)
parser.add_argument("--seed",type=int,default=121526)
parser.add_argument("--title",default="L’Oracolo delle tracce — B001.01 · DIAGNOSTICO")
parser.add_argument("--cover",default="DIAGNOSTICO · 5 porte candidate")
parser.add_argument("--gesture",default="Per questa prova apri una delle porte A–E. Le altre sono vuote: non fanno parte del collaudo.")
args=parser.parse_args()
ROOT=args.out.parent
ROOT.mkdir(parents=True,exist_ok=True)
F=json.loads(args.families.read_text(encoding='utf8'))
assert len(F)==24 and len({f['letter'] for f in F})==24
assert all(len(f['banks'])==3 and all(0<=len(b)<=100 for b in f['banks']) for f in F), "Domini vuoti o fuori scala: export completo non consentito"
assert all(all(f['banks']) or not any(f['banks']) for f in F), 'Porta parziale non consultabile'
assert all(isinstance(s,str) and s.strip()==s and s for f in F for b in f['banks'] for s in b)
FONT_DIR=args.garamond
for name,filename in [('Body','EBGaramond12-Regular.ttf'),('Bold','EBGaramond12-Bold.ttf'),('Italic','EBGaramond12-Italic.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(FONT_DIR/filename)))
for name,filename in [('Num','NotoSans-Regular.ttf'),('NumBold','NotoSans-Bold.ttf')]:
    pdfmetrics.registerFont(TTFont(name,str(args.noto/filename)))
W,H=A5; INK=HexColor('#292725'); MUTED=HexColor('#665e53'); GOLD=HexColor('#826c47'); LINE=HexColor('#c7bca9')
P=args.out
c=canvas.Canvas(str(P),pagesize=A5,pageCompression=1)
c.setTitle(args.title)
c.setAuthor('Prototipo editoriale Tracegen')
R=random.Random(args.seed)
manifest=[]

def margins(page):return (35 if page%2 else 25, W-(25 if page%2 else 35))
def t(x,y,s,size=11,font='Body',color=INK,align='left'):
    c.setFillColor(color);c.setFont(font,size)
    {'left':c.drawString,'center':c.drawCentredString,'right':c.drawRightString}[align](x,y,s)
def rule(x1,y,x2):
    c.setStrokeColor(LINE);c.setLineWidth(.45);c.line(x1,y,x2,y)
def shape(x,y,role,size=12,color=GOLD):
    c.setStrokeColor(color);c.setLineWidth(.9)
    if role==0:c.rect(x-size/2,y-size/2,size,size,stroke=1,fill=0)
    elif role==1:
        p=c.beginPath();p.moveTo(x,y+size*.6);p.lineTo(x-size*.57,y-size*.43);p.lineTo(x+size*.57,y-size*.43);p.close();c.drawPath(p,stroke=1,fill=0)
    else:c.circle(x,y,size*.53,stroke=1,fill=0)
def footer(page,note=''):
    l,r=margins(page);rule(l,33,r)
    t((l+r)/2,19,note,8,'Body',MUTED,'center')
    t(r if page%2 else l,19,str(page),8.5,'NumBold',MUTED,'right' if page%2 else 'left')
def heading(page,kicker,title):
    l,r=margins(page);t(l,548,kicker,10,'Bold',GOLD);t(l,511,title,26,'Body');rule(l,496,r)
def paragraph(x,y,text,width,size=13,leading=20):
    lines=[];line=''
    for w in text.split():
        test=(line+' '+w).strip()
        if pdfmetrics.stringWidth(test,'Body',size)>width and line:lines.append(line);line=w
        else:line=test
    if line:lines.append(line)
    for line in lines:t(x,y,line,size);y-=leading
    return y

def dest(name,y=None):
    if y is None:c.bookmarkPage(name)
    else:c.bookmarkHorizontalAbsolute(name,y)
def link(name,x1,y1,x2,y2):c.linkRect('',name,(x1,y1,x2,y2),relative=0,thickness=0)
# four reader-facing front pages
c.bookmarkPage('front');c.addOutlineEntry('Inizio','front')
for i in range(3):shape(W/2-36+i*36,420,i,20)
t(W/2,360,'L’ORACOLO',35,'Body',INK,'center');t(W/2,322,'DELLE TRACCE',29,'Body',INK,'center');rule(95,289,W-95)
t(W/2,258,'Ventiquattro porte',19,'Italic',GOLD,'center');t(W/2,77,args.cover,11,'Body',MUTED,'center');c.showPage()
heading(2,'IL GESTO','Tre scelte, un pensiero');l,r=margins(2);y=462
for n,txt in [(1,args.gesture),(2,'Scegli un numero per il quadrato, uno per il triangolo e uno per il cerchio. Rimani nella stessa porta.'),(3,'Raggiungi le tre pagine indicate accanto ai simboli. Cerca ciascun numero: i frammenti sono in ordine crescente.'),(4,'Leggi i tre frammenti nell’ordine dei simboli. Non occorre sommare nulla, né scrivere le tue scelte.')]:
    t(l,y,str(n),20,'Bold',GOLD);y=paragraph(l+27,y,txt,r-l-27,13,19)-19
paragraph(l,y-2,'Nel PDF puoi anche toccare direttamente un numero e tornare alla porta dal collegamento in fondo alla pagina.',r-l,11,16);footer(2);c.showPage()
heading(3,'ESEMPIO','Un piccolo viaggio');l,r=margins(3);f=F[0];nums=[min(n,len(bank)) for n,bank in zip([7,12,23],f['banks'])];y=446
for role,n in enumerate(nums):
    shape(l+9,y+3,role,13);t(l+27,y,f"{f['letter']} · {n}",15,'Bold',GOLD);t(r,y,f'p. {29+role}',11,'Body',MUTED,'right');y-=26
    y=paragraph(l+27,y,f['banks'][role][n-1],r-l-27,14,20)-24
rule(l,y,r);y-=29;paragraph(l,y,' '.join(f['banks'][i][n-1] for i,n in enumerate(nums)),r-l,17,23);footer(3);c.showPage()
heading(4,'LE PORTE','Da dove vuoi entrare?');l,r=margins(4)
paragraph(l,460,'Puoi aprire una pagina a caso oppure scegliere una lettera. I temi rimangono nascosti finché non leggi i frammenti.',r-l,13,19)
for i,f in enumerate(F):
    col,row=i%4,i//4;x=l+(col+.5)*(r-l)/4;y=365-row*47
    t(x,y,f['letter'],25,'Body',GOLD,'center');t(x,y-15,f'p. {5+i}',9,'Body',MUTED,'center');link('choice_'+f['letter'],x-22,y-20,x+22,y+25)
footer(4);c.showPage()
# Selection pages, all addresses shuffled. Every number links to the actual fragment.
for idx,f in enumerate(F):
    page=5+idx;l,r=margins(page);letter=f['letter'];dest('choice_'+letter);c.addOutlineEntry(f'Porta {letter}','choice_'+letter)
    t(l,550,'PORTA',9,'Bold',MUTED);t(l,515,letter,38,'Body',INK);t(r,526,'Scegli un numero per simbolo',11,'Italic',MUTED,'right');rule(l,501,r)
    for role,bank in enumerate(f['banks']):
        ytop=482-role*148;shape(l+8,ytop,role,12);t(l+23,ytop-3,['PRIMA TRACCIA','SECONDA TRACCIA','ULTIMA TRACCIA'][role],9,'Bold',GOLD);t(r,ytop-3,'p. '+str(29+idx*3+role),11,'Bold',INK,'right');link(f'page_{letter}_{role}',r-45,ytop-10,r,ytop+8)
        nums=list(range(1,len(bank)+1));R.shuffle(nums);cw=(r-l)/10
        if not nums:t(l+23,ytop-30,'Porta non popolata',11,'Italic',MUTED)
        for j,n in enumerate(nums):
            x=l+(j%10+.5)*cw;y=ytop-22-(j//10)*11.8;t(x,y,str(n),10.5,'Num',INK,'center');link(f'frag_{letter}_{role}_{n}',x-cw/2,y-2,x+cw/2,y+9)
        if role<2:rule(l,ytop-137,r)
    footer(page,'Una scelta per ciascun simbolo');manifest.append({'page':page,'family':letter,'kind':'choice','counts':[len(b) for b in f['banks']]});c.showPage()

def pack_lines(bank,width,size):
    lines=[];line=[];used=0;gap=8
    for n,frag in enumerate(bank,1):
        label=str(n);lw=pdfmetrics.stringWidth(label,'NumBold',size*.78)+4
        fw=pdfmetrics.stringWidth(frag,'Body',size)
        total=lw+fw
        if total>width:raise ValueError((n,frag,total,width))
        if line and used+gap+total>width:lines.append(line);line=[];used=0
        if line:used+=gap
        line.append((n,frag,lw,fw));used+=total
    if line:lines.append(line)
    return lines
# Text: run-in numbered fragments, natural reading direction, blocks of ten-ish entries.
for idx,f in enumerate(F):
    letter=f['letter']
    for role,bank in enumerate(f['banks']):
        page=29+idx*3+role;l,r=margins(page);width=r-l
        dest(f'page_{letter}_{role}');c.addOutlineEntry(f'{letter} · {role+1}° traccia',f'page_{letter}_{role}')
        shape(l+10,550,role,16);t(l+27,541,letter,32,'Body');t(r,549,f'1-{len(bank)}' if bank else '—',12,'NumBold',GOLD,'right');t(r,533,['Prima traccia','Seconda traccia','Ultima traccia'][role],10,'Italic',MUTED,'right');rule(l,520,r)
        # Outer margin letter marker, separate from body, for rapid physical lookup.
        edge=W-10 if page%2 else 10;t(edge,490,letter,10,'Bold',GOLD,'center')
        for size in (10.5,10.25,10,9.75,9.5,9.25,9):
            lines=pack_lines(bank,width,size);leading=max(11.5,size*1.25)
            if 506-(len(lines)-1)*leading>=52:break
        else:raise ValueError((page,len(lines),'overflow'))
        y=506;records=[]
        if not bank:t(l,y,'Nessun frammento consultabile',12,'Italic',MUTED)
        for line in lines:
            x=l
            for n,frag,lw,fw in line:
                dest(f'frag_{letter}_{role}_{n}',min(H,y+20));t(x,y,str(n),size*.78,'NumBold',GOLD);t(x+lw,y,frag,size,'Body',INK)
                records.append({'n':n,'text':frag,'x':round(x,3),'y':round(y,3),'label_width':round(lw,3),'text_width':round(fw,3)})
                x+=lw+fw+8
            y-=leading
        footer(page,f'Torna alla porta {letter} · p. {5+idx}');link('choice_'+letter,(l+r)/2-75,10,(l+r)/2+75,30)
        manifest.append({'page':page,'family':letter,'kind':'text','role':role,'font_pt':size,'leading':leading,'line_count':len(lines),'words':sum(len(v.split()) for v in bank),'records':records})
        c.showPage()
c.save();assert len(manifest)==96
(ROOT/'page_manifest.json').write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding='utf8')
print(P,collections.Counter(m.get('font_pt') for m in manifest if m['kind']=='text'),max(m.get('line_count',0) for m in manifest))
