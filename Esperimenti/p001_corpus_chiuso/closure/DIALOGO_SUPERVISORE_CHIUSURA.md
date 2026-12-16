# Dialogo tecnico — recinti visibili oltre il numero di gruppo

14 dicembre 2026. Non è una certificazione. A, B e C restano esperimenti. Nessuna regola del libro è stata adottata. Non esiste un canale diretto con il supervisore: questo foglio è il messaggio, con codice, controesempi e domande.

## Fatto

Il massimo di 25 frasi per prodotto cartesiano, dentro una firma di P001, è stato riprodotto. Il JSON coincide con `PROVA_INDIPENDENTE.json`. È un massimo dimostrato, non un migliore tentativo.

Il modello C, se il gruppo è visibile, ha 1000 frasi raggiungibili, zero estranee, zero mancanti, ruoli 800/200. Il numero del gruppo è solo uno dei modi per rendere visibile il recinto.

## Alternative disegnate, non adottate

1. Numero del gruppo. Già nel pannello. Funziona, ma chiede di leggere un codice.
2. Bordo del foglio. Tutto ciò che sta sulla stessa pagina si può combinare. Nessun numero.
3. Fascia. Una linea separa i gruppi sulla stessa pagina. Nessun numero. Si combina solo fra una linea e l'altra.
4. Riga. Ogni frase del corpus è una riga. Non si mescola con la riga accanto.

Simboli usati nella prova di scala: quadrato, triangolo, rombo, cerchio. Sono 4, sotto il tetto di 5. Il rettangolo non entra in questa prova.

## Prova di scala, non un nuovo pack

Cento pagine, trecento forme distinte per pagina, trentamila forme in tutto, nessuna forma ripetuta per gonfiare il conto. Le etichette sono `p0c0i0` e simili: non sono parole italiane e non sono entrate in libreria.

- Foglio a una colonna variabile (297 scelte e tre parole fisse): 297 frasi, zero estranee, zero mancanti. Ruoli sulla pagina: 237 e 60, cioè circa 80/20 ma non 80 e 20 esatti, perché 297 non è divisibile per 5.
- Riga: 100 righe per pagina, 3 forme nuove ciascuna, 300 forme. Ruoli 80 e 20 esatti. Una frase presa da due righe diverse non è nel corpus.
- Fasce da 11 forme: per arrivare a 300 forme servono 28 fasce su una pagina. Chiuso sì. Consultazione semplice no.

P001 ha 291 forme vere. Non riempie una pagina da 300 forme reali. Il gruppo più ricco ne ha 13.

Codice: `studio/services/closure_scale.py`, prova `studio/tests/test_closure_scale.py`. Pannello: `studio/qml/components/ClosureLabPanel.qml`, pulsanti Numero, Foglio, Fascia, Riga, Scala.

## Controesempi

Il bordo del foglio non basta sul bifoglio. Il libro mostra due pagine affiancate. La tupla (`p0c0i0`, `p1c1i0`, `p1c2i0`, `p1c3i0`) non sta nel corpus della pagina sinistra né in quello della destra. Se l'occhio salta il solco, nasce una frase estranea.

La fascia senza la linea ha lo stesso difetto: due gruppi sulla stessa pagina, senza un segno, si lasciano mescolare.

La riga resiste al bifoglio, perché la frase è già scritta per intero. Il prezzo è che il lettore non combina: legge.

## Domande per il supervisore

1. La riga stampata è ancora il libro combinatorio, oppure è un elenco di frasi finite?
2. Per il traguardo 100×300 accetti una pagina in cui cambia solo la prima colonna (297×1×1×1), sapendo che i ruoli escono 237/60 e non 80/20 esatti?
3. Sul bifoglio, quale segno visibile impedisce di saltare il solco? Basta una linea, o serve la regola della riga?
4. Il rettangolo resta fuori da questa scala. Va tenuto così finché non è un simbolo del libro?

Non ho scelto una risposta al posto dell'autore.
