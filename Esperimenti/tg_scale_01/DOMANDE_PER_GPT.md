# Domande per il supervisore

Nessuna di queste è una richiesta all'autore. Il progetto vivo non è stato modificato.

## 1. Quale numero chiude il libro

Problema. Il chiarimento di prodotto parla di circa 300 forme distinte per pagina. Il riferimento misurato di nuovo qui ha media 71,61 forme distinte per pagina di testo, e il supervisore conta 300,64 parole stampate per pagina di testo. Sono misure diverse.

File. `studio/services/oracle_24_reference.py`, funzione `reference_measure`. PDF di questa tappa: `Esperimenti/tg_scale_01/job/snapshot.json`.

Input. Famiglie del riferimento e il manifest delle pagine di testo. Nel job: 3 porte, 81 percorsi, 24 forme accettate, 0 rifiuti, 57 non decise, circa 1,15 parole per pagina di testo.

Controesempio. Contare le 4 pagine di servizio e le 24 di scelta nel denominatore abbassa ancora la densità e non è la densità testuale.

Tentativi. Entrambe le misure sono state tenute. Nessuna è stata scelta come soglia.

Alternative. Tenere 300 parole stampate come densità tipografica e 300 forme come obiettivo di prodotto, sapendo che il riferimento stesso non raggiunge 300 forme.

Decisione richiesta. Quale delle due, o quale coppia, è il vincolo di uscita. Non è stato deciso qui.

## 2. «Dipende» non separa l'errore dalla mancanza di prova

Problema. `Il coraggio dipende la volontà.` non diventa un passaggio. Non diventa nemmeno un rifiuto di reggenza. La scheda di «dipendere» c'è e ha 3 schemi. Anche `dalla volontà` resta non deciso.

File. `studio/services/porte_argument_shape.py`, funzione `government`. Chiamata da `oracle_porte_verify.judge` con struttura `N`.

Input. `judge("Il coraggio", "dipende", "la volontà.", "N")` e lo stesso con `dalla volontà.` Esito di entrambi: `FORMAL_UNKNOWN`, motivo `scheda_o_reggenza`, `tpas_patterns` 3.

Controesempio. `Le memorie resta la soglia.` è un rifiuto, motivo `accordo`. L'accordo si vede. La reggenza, no.

Causa nel codice. Gli schemi con più di un argomento obbligatorio vengono saltati. Se nessuno schema a un solo argomento coincide, il risultato resta non deciso, perché una mancata corrispondenza non è la prova che la frase sia sbagliata.

Tentativi. Non ho trasformato il non deciso in rifiuto: sarebbe una prova che il codice dice di non avere. Non ho trasformato `dalla volontà` in passaggio.

Alternative. Regola proponibile, non applicata: se ogni schema richiede una preposizione e il complemento è un nome senza preposizione, rifiuto di reggenza; se la preposizione articolata coincide con lo schema, passaggio. Va detto se «dalla» vale come «da».

Decisione richiesta. Si può aggiungere quella regola, sì o no.

## 3. Il giornale del progetto vivo è ancora uno solo

Problema. `import_lot` scrive `proj["alias_staging_undo"]` come un solo oggetto. Un secondo lotto cancellerebbe la possibilità di annullare il primo.

File. `studio/services/alias_b001_staging.py`, intorno alla riga 204. Il giornale nuovo è `studio/services/alias_lot_journal.py` e funziona sulle copie: lotto A, lotto B, annullamento di B con A conservato, conflitto, lock, blacklist, ripristino se il lotto è nel giornale ma non nelle frasi. Il progetto vivo è rifiutato.

Input. Prove in `studio/tests/test_tg_scale_01.py`, 8 riuscite. Impronta del vivo prima e dopo il job: `d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd`.

Controesempio. Collegare subito `import_lot` al giornale nuovo cambierebbe la forma che i test dell'annullamento dei 122 si aspettano.

Decisione richiesta. Autorizzare il collegamento sul progetto vivo, senza importare i 42, oppure lasciarlo spento fino a un GO.

## 4. Le porte D ed E non sono la struttura «D» del giudice

Problema. Nel libro, la porta D è nome-verbo-preposizione-infinito e la porta E è imperativo prima dell'infinito. Nel giudice, la lettera `D` significa un imperativo nel pezzo centrale, con una virgola. Non è la stessa cosa.

File. `studio/services/oracle_porte_verify.py`, funzione `judge`, rami `structure == "D"`. `studio/services/alias_b001_diagnostic.py` non chiama il giudice sulle porte che non sono `NP_V_OBJ`.

Input. Questa tappa ha giudicato solo la struttura `N`.

Costo di un'integrazione vera. Una cornice nuova, con prove di accordo, di preposizione e di infinito, e test propri. Non è un cambio di nome.

Decisione richiesta. Specificare la cornice di D e di E prima di scrivere il giudice. Fino ad allora restano non decise.
