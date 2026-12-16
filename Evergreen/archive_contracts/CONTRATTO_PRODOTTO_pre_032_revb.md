# Contratto del prodotto v0.4 — 11/12/2026 (NON congelato)

## Aggiornamento Prompt 032 (attivo)
Direzione di prodotto: **oracolo simbolico** (`SYMBOLIC_PATH_CONTRACT.md`).
All-start globale e P3C su pagine miste: superati (archivio).
Target commerciale invariato: 100–200 pagine, ~60 parole/pagina
(`PRODUCT_TARGET_BOOK_SCALE.md`) — **non** confondere col micro-gate S00.
Compatibilita' integrale delle scelte ammesse; italiano naturale;
libro fisico senza app; una parola ortografica per passo.

## Direttive permanenti Italian-only (D01-F, definitive)
- **ITALIAN-ONLY.** Il software ingerisce esclusivamente testi già disponibili in italiano.
- **NO TRANSLATION PIPELINE.** Nessuna traduzione via Cursor, ChatGPT, traduttori automatici o modelli IA locali per Tracegen.
- **NO LLM RUNTIME.** Nessun LLM/neurale come giudice o dipendenza di funzionamento; nessuna GPU per inferenza LLM.
- **SOURCE-INDEPENDENT GENERATOR.** Il generatore finale è deterministico e indipendente dalle opere usate in sviluppo.
- Preferire traduzioni umane documentate e legalmente ammissibili. Se un'opera non è reperibile in italiano con condizioni compatibili, escluderla senza bloccare il progetto.
- Ollama / Qwen / Argos / OPUS / NLLB e code di traduzione: **rimossi** dall'attivo.

## Decisioni esplicite dell'autore (vincolanti)
- Titolo: L’oracolo delle tracce; software: Tracegen, il generatore di tracce.
- Libro fisico: scegliere liberamente una sola parola per pagina, in sequenza, partendo da qualsiasi pagina, avanti o indietro. Tutte le parole visibili devono essere selezionabili senza condizioni dipendenti dalle scelte precedenti. Nessuna correzione, omissione, sostituzione o riordinamento a posteriori.
- Una parola isolata NON è una traccia conclusa. L'esperienza termina solo con una frase completa, sensata e incisiva: aforisma, precetto, proverbio originale, riflessione esistenziale/introspezione, motivazione non banale, ironia. Frasi brevi e lunghe; nessun tetto editoriale arbitrario. Non è richiesto che ogni prefisso sia una frase. Non ammettere percorsi senza almeno una chiusura valida.
- Non confinare il linguaggio a imperativi, infiniti o liste di ordini. Ricercare tutte le categorie grammaticali utili, naturalezza, varietà, immagini poetiche e profondità. La prova matematica delimita le soluzioni; eventuali compromessi richiedono decisione dell'autore.
- Massimizzare pagine e parole diverse per pagina, rispettando la qualità; blocco denso giustificato in rettangolo centrale, margini bianchi, codice nascosto; identità mistica e silenziosa, senza promesse soprannaturali.
- Costruire una grande biblioteca di aforismi, proverbi, precetti e riflessioni, con provenienza e diritti verificati. Astrarre il significato e realizzarlo usando esclusivamente parole/strutture compatibili. Non riprodurre o mascherare citazioni protette. Copertura dei concetti e qualità sono obiettivi espliciti, non dimostrati.
- Revisione editoriale operativa deterministica, non affidata all'autore, a revisori umani o a IA. Il motore genera, verifica, filtra e spiega secondo regole versionate e riproducibili; un risultato ignoto non diventa verde. L'autore decide requisiti e compromessi di prodotto, non giudica migliaia di frasi. Nessun LLM, embedding neurale o modello ML come giudice, estrattore necessario o gate. Eventuali studi comparativi storici non entrano nella pipeline. Nessun pass manuale o override che aggiri i vincoli.
- Se presente GUI: Windows x64 portable, moderna, intuitiva, comoda, controllo completo di biblioteca, lessico, schemi, generazione, verifiche, massimi, pagine, tracce, report ed export. La specifica propone una GUI effettiva da implementare nei gate previsti, senza imporre un framework non provato.
- **Book Studio (022):** visualizzatore permanente di ricerca a doppia pagina, riutilizzabile; non sostituisce la GUI produttiva R04. Vedi `BOOK_STUDIO_UX_SPEC.md`.
- **Pagine differenti:** obiettivo prodotto = contenuti stampati diversi; ripetere lo stesso blocco ABCD non e avanzamento editoriale. Vedi `PAGE_DIVERSITY_CONTRACT.md`.
- Cursor implementa; supervisione GPT una fase/un prompt alla volta. Prima di ogni fase ricerca online, studio/download legittimo e spike delle migliori risorse open source pertinenti. Spiegazione semplice obbligatoria di stato, esiti, problemi, conseguenze e alternative.

## Dominio da formalizzare in R00
N pagine attive, W_i finito di forme ortografiche distinte. Ordine fisico, qualsiasi inizio e entrambe le direzioni. Profilo FULL: tutte le scelte lessicali nei percorsi consentiti. Una o due parole non costituiscono traccia conforme alla missione; «almeno due» è solo limite inferiore logico di sequenza, non obiettivo editoriale. Chiusure ammesse solo quando la frase è completa. La lunghezza effettiva delle tracce emerge dalla ricerca linguistica e matematica: nessun minimo editoriale arbitrario. Segnali di chiusura analogici, punteggiatura, circolarità, direzione costante e stop all'ultima pagina restano da decidere sperimentalmente.

**Aggiornamento direttive autore (10/12/2026, non ancora contratto congelato):** rivisitazione di pagina ammessa (anche immediata, anche ripetuta); vietato il riuso della medesima occorrenza fisica (`occ_id`); la stessa forma lessicale su altre occorrenze può restare utile. Navigazione senza rivisita = sola baseline comparativa. Distinguere page_id / occ_id / surface / lemma / senso / funzioni.

Studiare percorsi con chiusura indipendente dalle parole (preferenza tecnica proposta), prefissi estendibili e massimo finito per sessione; confrontare stop a ogni pagina dopo un minimo con stop a chiusure strutturali. Vietare stop basati su istruzioni invisibili, vicoli ciechi, ritorno obbligato per correggersi, filtri di scelta. Pagine di servizio esplicitamente fuori dominio. Una chiusura deve essere riconoscibile/eseguibile su carta; non dipendere da un parser disponibile solo nel software. Se l'idea non è realizzabile senza regole supplementari, presentare controesempi e opzioni prima di cambiare il contratto.

## Livelli di garanzia
G0 percorso legale, parole stampate e ordine esatto, chiusura raggiungibile; G1 grammatica e morfologia; G2 compatibilità semantica formalizzata; G3 conformità editoriale alle regole deterministiche (naturalezza, incisività, varietà, sicurezza, originalità relativa). Per ogni livello distinguere PASS/FAIL/UNKNOWN/NOT TESTED, perimetro, assunzioni e certificato. G3 è un predicato operativo, NON una prova oggettiva di bellezza o senso per ogni lettore. Non basta rendere il controllo ripetibile: deve essere corretto rispetto a un modello indipendente, con controesempi e misure dei suoi limiti. Nessun verde globale se un vincolo hard è ignoto o violato; campionamento non prova universalità. Se il significato naturale non è formalizzabile a sufficienza, riportare BLOCKED/PARTIAL e proposte senza sostituire il giudizio automatico con uno umano o IA senza autorizzazione. L'autore può approvare una modifica esplicita di contratto, non trasformare un FAIL in PASS.

## Non-obiettivi
Nessuna divinazione garantita, diagnosi, terapia o prescrizione. Nessuna app necessaria per il lettore; nessuna pubblicazione automatica; nessuna copia di opere protette. Il numero di percorsi non equivale a frasi uniche o valide. Non promettere di esprimere ogni possibile concetto finché non dimostrato.
