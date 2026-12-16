# Chiusura fisica di P001 — esperimento, non una regola

Revisione: 2026-12-14. Non certifica il libro. Non tocca CURRENT. Non produce P002. Non cambia da solo le regole del foglio.

## Cosa ha dimostrato il supervisore, e la riproduzione

Lo script `audit_rectangles.py` è stato rieseguito sul csv originale. Il risultato è identico al suo, byte del file di prova compresi. Il codice del csv coincide.

Per ognuna delle tre firme il massimo di un prodotto cartesiano chiuso è 25 frasi. Non è «il meglio che si è trovato cercando». È un massimo dimostrato: esiste un gruppo vero di 25 frasi, e la colorazione del grafo di compatibilità dice che un gruppo più grande non ci sta. Non è un limite della lingua italiana. È un limite di questo corpus, se il lettore può mischiare liberamente le parole di una firma.

## I tre modelli

A. Simboli attuali, scelta libera. Il lettore prende qualsiasi parola che sta sotto quel simbolo. Nascono centinaia di migliaia, o milioni, di frasi che non sono nel corpus.

B. Il percorso intero dei simboli è visibile e obbliga a restare su quella firma. Le estranee calano, ma restano: 11640, 5701800 e 1161016 sulle tre firme. Il massimo chiuso resta 25.

C. Esperimento. Ogni gruppo di frasi compatibili ha un numero visibile, già presente nel pack (per esempio B01). Si combina solo dentro quel gruppo. Risultato: 1000 frasi raggiungibili, zero estranee, zero mancanti, ruoli 800 e 200. Vale solo se il lettore vede il gruppo. Non è stato adottato come regola del libro.

Senza il rettangolo restano 800 frasi, sulle firme a tre e quattro simboli. Il modello C è chiuso anche lì. Le 200 frasi col rettangolo non sono state cancellate: sono solo misurate a parte.

Il gruppo chiuso più ricco ha 13 forme distinte, non 300. Ripetere la stessa parola con numeri diversi non è stato usato per gonfiare il conto. Una pagina da 300 forme distinte, qui, non può essere un solo gruppo chiuso.

## Come il lettore riconosce il gruppo, nell'esperimento

Tre idee, una sola disegnata nel pannello:

- un riquadro per gruppo, e si combina solo lì;
- un numero piccolo accanto alle parole dello stesso gruppo (è quello che si vede, per esempio «segno B01»);
- la chiave del blocco scritta in chiaro.

Non sono 40 simboli geometrici nuovi. Non si chiede al lettore di sapere se una parola è un verbo o un nome.

Nel pannello Chiusura, scegliendo la prima parola di ogni colonna del gruppo B01, la frase «ascoltare richiede attenzione» risulta nel corpus. Una mescolanza tra due gruppi, nel modello A, si può comporre e non è nel corpus. Nel modello C quella mescolanza non è selezionabile.

## Schede, Spezza, Mix

La catena è stata eseguita su una copia temporanea, non sulla libreria vera. Mille frasi, quattromila token dopo Spezza, 314 forme con una categoria letta dalla scheda (`morphology.upos`). Nessuna forma del gruppo è stata tolta. Le altre porte della scheda non sono state imposte: il lucchetto delle famiglie e l'obbligo di oggetto, nel programma di oggi, nasconderebbero combinazioni che sul foglio restano componibili. Qui la scheda informa, non cancella.

## Importazione e frasi nascoste

Un csv nuovo non viene più segnato da solo come roba dell'autore. Prima si controlla che le parole del testo siano quelle dichiarate, e solo dopo si registra il file. Se lo stesso identificativo torna con un testo diverso, non si sovrascrive. Se l'elenco cambia, le pagine già composte non restano valide.

Le frasi già entrate in libreria non sono state riscritte. Il file della libreria non è cambiato.

Le frasi nascoste di P001 sono 516, con i filtri accesi. Il motivo è una parola già vietata. Le più frequenti vengono da regole di politica già presenti (imperativo o congiuntivo), non da uno spegnimento della lista. L'elenco frase per frase è in `evidence/frasi_nascoste.json`.

## Pagina da 300

È una prova di impaginazione: 291 forme del pack più 9 parole vere prese dai testi già in archivio (Leonardo e le altre fonti curate). Sta nel foglio senza uscire dai bordi. Non è una pagina chiusa e non è una pagina del libro.

## Recinti al posto del numero, e prova oltre P001

Il numero del gruppo non è l'unico segno. Nel pannello, sotto C, ci sono anche il bordo del foglio, la fascia e la riga. Nessuno è la regola.

Una prova di cento pagine per trecento forme distinte, con etichette che non sono parole del libro, resta chiusa e non ripete le forme. La riga dà 80 riflessioni e 20 consigli per pagina. Il foglio a una sola colonna variabile dà 237 e 60. Servono 28 fasce per mettere 300 forme su una pagina: chiuso, ma non comodo. P001 ha 291 forme vere, non 300.

Il bordo del foglio non basta quando si vedono due pagine insieme. Il dialogo con le domande per il supervisore è in `closure/DIALOGO_SUPERVISORE_CHIUSURA.md`.

## Decisione che resta all'autore

A, B o C, e dentro C quale recinto. Il programma non ne ha scelta una.
