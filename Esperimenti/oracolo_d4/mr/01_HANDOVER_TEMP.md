# Trasferimento — Oracolo D4

## Prima e dopo

Prima c'erano gli esperimenti A, B, C e l'Oracolo D (D1, D2, D3). Restano tutti. D4 è un pannello nuovo, aperto dal bottone D4. Non sostituisce le sette stazioni e non riscrive il libro.

Il pacchetto del supervisore è stato tolto da `Must review/da smistare` e messo in `Esperimenti/oracolo_d4/pacco_supervisore`. Il suo PDF è una prova sua. Tracegen ne ha stampato un altro.

## Come funziona, in breve

Ci sono tre elenchi: 1500, 1500 e 1200 voci. In tutto 4200 frammenti. Il lettore ne prende uno dal primo, uno dal secondo e uno dal terzo. La frase è la loro unione, nell'ordine scelto. Non c'è somma, non c'è chiave, non c'è un filtro che nasconde le combinazioni scomode.

I numeri in apertura sono mescolati. Nel dizionario, dalla pagina 19 alla 100, gli stessi numeri tornano in ordine crescente. Ogni numero ha una sola voce.

Il prodotto 2,7 miliardi si dimostra perché le prime due sezioni non hanno un frammento che sia l'inizio di un altro, e la terza sezione non ripete i testi. Non serve scrivere tutte le frasi.

## Dove sta il codice

- `studio/services/oracle_d4.py` — carica il dizionario congelato, controlla la prova, legge tre numeri.
- `studio/services/oracle_d4_print.py` — scrive le 100 pagine.
- `studio/services/oracle_d4_audit.py` — rilegge il PDF e confronta ogni voce.
- `studio/services/oracle_d4_lang.py` — conta le ripetizioni e il lotto curato di 80 frasi.
- `studio/qml/components/OracleD4Panel.qml` — finestra scura.
- Il bottone è in `studio/qml/main.qml`. Il collegamento è in `studio/bridge_fase7.py`.

Il dizionario non viene rigenerato. `build_model.py` e `print_book.py` del supervisore non sono stati rilanciati: il primo riscriverebbe i file, il secondo cerca un carattere che su Windows non c'è.

## Inventario della pipeline

Niente è stato cancellato.

- Tenere: Vocabolario, Libreria, Alias, Qualità, la stazione Libro, il pannello Oracolo D1–D3, il pannello Chiusura.
- Adattare più avanti, non ora: Spezza potrebbe diventare il posto dei frammenti; Mix potrebbe diventare il progetto dei numeri. D4 non usa il motore di Mix.
- Rimandare: il cambio dei nomi delle sette stazioni; l'ingresso di questi frammenti in libreria; il lotto di 80 frasi, che non è oro.
- Ritirare: nulla.

## Decisioni

Il corpo è Times New Roman, non Georgia. Su questo computer Georgia, dentro il PDF, spezza le parole (`futuro` diventa tre pezzi) e l'apostrofo si perde. Con Times New Roman la rilettura torna uguale al dizionario, apostrofo compreso. I numeri restano in Segoe UI.

Le larghezze si misurano sul foglio, non sullo schermo. Per Georgia le due misure non coincidevano e le parole si accavallavano. È il difetto corretto dopo la prima stampa.

Il foglio di Tracegen è A5 arrotondato al punto intero (420 × 595). Il PDF del supervisore usa il decimale. La differenza è meno di un punto. Resta un A5.

Con le misure giuste il corpo che entra è 10,25 punti, non 10,5. Le parole per pagina restano tra 316 e 325, perché le pagine si dividono contando le parole, non i punti.

L'alternativa da 150 numeri a pagina entra ancora: 68 pagine di dizionario a 9,75 punti. Non è illeggibile. Però le parole per pagina salgono a circa 386 e escono dalla fascia già misurata. Per restare in quella fascia, dentro 100 pagine, i numeri stampati restano 300 per pagina. Sul video si possono sfogliare a 60, più grandi.

## Risultati

- Pagine: 100. Di cui 4 di servizio, 14 di numeri (5 + 5 + 4), 82 di dizionario.
- Voci rilette dal PDF di Tracegen: 4200, tutte uguali al dizionario, nessuna mancante.
- Formulazioni: 2 700 000 000. Riflessioni proposte: 2 160 000 000. Consigli: 540 000 000.
- Parole stampate, senza i numeri: 26 220. Parole diverse in tutto il libro, con un conteggio semplice: 519.
- Forme diverse in una pagina di dizionario: da 94 a 132. Il traguardo storico di circa 300 forme diverse per pagina non è raggiunto.
- Coppie apertura-chiusura controllate: 1 800 000. Ripetizioni della stessa frase: 5. Sono tutte la chiusura 3538, «anche quando il futuro appare incerto.», con le aperture 4, 415, 851, 980 e 1422. Il pezzo di mezzo non le aggiusta: sono 5 × 1500 = 7500 frasi raggiungibili che si ripetono. Non sono state nascoste.
- Lotto curato a parte: 13 frammenti, 80 frasi, 64 riflessioni e 16 consigli, senza le stesse parole di contenuto fra le tre parti. È un esperimento, non il corpus.
- Il pilota da 15 000 frasi, già nel pacchetto, è stato ricontato in memoria: 20 × 25 × 30, tutte diverse, 12 000 e 3 000. Il file delle combinazioni non è stato riscritto.

## Cosa contestare

1. Le 300 forme diverse per pagina non ci sono. Ci sono circa 320 parole stampate, ma molte si ripetono.
2. Una chiusura che ripete l'apertura basta a non dichiarare il senso chiuso.
3. Il telaio grammaticale (due punti, infinito, coda) non dimostra che ogni unione abbia senso.
4. I 2,7 miliardi sono formulazioni, non 2,7 miliardi di pensieri diversi.
5. Non c'è un canale diretto con il supervisore: questo foglio è il messaggio.

Il libro corrente non è stato modificato. La libreria viva non ha ricevuto questi frammenti.
