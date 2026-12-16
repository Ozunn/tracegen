# Tracegen — prova di scelta compatibile

Proposta separata dalla roadmap R00–R10, **non approvata**. Non modifica il contratto P3.
Aprire `ORACOLO_PROVA_100_PAGINE.html` offline. Selezionare 50/100/200 pagine. In Lettore si possono scegliere tutte le occorrenze non usate; in Laboratorio sono evidenziate le continuazioni compatibili. Il prototipo non blocca le scelte sbagliate.

## Proprietà dimostrata
Per ogni prefisso proprio del linguaggio generato che non sia già una chiusura, e per ogni pagina, esiste almeno una forma che estende il prefisso. Ogni forma stampata può essere scelta per prima. Ogni formulazione contiene forme distinte, dunque nessuna continuazione compatibile richiede il riuso della stessa occorrenza. I percorsi compatibili chiudono in 3–4 parole. Non è vero per percorsi arbitrari: `puoi potresti` è un controesempio.

200 pagine distinte, 10 parole per pagina, 32 forme, molte ripetizioni globali. Le versioni 50/100 sono sottoinsiemi. Le ripetizioni sono un limite del pilota, non un risultato editoriale desiderato. La grammatica ha 6 schemi tipizzati e produce 390 superfici. Il controllo matematico non equivale a verifica della qualità editoriale o a G0–G3. Nessun testo è stato approvato dall'autore.

`prova.py` carica i profili e la grammatica JSON (dati autorevoli del pilota), rigenera CSV, pagine, catalogo, report e HTML. Quattro ablation test a variabile singola dimostrano che status, frame_kind, semantic_class e feature di puoi determinano l’ammissione al ruolo M2. Python standard library. Verifica indipendente effettuata anche ricostruendo i ruoli dai profili: 27.000 controlli prefisso/pagina, nessun errore. Parità del payload HTML e sintassi JavaScript verificate. Test browser effettuato con Chromium di sistema e Playwright caricando il contenuto HTML: selezione, navigazione casuale, chiusura, reset, selezione libro 200 e salto all’ultima doppia pagina. Zero errori JavaScript. Non testato su Windows.

## Dati lessicali
`CANDIDATE_PROFILES.json` e CSV: 32 profili pilota, non inventari completi delle letture. `SNAPSHOT_026`: dati effettivi della LexDB e probe 025 consegnati da Cursor, conservati separatamente. Non costituiscono un dizionario generale italiano. Il download della risorsa completa Morph-it! non è riuscito nell'ambiente GPT. Recuperare nella repo il file originale già utilizzato in D02, o scaricarlo dalla fonte verificata e conservarlo con licenza, hash, metadati e indice consultabile.

- Morph-it! 0.4.8, risorsa morfologica: https://parli.di.unito.it/resources_en.html ; https://github.com/TraMOOC-Impleval/lemmatize_italian_data (mirror con licenza).
- T-PAS, frame verbali: https://tpas.fbk.eu/resource ; verificare licenza della distribuzione.
- CompL-it, lessico morfologico e semantico: https://dspace-clarin-it.ilc.cnr.it/items/fa418547-f25b-42eb-9f65-2bc27e035fb5 (CC BY-NC-SA 4.0: non incorporare in pipeline commerciale senza autorizzazione appropriata).
- GF RGL: https://www.grammaticalframework.org/doc/
- Frequenza e familiarità: https://www.internazionale.it/opinione/tullio-de-mauro/2016/12/23/il-nuovo-vocabolario-di-base-della-lingua-italiana (verificare diritti dei dati).

Non modificare la repo o la roadmap in base a questa prova senza decisione autoriale.
