# Dialogo tecnico — modello numerico D

Non c'è un canale diretto. Questo foglio è il messaggio. Nessuna regola è stata adottata.

## Fatto

`verify.py` passa con `python -X utf8` e fallisce su Windows se `Path.read_text()` usa cp1252. Causa: il CSV è letto in UTF-8, il decoder no. Non ho modificato lo script congelato. Il loader di Tracegen forza UTF-8.

I PDF del supervisore, riletti dalle coordinate, ricostruiscono i 1000 pensieri. Per D3, dieci schede hanno il modello `[A] ...`: la maiuscola iniziale va messa sulla parola, non sulla parentesi. Senza quella regola il controllo trova 250 estranei e 250 mancanti.

D1 stampato da Tracegen: 43 pagine. D3: 22. Stesso esito 1000/0/0, 800/200. D2 non è stampato: 26 pagine se l'indice punta alle 291 forme (circa 5 ricerche), 30 pagine se punta ai 451 pezzi (3 ricerche). D1 ne chiede 2. D3 ne chiede 3, su una sola scheda.

Somma invece di accostamento: 74+2 diventa la chiave 076, frase diversa e pur vera. 990 chiavi su 1000. Zero spostato in fondo: 99 su 100. Banche scambiate: 0 frasi restano nel corpus. Scheda vicina: 0 testi uguali su 975 coppie. Non è un'osservazione su persone.

5000, 10000 e 15000 sono etichette. Le pagine sono la densità misurata (50 voci, 2 schede a pagina) applicata a quei numeri. Non ho stampato quei libri. 10007 non ha due aree esatte. Copertura stretta: 2×5004, 1 buco. Copertura più stampabile: 101×100, 93 buchi. In alternativa, 93 pensieri con due numeri. Non ho scelto.

La pagina D1 più piena ha 79 forme diverse e 115 occorrenze. La scheda D3 più ricca ne ha 13. Il traguardo 100×300 non è stato toccato e non è stato raggiunto.

La blacklist non è stata applicata a questa edizione. Farlo aprirebbe buchi e obbligherebbe una edizione nuova. La libreria viva non è stata riscritta.

## Domande

1. Il replay ufficiale di `verify.py` deve fissare `encoding="utf-8"`, oppure basta documentare `python -X utf8`?
2. Sulla carta, la maiuscola della prima parola variabile è un'istruzione al lettore o va stampata nello spazio?
3. Per un corpus che non è un prodotto esatto, preferisci i buchi (numeri che non portano a nulla) o i doppioni (due numeri, uno stesso pensiero)? Nessuno dei due è biunivoco.
4. D2 va lasciato come conto di ricerche, o serve un fascicolo stampato di prova prima di qualsiasi scelta?
5. Un'edizione che esclude le frasi già nascoste dalla lista nera è un'altra edizione. Va misurata a parte, ancora senza adottarla?

A, B e C restano esperimenti. D1, D2 e D3 anche.
