# B001.01 — passaggio positivo, non promozione

Base: MustReview_B001_01_PATCH_20261215_214915.zip (SHA 88716dd8db3308105bdf1365839b1523221c0f11b8a9c938cc08a2bf69041619).

- 10 pensieri selezionati dai 122 reali, testo e ID identici; 5 porte candidate da 2×1×2; 20 formulazioni, 10 originali e 10 nuove, 25 frammenti distinti. 16 riflessioni e 4 consigli per etichetta. Tutte le coordinate e i testi PDF verificati. Non sono contratti LMP dimostrati, nessuna approvazione umana o commerciale. Le altre 19 porte restano vuote. Non è un passo significativo verso la densità finale: è un test del percorso positivo.
- `Oracolo_B001_01_DIAGNOSTICO.pdf`: renderer ufficiale adattato solo per porte vuote e dicitura diagnostica, senza cambiare la struttura 4+24+72. Niente font distribuiti.
- `Revisione_autore_B001_01.html`: lettura e decisioni offline, 20 casi pilot (predefinito) o 122 originali + 10 incroci. Nessuna scelta preselezionata, esportazione JSON anche parziale. Le decisioni sono solo editoriali, non un'autorizzazione automatica alla produzione.
- `patch/undo_lot.diff`: patch della funzione undo sul sorgente consegnato, non modifica il guard. Non ripristina snapshot vecchi; rifiuta modifiche, lock, alias aggiunti e fonte mancante/alterata. Invalida token e report, richiede rigenerazione. Applicare solo dopo controllo diff; testato con store JSON reale su copia temporanea, invalidazione vista simulata. I consumatori GUI/Mix/Libro non sono presenti: verificare gli ulteriori cache key e non consentire annullo durante job.
- `replay/store_fixture/`: solo replay, non installare; contiene store e moduli del Must Review, non il progetto vivo.

## Replay
`python -X utf8 replay/test_undo.py` (8 test).
`python -X utf8 replay/verify_pilot.py` (PyMuPDF; già eseguito).
`replay/render_diagnostic.py` accetta gli stessi parametri del renderer ufficiale; usare i font già autorizzati nella repo. Non sostituire l'exporter produttivo con la variante diagnostica.

## Prossimo risultato
Un ponte dalla revisione dei pensieri a una **anteprima diagnostica** vera attraverso Spezza, Mix, Qualità e Libro. Non promuovere candidati modificando a mano campi o simulando approvazioni. L'autore può esprimere giudizio editoriale attraverso il file HTML. Le verifiche LMP, policy e diritti restano separate. Non usare il vecchio pool da 1979 token come prova di ammissibilità moderna. Attivare materiale solo mediante gate esplicito, non rimuovendo staging_lot alla cieca.
