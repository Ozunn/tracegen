import json
from pathlib import Path
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A5
from reportlab.lib.colors import HexColor
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
ROOT=Path(__file__).resolve().parent
DATA=json.loads((ROOT/'decoder.json').read_text())
OUT=ROOT/'Oracolo_D1_prototipo_A5.pdf'
for name,file in [('Sans','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf'),('Serif','DejaVuSerif.ttf')]:
    pdfmetrics.registerFont(TTFont(name,'/usr/share/fonts/truetype/dejavu/'+file))
W,H=A5;c=canvas.Canvas(str(OUT),pagesize=A5,pageCompression=1)
c.setTitle('L’Oracolo delle tracce — modello numerico D1')
ink=HexColor('#242d2a');muted=HexColor('#62756c');rule=HexColor('#d2dcd5')
def text(x,y,s,size=10,font='Sans',color=ink):
    c.setFillColor(color);c.setFont(font,size);c.drawString(x,y,s)
def centered(y,s,size=12,font='Serif'):
    c.setFillColor(ink);c.setFont(font,size);c.drawCentredString(W/2,y,s)
def header(k,title,sub):
    text(32,H-37,k,9,'Bold',muted);text(32,H-62,title,20,'Serif');text(32,H-83,sub,9,'Sans',muted)
    c.setStrokeColor(rule);c.line(32,H-95,W-32,H-95)
def footer(s):
    c.setStrokeColor(rule);c.line(32,34,W-32,34);text(32,19,s,8,'Sans',muted);c.showPage()
header('PROTOTIPO D1 / P001','L’Oracolo delle tracce','1.000 pensieri candidati — consultazione alla cieca')
for i,(n,title,lines) in enumerate([
('01','Scegli','Concentrati su una domanda. Nelle due pagine di scelta,|seleziona un numero di due cifre e poi una cifra.'),
('02','Unisci','Accosta i due numeri, senza sommarli. Se scegli 74|e 2, la tua chiave è 742. Conserva gli zeri iniziali.'),
('03','Ritrova','Cerca 0742 nella prima sezione e 1742 nella seconda.|Leggi i due frammenti nell’ordine in cui li hai trovati.'),
('04','Rifletti','Il pensiero è già completo. Non mescolare indirizzi|con chiavi diverse. Non c’è una previsione del futuro.')]):
    y=H-136-i*97;text(32,y,n,12,'Bold',muted);text(68,y,title,15,'Serif')
    for j,line in enumerate(lines.split('|')):text(68,y-24-j*16,line,9.5)
footer('Prova editoriale • non approvata per la stampa commerciale')
header('SCELTA I','Il primo numero','Scegli liberamente una coppia di cifre.')
for i,n in enumerate(DATA['selection_a']):
    col=i%10;row=i//10;x=32+col*(W-64)/10+(W-64)/20;y=H-136-row*40
    c.setFillColor(ink);c.setFont('Serif',15);c.drawCentredString(x,y,n)
footer('Annota il primo numero:  __ __')
header('SCELTA II','Il secondo numero','Scegli una cifra. Accostala alle due cifre precedenti.')
for i,n in enumerate(DATA['selection_b']):
    x=32+(i%5)*(W-64)/5+(W-64)/10;y=H-185-(i//5)*110
    c.setFillColor(ink);c.setFont('Serif',35);c.drawCentredString(x,y,n)
centered(135,'La tua chiave:   __ __ __',18)
centered(103,'Prima parte 0 + chiave   /   Seconda parte 1 + chiave',9,'Sans')
footer('Mantieni la stessa chiave in entrambe le sezioni.')
# 50 codes on each A5 page, 25 per column.
for prefix,field,label in [('0','a','Prima parte'),('1','b','Seconda parte')]:
    for start in range(0,1000,50):
        section=f'{prefix}{start:03d} - {prefix}{start+49:03d}'
        header('DIZIONARIO / '+('I' if prefix=='0' else 'II'),label,section+'  •  cerca il tuo indirizzo')
        for i,e in enumerate(DATA['entries'][start:start+50]):
            col=i//25;row=i%25;x=32+col*(W-52)/2;y=H-120-row*17.1
            code=prefix+e['code'];s=e[field];text(x,y,code,8.5,'Bold',muted)
            size=10
            while pdfmetrics.stringWidth(s,'Sans',size)>136:size-=0.25
            assert size>=8.25,(code,s,size)
            text(x+36,y,s,size)
        footer(('I' if prefix=='0' else 'II')+f' / {start//50+1:02d}     {section}')
c.save()
print(OUT)
