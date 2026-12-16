# D4 — tre scelte indipendenti, prova 100 pagine

Stato: PROTOTIPO DIAGNOSTICO. Non corpus approvato. Non CURRENT, LOCK o certificazione.

## Contratto fisico candidato
- Esattamente 100 pagine interne A5 (148 × 210 mm); copertina esterna esclusa.
- 4 pagine di servizio, 14 numeriche in tre sezioni (5+5+4), 82 di dizionario in testo continuo.
- Un numero da ciascuna sezione, senza somma, concatenazione o dipendenza dalle scelte precedenti.
- Numeri mescolati in apertura; ogni numero ha una sola voce testuale, stampata in ordine crescente.
- Il lettore recupera tre voci e le legge nell'ordine delle tre scelte. Nessun filtro occulto.
- Numeri scelti prima della lettura. Nessuna promessa di divinazione.

## Misure riprodotte
1500 × 1500 × 1200 = 2.700.000.000 formulazioni testuali distinte (non concetti indipendenti).
4200 frammenti unici; 26220 parole stampate, escluse le etichette numeriche. 316–325 parole per pagina di dizionario, 94–132 token distinti per pagina (normalizzazione semplice). Non raggiunte 300 forme distinte per pagina. Corpo 10,5 pt; etichette 8,19 pt. 1200/1500 inizi di riflessione, 300/1500 di consiglio: 80/20 delle combinazioni per intento proposto, non classificazione semantica certificata né probabilità effettiva di lettura.

La prova matematica di iniettività usa i primi due insiemi senza prefissi propri in token normalizzati: due frasi uguali devono avere lo stesso primo frammento, poi lo stesso secondo e infine lo stesso terzo. Non enumera 2,7 miliardi di frasi. Il verificatore indipendente legge tutte le 96 pagine operative del PDF, confronta 4200 numeri iniziali e 4200 voci testuali con il manifest e verifica i rettangoli di testo. Zero divergenze, zero intersezioni significative, zero fuori margine rilevati. Controllo visivo di pagine campione, non test su carta.

Il prototipo è generato con strutture linguistiche ripetibili: non 4200 frammenti scritti e revisionati individualmente. 519 token distinti globali con normalizzazione semplice. Il limite principale è editoriale: ripetitività, genericità e alcune combinazioni ridondanti. Esempio effettivo 0415,1501,3538: «Se il futuro appare incerto, prova a ridimensionare un’aspettativa con curiosità anche quando il futuro appare incerto.» Non è una frase estranea al dominio, ma è stilisticamente inadeguata. La chiusura matematica non prova qualità o senso universale.

## Riproduzione
Python 3, reportlab, PyMuPDF. `python -X utf8 build_model.py`, `python -X utf8 print_book.py`, `python -X utf8 verify_print.py`. Il generatore PDF usa Liberation Serif/Sans dal percorso Linux indicato nel codice; per Windows configurare un font di sistema/portable legittimo e ricontrollare la geometria. Nessun font distribuito. Il PDF già prodotto può essere verificato senza rigenerazione. Sorgenti tutti sotto 400 righe.

`pilot_15000/` contiene il micro modello 20×25×30 (75 frammenti, 15000 formulazioni esplicitamente enumerate), utile come controllo positivo; non è il modello denso e non va fuso automaticamente con esso.

## Riferimenti
- OuLiPo, sostituibilità dei versi di Queneau: https://oulipo.net/fr/texte-images-et-manipulations
- KDP, linee guida tipografiche: https://kdp.amazon.com/en_US/help/topic/G201857950 (minimo di stampa non equivalente a leggibilità).
