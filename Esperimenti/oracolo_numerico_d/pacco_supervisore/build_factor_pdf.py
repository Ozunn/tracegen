import json,random
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A5
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).resolve().parent
D=json.loads((ROOT/'decoder.json').read_text());words=D['dictionary'];rng=random.Random(14122026)
for name,file in [('Sans','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf'),('Serif','DejaVuSerif.ttf')]:pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
W,H=A5;c=canvas.Canvas(str(ROOT/'Oracolo_D3_prototipo_A5.pdf'),pagesize=A5);c.setTitle('L’Oracolo delle tracce — modello numerico D3')
ink=HexColor('#242d2a');muted=HexColor('#62756c');rule=HexColor('#d2dcd5')
def t(x,y,s,size=10,font='Sans',color=ink):c.setFillColor(color);c.setFont(font,size);c.drawString(x,y,s)
def line(y):c.setStrokeColor(rule);c.line(32,y,W-32,y)
def center(x,y,s,size=14,font='Serif'):c.setFillColor(ink);c.setFont(font,size);c.drawCentredString(x,y,s)
def head(k,title,sub):
 t(32,H-37,k,9,'Bold',muted);t(32,H-62,title,20,'Serif');t(32,H-83,sub,9,'Sans',muted);line(H-95)
def foot(s):line(34);t(32,19,s,8,'Sans',muted);c.showPage()
head('PROTOTIPO D3 / P001','Tre numeri, un pensiero','40 schede, 25 scelte per scheda, nessuna parola scelta a vista')
for i,(title,lines) in enumerate([('Scegli','Dalla pagina successiva scegli il numero della scheda,|una cifra dalla fascia A e una dalla fascia B.'),('Cerca','Apri la scheda con il primo numero. Il pensiero ha|alcune parole fisse e due spazi, A e B.'),('Componi','Sostituisci A e B con le parole numerate che hai scelto.|Conserva tutte le parole fisse e il loro ordine.'),('Rifletti','Il risultato è un pensiero del corpus, non una previsione.|Tutte le tre scelte vanno fatte prima di aprire la scheda.')]):
 y=H-140-i*96;t(32,y,f'{i+1:02d}',11,'Bold',muted);t(68,y,title,15,'Serif')
 for j,s in enumerate(lines.split('|')):t(68,y-23-j*15,s,9.5)
foot('Prova editoriale • non approvata per la stampa commerciale')
head('SCELTA ALLA CIECA','La tua combinazione','Scegli un numero per ciascuna delle tre aree.')
nums=[f'{i:02d}' for i in range(40)];rng.shuffle(nums)
t(32,H-121,'SCHEDA',9,'Bold',muted)
for i,s in enumerate(nums):center(32+(i%8+.5)*(W-64)/8,H-155-(i//8)*37,s,16)
for i,label in enumerate(['A','B']):
 y=H-355-i*78;line(y+24);t(32,y,label,11,'Bold',muted);nums=list('12345');rng.shuffle(nums)
 for j,s in enumerate(nums):center(82+j*60,y-23,s,23)
foot('Annota: scheda __ __    A __    B __')
for k in range(0,40,2):
 head('DECODIFICA','Schede '+f'{k:02d} - {k+1:02d}','Usa soltanto la scheda che hai scelto.')
 for j,b in enumerate(D['blocks'][k:k+2]):
  y=H-126-j*215;t(32,y,b['code'],20,'Bold',muted);t(80,y+2,'Pensiero da completare',10,'Sans',muted)
  domains=b['domains']; var=[d for d in domains if len(d)>1];it=iter(['[A]','[B]'])
  template=' '.join(next(it) if len(d)>1 else words[d[0]] for d in domains);template=template[0].upper()+template[1:]+'.'
  t(32,y-29,template,13,'Serif');
  for v,d in enumerate(var):
   x=32+v*185;t(x,y-54,['A','B'][v],10,'Bold',muted)
   for idx,code in enumerate(d):t(x,y-75-18*idx,str(idx+1),9,'Bold',muted);t(x+23,y-75-18*idx,words[code],11)
  if j==0:line(y-188)
 foot(f'Schede {k:02d} - {k+1:02d} • mantieni l’ordine delle parole')
c.save()
