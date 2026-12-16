# Tracegen B001.02 — sblocco dei contratti e patrimonio

Baseline: MustReview_B001_01_POSITIVO_20261215_225743.zip, SHA256 438ce5f88a82a4b3684151f49d95a9d0b1f15e748dd048dcacd31896a143c0ae. Pacchetto di integrazione GPT, non Must Review produttivo.

- `patch/`: 2 moduli riutilizzabili, 2 diff sulla baseline effettiva. 22 test autonomi (12 contratti/revisione, 10 tipi di argomento con morfologia sintetica). Non misurano il database linguistico locale. Le annotazioni non dimostrano una grammatica universale. La funzione shape riconosce il tipo di argomento, non l'intera struttura interna; anche una relativa malformata può avere il tipo nominale. L'intero giudizio resta separato.
- `data/`: pilot originale, annotazioni dei 25 frammenti, giudizi editoriali GPT di tutte le 20 tuple, manifest originale dell'HTML autore. Nessun giudizio umano inventato. 42 nuove reinterpretazioni da Leopardi, 34 riflessioni e 8 consigli. Fonte e hash preservati; tagli proposti, non verificati LMP.
- `incoming_cumulative/`: per preflight della stessa famiglia B001, 164 candidati, 928 decisioni di fonte. Il precedente guard valida tutti i riferimenti. Non sostituire i record vivi o riutilizzare alla cieca l'undo singolo. Duplicati esatti controllati sui due batch, non sull'intero DB. 717 fonti ancora PENDING_REVIEW, 24 DEFER_CONTEXT, 10 EXCLUDED_THIS_WAVE.
- `evidence/`: risultati dei test e conteggi. Nessun PDF nuovo da GPT in questa consegna: si modifica il controllo, non la grafica o i domini del pilota. Cursor deve rigenerare il PDF se modifica lo snapshot.

Leggere MANDATO_CURSOR.md. Nessuna promozione, nessun LOCK, nessun CURRENT. Lavorare sulla pipeline unica e non su modalità separate.
