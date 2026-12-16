# Handover — densità e mescolamento sulla stessa strada

Il libro non è finito. Questo foglio separa i fatti dalle proposte.

## Cosa dicevano i sette blocchi, e cosa è nel codice

A. `alias_b001_book_current._families_for_renderer` legge il pilota. Confermato. Il PDF nuovo non passa di lì: legge `seed_anchors.jsonl` e scrive un job a parte.

B. `book_service.load_oracle_book` e `export_oracle_pdf` chiamavano solo il generatore B001. Confermato, ed è stato il punto di innesto. Se esiste il job TG-SCALE-01, Libro mostra quello. Altrimenti resta il pilota. CURRENT non si tocca. Il permesso di stampa resta falso.

C. `oracle_24_mixbuild._thoughts` legge solo i 72 semi. Confermato. Il job nuovo non usa quella funzione.

D. `oracle_24_mixcheck.check_opened` conta gli incroci di pensieri diversi come rifiutati e restituisce sempre ammesse 0, anche quando i tre pezzi sono dello stesso pensiero. Confermato, con questa correzione: non è un giudice linguistico. È un contatore che non può ammettere. Il dominio nuovo non usa la provenienza come veto. La provenienza si registra. L'ammissione resta 0 perché l'autore non ha firmato.

E. `oracle_24_mixsat.assign_real` mette al massimo 4 pensieri per porta e massimizza gli spostamenti. Confermato. Non è stato cambiato: è l'assegnazione dei 72 semi interi, non il dominio dei frammenti. Cambiarlo avrebbe mosso i semi senza una prova linguistica.

F. `alias_staging_undo` è un solo oggetto. Confermato. Il giornale che si aggiunge sta in `alias_lot_journal.py` e sulle copie passa le prove. Il vivo non è stato collegato: vedi la domanda 3.

G. Altri percorsi fissi: il renderer diagnostico scriveva in copertina «5 porte candidate» anche per un altro job. Ora il titolo e la copertina si possono dire, e senza argomenti il testo di prima resta. Non c'è una seconda pipeline permanente.

## Patrimonio, senza sommare insiemi diversi

Libreria: 2073 pensieri, 2073 testi distinti. Importati 1951. Candidati in sosta 122, tutti con un taglio che ricompone. Diritti verificati 951. I 122 hanno un diritto dichiarato da ricontrollare, non una liberatoria. Alias in bozza: 1000. Token già scritti: 1979. Blacklist di forme: 165663. Registro esclusioni: 166023, non è la lista dei pensieri.

Semi: 72, nessun testo in comune con la Libreria. Riserva: 42, nessun testo in comune con la Libreria né con i 122. Non si sommano.

Ammessi: 0. Resa fino al libro: 0%. Il recupero possibile è una decisione umana e, prima, materiale tagliato per un contratto. Non è un interruttore.

## Prova di mescolamento

Tre porte, ciascuna con 3 inizi, 3 centri e 3 finali, da famiglie diverse, 27 percorsi ciascuna, 81 in tutto. Forme accettate 24, rifiuti 0, non decise 57. Gli originali scelti restano nel prodotto perché i loro tre pezzi stanno nella stessa porta. Ammesse 0. Quattro letture: macchina, contratto non annotato su questi semi (quindi non un passaggio annotato), proposta GPT assente, autore assente.

Una griglia 10×10×10 sugli stessi semi, solo misurata e non stampata: 1000 percorsi, 54 accettate, 160 rifiuti, 786 non decise. Non è stata messa nel PDF. Le griglie 25 e 50 non sono state stampate: la griglia 10 contiene già rifiuti, e allargarla non diventa una porta verificata. Il materiale tagliato non basta per 24 porte da 10 pezzi: 24×10×3 fa 720 posti, i semi sono 72 pensieri.

## Distanza

Parole per pagina di testo in questo PDF: circa 1,15. Nel riferimento, il supervisore conta circa 300,64. Forme distinte per pagina di testo nel riferimento, ricalcolate: 71,61. Qui sono una frazione di 1. Rapporto indicativo sulle parole: circa 0,4% del riferimento. B001.02 era circa 1,32 parole per pagina di testo: questo PDF non è più denso. È un'altra prova, con più di una famiglia nella stessa porta e con i rifiuti tenuti fuori dalla stampa.

Causa principale. Mancano pezzi compatibili. I verbi che chiedono una preposizione restano non decisi, anche quando la scheda c'è, perché gli schemi con più argomenti vengono saltati. Senza quella prova non si riempiono le pagine, e non si riempiono con copie.

Prossimo intervento. Rispondere alle quattro domande. Poi, se autorizzato, collegare il giornale e chiedere il pack 001. Non importare i 42 prima di un GO.
