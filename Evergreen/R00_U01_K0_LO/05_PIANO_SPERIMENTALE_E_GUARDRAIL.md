# TRACEGEN | LO-05 — Piano esecutivo, guardrail e gate d'uscita
Versione 1.0 · 10/12/2026 · applicazione del Prompt 014-B.

## Priorità
Questa deviazione è breve e circoscritta a R00/U01/K0. L'obiettivo è dimostrare utilità degli oggetti lessicali nella ricerca inversa del primo nucleo; non rifare D01, non completare D02, non implementare R01–R10. Riutilizzare i 35 record U01 come candidati; 20–50 lemmi indicativi per spike, non quota obbligatoria. Partire da 3 occorrenze, eventuali 4–5 soltanto se motivate e con limiti dichiarati. Non aumentare indiscriminatamente il numero di candidati o il dominio. Se il primo spike fallisce, consegnare evidenza e raccomandazione di ritorno a K0: nessuna deviazione successiva automatica.

## WP1 — Baseline, verificatore e semantica
- Baseline Git locale, salvaguardia sorgenti e risultati storici; non cancellare o sovrascrivere prove invalidated. Rileggere contratto e roadmap canonici.
- Riprodurre il falso positivo A,B,C e correggere quantificatori, UNKNOWN, M0, G0–G3, M2/M5 e B dalla radice. Verificare P0–P3 distintamente; usare secondo enumeratore. Dettagli LO-02.
- Correggere predicati sconosciuti, tipi e arità, quantificazione, equivalenza non basata su stringhe; separare licensing semantico da tipizzazione; correggere mismatch fonte U01-S09. Non tentare di risolvere tutti i dieci concetti ora. Dettagli LO-03.
- GATE: se il verificatore non supera le fixture, non emettere certificati linguistici. Consegnare blocker e STOP se non risolto nello spike.

## WP2 — Profili e composizione
- Inventario dei dati disponibili: VOCABULARY_U01, Morph-it!, GF, NLTK, frame D02-C, fonti e concetti. Matrice campo → risorsa → copertura → lacuna → evidenza.
- Schema unico versionato e loader fail-closed. Importazione deterministica delle forme e delle letture. Profilazione esplicita dei frame mancanti solo se pertinenti. Nessuna lista manuale delle frasi di benchmark.
- Spike CCG su categorie direzionali con accordi, valenze, ambiguità e composizione semantica; confronto con Feature Grammar lessicalizzata/esistente e GF sul medesimo dominio. Se CCG non è adeguato, mantenere il modello degli oggetti e usare alternativa simbolica motivata. Non adottare una tecnologia per nome.
- Derivare FIRST/LAST, coppie in contesto, prefissi, vincoli non locali, obblighi. Verificare ogni derivazione con la medesima lettura; G1 PASS soltanto con analisi completa.
- Test indipendenti: cura nome/verbo/imperativo, persona/numero/genere incoerenti, articoli con aggettivo anteposto, valenze multiple, ordine invertito, input estraneo e punctuation, decomposizione di nell'acqua vs nell'xyz, token sconosciuto. Le letture non supportate restano UNKNOWN. Testare lemmi/ordini nuovi, non soltanto esempi storici.
- GATE: profili realmente usati per derivare decisioni; se si rimuove o altera una proprietà, cambia l'esito pertinente. Test di ablazione e mutazioni con etichette motivate indipendentemente dal verificatore. Confrontare copertura e costi, non un unico numero di accuratezza.

## WP3 — Linguaggio finito e ricerca inversa
- Definire dominio esatto, massima lunghezza sperimentale, tipi e operatori ammessi, policy formale, profilo punteggiatura e registro. Congelare hash prima di cercare il libro.
- Generare/compilare tutte le chiusure ammesse nel dominio o usare un algoritmo di membership esatto con prova di completezza. Nessuna whitelist manuale. Testare composizione S/V/A e famiglie alternative: indefiniti, intransitivi, avverbiali, inversioni, soggetto sottinteso, polisemia; non imporre tutti gli ordini per salvare un candidato.
- Calcolare proprietà necessarie. Con P3 cercare multinsiemi prima del layout. Baseline brute force e ricerca con pruning/CEGIS reale; usare SMT/CP-SAT solo se utile. Registrare tagli, witness, validità dei tagli, spazio esplorato. Verificare che un filtro non elimini soluzioni valide. Distinguere UNKNOWN da UNSAT_BOUNDED.
- Ricertificazione con enumeratore indipendente, tutte le prime chiusure, copertura, bound B, M0–M5, eventuali alternative semantiche. Verificare configurazioni positive astratte e negative, inclusi ID ripetuti. Per N piccolo enumerare ogni percorso fisico.
- GATE: A (matematica corretta) prima di B (nucleo linguistico P3); C soltanto con fonte autentica preservata. Non abbassare il minimo di 3 parole, né aggiungere correzioni invisibili o restrizioni al lettore. Non dichiarare B se si è ottenuto soltanto P0. Se nessun candidato funziona, mantenere ricerca finita e produrre migliori controesempi e diagnosi.

## WP4 — Risultato osservabile
- `MICRO_BOOK_K0.html` autonomo offline, derivato dagli stessi dati e hash della configurazione verificata. Modalità Lettore (libera scelta legale, nessun suggerimento) e Laboratorio (stato, interpretazioni, chiusure future, controesempi, profilo). Non disabilitare scelte DEAD; disabilitare solo riuso ID o mosse fisicamente illegali secondo profilo esplicito. Reset, esporta traccia, continua dopo CLOSED. Testare UI/motore in entrambe le direzioni, rivisite, terminali e M5. Non mostrare un candidato diverso dal certificato. Se non trovato nucleo, consegnare migliore candidato con status FAIL/PARTIAL.
- `REVIEW_K0_LO.html` e `.md`: fonti/interpretazioni, profili, derivazioni, tutte le superfici distinte del piccolo nucleo, percorsi fisici, G0–G3, M0–M5, prima chiusura, B, fallimenti e limiti. Separare test automatici, simulati e prove manuali reali (non dichiarare effettuate queste ultime se non eseguite).
- `CERTIFICATE_VERIFIER.py` ricalcola proprietà, non solo hash; test alterazione di claim e file. Certificato proposto, mai auto-LOCK.

## Deliverable minimi (nomi proposti; rispettare organizzazione esistente)
`LEXICAL_OBJECTS_SCHEMA.json`, `LEXEMES.jsonl`, `FORMS.jsonl`, `READINGS.jsonl`, `FRAMES.jsonl`, `SENSES.jsonl`, `RULES.jsonl`, `EVIDENCE_REGISTRY.jsonl`, `PROFILE_COVERAGE.md`, `PARSER_COMPARISON.jsonl`, `DERIVATION_TESTS.jsonl`, `CONCEPT_LIBRARY_K0.jsonl`, `SOURCE_TO_BOOK_REPORT.md`, `SEARCH_SPACE.json`, `SEARCH_ITERATIONS.jsonl`, `NECESSARY_CONDITIONS_REPORT.md`, `COUNTEREXAMPLES.jsonl`, `EXACT_VERIFICATION.json`, `INDEPENDENT_ENUMERATION.json`, `UNIVERSE_CERTIFICATE.json` (anche negativo o PARTIAL), `CERTIFICATE_VERIFIER.py`, `MICRO_BOOK_K0.html`, `REVIEW_K0_LO.html`, `REVIEW_K0_LO.md`, `RESOURCE_REPORT.md`, `ANTI_SHORTCUT_AUDIT.md`. Non creare file vuoti per soddisfare una checklist. Se un deliverable non applicabile, motivare e indicare stato.

## Benchmark e evidenze
- Separare historical regression, fixture astratte, grammatica in-domain, casi OOD, mutazioni, casi inediti lessicali/strutturali, confronto parser, corpus autentico. Nessuna falsa etichetta HELD_OUT per frasi già note. GPT supervisionerà con controesempi successivi.
- Confrontare tutte le formulazioni del piccolo batch, non solo le prime favorevoli. Misurare TP/TN/FP/FN/UNKNOWN/TIMEOUT con denominatori, copertura per famiglia, analisi complete e divergenti, numero profili/forme/letture, costi e riduzione dello spazio, conteggi fisici e distinti per superficie. La copertura morfologica non è sintattica. Non confondere capacità di rappresentare un concetto con sua raggiungibilità.
- Testare due processi indipendenti con output canonici completi; eventuali tempi non deterministici separati. Identici errori non sono PROPERTY_PASS. Cap reale di tempo e risorse, gestione UNKNOWN. Non chiamare limite di alberi un timeout. Documentare esecuzione REVIEW_FIXTURE e FULL_RESOURCE distintamente. No falsi claim di portabilità Windows se non testata.

## Guardrail e consegna
Massimo 399 righe fisiche per sorgente proprietario; moduli piccoli, percorsi human-friendly; nessuna scrittura esterna o cancellazione non autorizzata; no Git remote/push; dipendenze isolate e registrate; Windows portable e offline; niente cloud, Docker, nuovi costi, modelli neurali o LLM runtime, traduttori e nuova acquisizione letteraria. CPU/RAM/tempo controllati; se GPU usata per attività già autorizzate rispettare limite hardware vigente, ma questo laboratorio è CPU. No whitelist/blacklist di frasi come parser, né regole specifiche per test, né hardcoded PASS. I dati lessicali e le regole documentate sono ammessi. Nessun pruning non dimostrato.

Must review: unico ZIP autosufficiente con Evergreen aggiornati, baseline reale, diff unificato, manifest SHA256, sorgenti e fixture (inclusi moduli ereditati), dati, script/runner, benchmark e output completi, HTML e certificato. Versioni, licenze, hash e comandi di acquisizione per risorse esterne escluse. Smoke in directory temporanea interna estratta dallo ZIP, senza moduli proprietari dalla repo originale. Controllare integrità, output e significato dei test; distinguere EXECUTION_SUCCESS / PROPERTY_PASS / FAIL / UNKNOWN / NOT_TESTED. Non includere cache, venv, modelli o credenziali. Must review contiene solo ZIP corrente + README; storia protetta in Git/archivio, nessuna eliminazione di prove.

Aggiornare `CURRENT_STATUS`, checklist, `00_ANCORA_GPT`, `R00_ADDENDUM_RICERCA` e registro decisioni con riferimenti a questi file; non sovrascrivere il contratto o rinumerare R00–R10. Mantenere traccia di E01–E13, grammatiche sovrapposte, matrice multidimensionale, ancore/punti, P3 e M5. Non congelare R00. Non iniziare K1, U02, R01.

## Chiusura del mandato — In parole semplici
1. Dove siamo nella roadmap? 2. Il verificatore è corretto anche con rami avversi? 3. Quali proprietà provengono da risorse, quali sono nuove o ignote? 4. Gli oggetti governano realmente la composizione? 5. CCG o alternativa: perché, con confronto? 6. Quali compatibilità sono state derivate? 7. Quanto spazio è stato esplorato e ridotto senza errori? 8. Quali nuclei sono SAT/UNSAT_BOUNDED/UNKNOWN? 9. Quali tutte le sequenze del migliore nucleo? 10. M0–M5, B e controesempi? 11. Fonte preservata o fixture? 12. Livello A/B/C? 13. HTML riproduce il certificato? 14. La deviazione LO può terminare e tornare a K0? 15. Cosa resta per K1–K3 e R00?

STOP. Attendere supervisione GPT e approvazione autoriale ove richiesta. Nessun auto-avanzamento o auto-LOCK.
