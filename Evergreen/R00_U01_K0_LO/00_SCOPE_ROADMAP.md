# TRACEGEN | LO-00 — Ancoraggio alla roadmap e mandato
Versione 1.0 · 10 dicembre 2026 · addendum autoriale e di supervisione
Stato: APPROVATO come direzione di ricerca; risultati tecnici NON DIMOSTRATI.

## Scopo e precedenza
Tracegen genera L’oracolo delle tracce, libro fisico della collana Custodi di tracce. Il lettore raccoglie una parola per visita, senza riordinare, cancellare o sostituire le scelte. La ricerca riguarda la possibilità di garantire una chiusura sensata attraverso scelte arbitrarie legali, non il successo di un'app di suggerimenti.

Questi documenti costituiscono un addendum **non sostitutivo** agli Evergreen correnti. Non autorizzano cancellazioni, cambiamenti dei requisiti o rinumerazioni. In caso di conflitto: decisioni autoriali esplicite più recenti, contratto canonico e roadmap, quindi questo addendum per il solo perimetro autorizzato. Registrare eventuali conflitti in un decision log, non risolverli tacitamente.

## Roadmap canonica v0.2 (invariata)
Fonte: `Tracegen_Oracolo_delle_tracce_Seed_v0.2.zip`, `Piani/04_Produzione/11_Roadmap.md`. Percorso dei file nella repo attuale da verificare dopo la migrazione. Le sintesi qui sotto non sostituiscono i gate originali.

| Gate | Obiettivo | Stato |
|---|---|---|
| R00 | Ricerca, fattibilità, contratto, navigazione, garanzie e scelte di prodotto | PARTIAL, unico gate attivo |
| R01 | Biblioteca autorizzata, lessico, concetti, snapshot e benchmark | NON autorizzato |
| R02 | Grammatiche e compilazione concetti, confronto delle famiglie | NON autorizzato |
| R03 | Motore, verifica esatta/simbolica, spike portable | NON autorizzato |
| R04 | Revisione deterministica G2/G3, GUI | NON autorizzato |
| R05 | Ottimizzazione e frontiera di configurazioni | NON autorizzato |
| R06 | Falsificazione e controllo universale | NON autorizzato |
| R07 | Scalabilità, massimi utili, densità e diversità | NON autorizzato |
| R08 | Prototipo fisico, ergonomia, impaginazione e stampa | NON autorizzato |
| R09 | Identità, titolo, diritti, pitch | NON autorizzato |
| R10 | Release, verifica integrale, distribuzione portable | NON autorizzato |

0/11 gate completati. Ogni gate mantiene le proprie evidenze minime, GO, Must review e STOP. Gli spike R00 non equivalgono a implementazioni produttive dei gate successivi.

## Collocazione esatta del ramo
R00 → D01 (biblioteca pilota) → filoni D02–D05 (sintassi, semantica, verifica, sintesi) coordinati verticalmente → U01 → K0 → **LO (Lexical Objects)** → ritorno a K0 → K1–K3 → decisioni e D06/chiusura R00.

- D01: direzione italiana approvata, lacune documentali registrate; sufficiente per spike, non biblioteca produttiva certificata.
- D02: PARTIAL; GF RGL, Morph-it!, NLTK e prove CNL riutilizzabili, ma non validità universale.
- D03–D05: autorizzati soltanto come ricerca limitata all'universo U01; non chiusi.
- U01: candidato PARTIAL, NON LOCKED. Obiettivo originario di dieci concetti preservato.
- K0: nucleo iniziale anche di un solo concetto, per isolare il principio combinatorio. K1 (più concetti), K2 (più costruzioni), K3 (dieci fonti U01) sono checkpoint subordinati, non nuovi gate.
- LO: ramo temporaneo di K0; non nuovo prodotto, non piattaforma NLP generale, non pretesto per acquisire un vocabolario italiano completo. Prompt 014-B sostituisce il 014 non ancora eseguito; ne conserva le correzioni obbligatorie.
- **Aggiornamento PROMPT 015:** LO = ricerca tecnica **CONCLUSA**; evidenze confluite in K0.2. LO2 non autorizzato. Roadmap invariata.
- **Aggiornamento PROMPT 016:** K0.3 source-to-book extract U01-S08 `{dentro,nasce,quiete}`; LO resta concluso; nessun LOCK.

## Decisione autoriale
Profilare un patrimonio selezionato di parole come oggetti con capacità, obblighi, restrizioni e letture alternative; lasciare che siano regole e proprietà matematiche a guidare la ricerca delle configurazioni. Sintassi e semantica sono coordinate, ma distinte. Le fonti diventano rappresentazioni astratte di interpretazioni dichiarate, esprimibili con il nostro linguaggio italiano. Progressione: una vittoria controllata, ricertificazione, espansione. Nessuna promessa di esprimere ogni concetto umano con un lessico finito.

## Evidenze di partenza e problemi aperti
Fonte diretta: `MustReview_R00_20261210_1205_U01_microuniverso.zip`, SHA256 `8447b94591c67ba5086393134e02320c9dd81f65325b3a3392b853b4808ff3ed`. Consegna Cursor: 35 record lessicali, 16920 sequenze sintattiche, 10 riformulazioni G1, P0 positivo riportato, P3 negativo. Supervisione precedente: 43/43 hash, riproduzione run_u01, ma M4 può essere erroneamente True; 13320/16920 G2 WELL_FORMED, non significati certificati. D02-C: 126/312 accettate da G1 nella fixture; 0/35 parsing letterario integrale. Questi sono esiti storici delimitati, non certificati da promuovere.

Revisione diretta dei sorgenti U01: `grammar/g1_u01.py` usa insiemi e pattern posizionali; `semantics/g2_engine.py` accetta alcuni predicati sconosciuti e confronta superfici con target; `mcheck/verifier_exact.py` chiude su G1, usa `any_ok` e ignora rami falliti; `certificate/CERTIFICATE_VERIFIER.py` non ricertifica tutte le proprietà. Le correzioni sono prerequisiti del ramo, non un motivo per cancellare il codice storico.

## Invarianti autoriali
- Italian-only: niente traduzione fra lingue, nessun LLM o modello neurale nella pipeline operativa. Riformulazione concettuale interna all'italiano consentita.
- Fonti approvate artisticamente: Tagore/Taglialatela; SuttaCentral/Zappa e Laozi/Castellani con selezione; Heusos in quarantena; esclusioni precedenti conservate. Approvazione fonte ≠ approvazione unità/diritti.
- Lettore: ogni parola visibile selezionabile secondo profilo, nessun filtro nascosto, nessuna app necessaria sul prodotto finale; una o due parole non chiudono editorialmente. Apertura libera P3, bidirezionalità e rivisite (anche immediate nel profilo pertinente) restano obiettivi, non fattibilità dimostrata.
- Pagine apparentemente miste, densità, qualità e varietà; nessun ruolo evidenziato; nessuna deroga silenziosa. P0 guidato solo controllo. Punteggiatura/ancore ancora sperimentali, E01–E13 preservati.
- Revisione deterministica senza giudice umano o IA per ogni frase. GPT e autore approvano modello, interpretazioni iniziali, risultati di laboratorio e compromessi; nessun override dei gate.
- Windows x64 portable, no Docker, no cloud obbligatorio, nessun costo non autorizzato, CPU offline, massimo 399 righe fisiche per sorgente proprietario, cartelle leggibili, Git locale senza push, scritture nella repo, log e resource guard.

## Condizioni d'uscita
LO è concluso come ricerca circoscritta quando esistono: (a) verificatore corretto su fixture indipendenti; (b) schema profili utilizzato realmente; (c) confronto riproducibile fra approccio esistente e composizione lessicalizzata; (d) ricerca inversa effettiva entro dominio dichiarato; (e) candidato K0 certificabile oppure confutazione/bound con evidenze e limiti. Se non funziona, tornare a K0 con diagnosi e alternative, non allargare automaticamente LO. Un successo astratto non è una vittoria editoriale. LOCK solo dopo supervisione e approvazione autoriale.

## Protocollo
Cursor: baseline → ricerca mirata → implementazione minima → test → report → Evergreen → Must review → STOP. GPT verifica e fornisce direttamente il mandato successivo se la direzione è chiara; decisioni autoriali esplicite per cambi di contratto. Nessun avvio autonomo K1/U02/R01. Conservare precedenti evidenze e documenti, aggiornare stato e checklist per riferimento, non sostituire tutto il contratto.
