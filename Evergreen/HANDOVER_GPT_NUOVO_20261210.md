# HANDOVER PER NUOVO GPT — Tracegen / L'Oracolo delle tracce
Data: 2026-12-10 (sera).  
Autore del dossier: Cursor (agente di coding).  
Scopo: aggiornare un GPT che ha esaurito il contesto, senza perdere la continuità scientifica e autoriale.

**Questo file non è Prompt 032.**  
**Non auto-approvare LOCK. Non aprire K1/U02/R01/R04. Non attivare Piano B.**

---

## 0. Come usare questo ZIP

1. Leggi **questo file per intero**.
2. Leggi `AGENTS.md`.
3. Leggi i contratti in `Evergreen/` elencati sotto (priorità alta).
4. Leggi `Evergreen/LMP/` (SPEC, SOURCES, FIELDS, RESEARCH_LEDGER, COVERAGE).
5. Consulta i JSON di risultato in `p3c/results/` (preflight, discovery, LMP).
6. Solo dopo: dialoga con l’autore / Cursor ripartendo dalla **Sezione 8** (accordo scientifico aperto).

Se ti manca un file grande (Morph-it sqlite, GF RGL completa): resta in repo locale; qui ci sono path, SHA dove noti, e istruzioni.

---

## 1. Cos’è Tracegen — mission

Tracegen è uno **strumento interno** (non prodotto commerciale da vendere come SaaS) per progettare e verificare matematicamente/linguisticamente il libro:

### L’ORACOLO DELLE TRACCE
- Libro tascabile, **100–200 pagine** dense, **differenti**, miste.
- Target primario di densità: circa **60 parole/pagina** (100×60).
- Esperienza: il lettore costruisce una “traccia” scegliendo parole sulle pagine.
- Strategia di ricerca primaria: **P3C Compatible Choice** (scelta compatibile).
- **P3 universale = sospeso.** **Piano B = non attivato.**
- Runtime: **nessun LLM**, Windows portable, locale.
- GUI: desktop scura (`Avvia_Tracegen.vbs`), Book Studio = **un solo libro corrente**.

### Requisito autoriale inderogabile (all-start)
> Ogni parola stampata deve poter iniziare un pensiero significativo.  
> Idealmente molti pensieri distinti.  
> Ogni prefisso compatibile non concluso deve trovare prosecuzione (contratto P3C rigoroso sulle pagine / continuazioni).

Questo **non è un ideale opzionale**: l’autore e GPT supervisore lo hanno ribadito nel dialogo. Non si rilassa senza mandato autoriale.

La densità 100×60 resta target; è accettabile **dimostrare prima 100×40** se non si altera all-start/policy.

I pensieri “certificati” restano distinti da frasi solo grammaticali: GF/policy possono generare candidati; **approvazione editoriale umana** resta separata; GPT/Cursor possono aiutare offline, non nel runtime.

---

## 2. Roadmap e stato

- Roadmap principale: **R00–R10** (invariata).
- Siamo in **R00 PARTIAL** / U01 ricerca.
- **LMP** (Lexical Mathematical Profiling) = approfondimento interno di R00, **non** nuova fase.
- Non dichiarare conclusa R00. Non aprire fasi successive senza supervisione.

Documenti ancora / contratti chiave:
- `Evergreen/CONTRATTO_PRODOTTO.md`
- `Evergreen/P3C_COMPATIBLE_CHOICE_CONTRACT.md`
- `Evergreen/ALL_START_REQUIREMENT.md`
- `Evergreen/SINGLE_ACTIVE_BOOK.md`
- `Evergreen/MATHEMATICAL_PREFLIGHT.md`
- `Evergreen/LEXICAL_MATHEMATICAL_PROFILES.md`
- `Evergreen/INTEGRAL_PROFILING_CONTRACT.md`
- `Evergreen/PRODUCT_TARGET_BOOK_SCALE.md`
- `Evergreen/LMP/LMP_SPEC.md` (+ FIELDS, SOURCES)
- `AGENTS.md` (regole obbligatorie + protocollo ricerca scientifica permanente)

---

## 3. Cronologia recente (cosa è successo)

### Prompt 029
- Espansione editoriale: ~100 pensieri, 88 formulazioni attive, 319 forme, 33 inizi.
- Pilota originale GPT importato e verificato (200×10).
- Problema onesto: all-start + copertura piena **INFEASIBLE** sul catalogo editoriale (witness tipico: forme obbligatorie non-inizio, es. catene verso `custodisce`).
- M_EXACT (hitting set senza all-start) ≈ 267.

### Prompt 030
- Finestre / copertura sperimentale (P3C_WINDOW): prove 100×60 W4/W5 passate come esperimento.
- **Non adottato** come contratto prodotto.

### Prompt 030 REV.B + addendum profilazione
- Laboratorio `lexmath/`: preflight `all_start_core` → **0 superstiti** sul 029 (match GPT).
- Book Studio: **un solo libro CURRENT** (non certificato); storici in archive/Git.
- Profilazione integrale candidati; discovery CP-SAT onesta (INFEASIBLE se nucleo vuoto).
- Motore bidirezionale ancora debole (template, non frasi vere).

### Prompt 031 LMP
- Import specifica in `Evergreen/LMP/` (173 campi, fonti).
- Gate G1 DONE; G2–G5 PARTIAL; G6 BLOCKED.
- 1011 candidate con scheda strutturale; ~8074 OBSERVED vs ~166829 UNKNOWN (griglia 173×N, non acquisizioni complete).
- Critica successiva (dialogo): inventory theater; unifier/morph_map bug; GF solo probe.

### Dialogo scientifico Cursor ↔ GPT (dopo 031) — **contesto da cui ripartire**
Non era un mandato di codice. Era un confronto sulla strategia.

**Cursor ha detto (sintesi):**
- Prodotto fattibile in linea di principio; blocco attuale = **catalogo + vincoli**, non “italiano impossibile”.
- LMP massimalista sproporzionato rispetto al collo di bottiglia.
- Bidirectional ≠ generatore; discovery resta sulle 88 frasi 029.
- Bug confermati: unifier lascia passare NOUN con `require_mood=Imp` se mood=None; morph_map perde plurale/condizionale/agg.
- Proposta: micro-esperimento dimensionato + generatore tipato (GF) + selezione congiunta formulazioni×pagine.

**GPT ha risposto (sintesi del secondo scambio):**
- Assume responsabilità sulla spinta LMP senza criteri di arresto.
- **All-start non negoziabile** senza autore.
- Preferisce 100×40 vero a 100×60 con contratto alterato; target resta 100×60.
- Contesta il go/no-go Cursor (P=50,d=40,r=10 con solo 200 frasi): coi bound serve F≫200.
- Propone r **non uniforme**, Pareto ripetizioni/densità/varietà.
- Propone proprietà: ogni pagina deve indurre un **nucleo all-start locale** (necessario, non sufficiente).
- Chiede sintesi congiunta reale (y_t, u_w, x_pw, z_sw), column generation, unicità senza spegnere a P>8.
- Vuole GF+T-PAS collegati; LMP **non abbandonato** ma classificato A–E e misurato per capacità generativa.

**Cursor ha ribattuto e proposto accordo (ultimo messaggio di Cursor prima di questo handover):**
1. All-start resta.
2. LMP resta ma metriche = capacità generativa, non caselle piene.
3. Prossimo gate = micro-esperimento dimensionato (es. P=12,d=12,r=6) prima di 100×d.
4. Generatore = GF/frame, non template POS.
5. r uniforme non sacro; Pareto sì, con tetto editoriale.
6. Nessun LOCK; nessun Prompt 032 finché non c’è accordo.

**Calcoli concordati (bound necessari, non sufficienti), m=3, K=1:**
- 100×60, r=25 → D≥240; b=4; F≥3840
- 100×60, K=2 → b=8; F≥15360
- 50×40, r=10 → D≥200; b=5; F≥5000
- Micro esempio: P=12,d=12,r=6 → D≥24; b=2; F≥96

---

## 4. Problemi aperti (onesti)

1. **Catalogo editoriale 029:** nucleo all-start = 0 → niente sintesi pagine all-start sul solo 029.
2. **Discovery** non seleziona il miglior sottoinsieme di formulazioni; se il nucleo non è vuoto tiene tutto.
3. **Generatore linguistico assente:** bidirectional produce schemi `IMP+ADV/N`, non formulazioni complete validate.
4. **Unifier/morph_map immaturi** (bug dimostrati).
5. **GF RGL presente ma non sfruttata** come motore di generazioni significative per l’Oracolo.
6. **LMP:** molte risorse solo “STUDIED” via classificatore; RESEARCH_LEDGER magro; T-PAS/CompL-it/UD spesso bloccati da licenza/accesso.
7. **Book Studio CURRENT** mostra un libro non certificato (attesa all-start); non promuovere silenziosamente.

---

## 5. Risorse che ABBIAMO (usa e verifica)

| Risorsa | Dove | Stato reale |
|---|---|---|
| Morph-it! 048 | `Esperimenti/r00_u01_k0_lo/p3c/data/morphit_048.sqlite` (~405399 forme) | ENGINE_CONNECTED |
| LexDB Tracegen | `Esperimenti/r00_u01_k0_lo/lexobj/data/` | ENGINE_CONNECTED (piccolo) |
| GF exe | `Esperimenti/r00_lingua/gf/core/gf.exe` | presente |
| GF RGL | `Esperimenti/r00_lingua/gf/rgl/gf-rgl-20260403/` | acquisita |
| PGF D02 | `Esperimenti/r00_d02_grammatica/gf/TracegenGram.pgf` | probe/test; ≠ RGL completa come motore libro |
| OR-Tools CP-SAT | venv `.venv_tracegen` | usato in discovery/exact cover |
| Patrimonio editoriale 029 | `p3c/thoughts/THOUGHTS_EDITORIAL_029.jsonl`, `FORMULATIONS_EDITORIAL_029.jsonl` | 88 formulazioni attive tipiche |
| Pilota originale | `p3c/pilot/original/...` + bundle | 200×10 PASS storico |
| Lab lexmath | `Esperimenti/r00_u01_k0_lo/lexmath/` | preflight, profiles, discovery |
| Lab LMP | `Esperimenti/r00_u01_k0_lo/lmp/` | G1 audit, fields, unifier, capacity F |
| GUI | `app/` + `Avvia_Tracegen.vbs` | desktop scura |
| Book Studio | `book_studio/catalog_index.json` → solo CURRENT | policy SINGLE_ACTIVE_BOOK |
| Spec LMP | `Evergreen/LMP/*` | permanente |

Registro risorse machine-readable: `Evergreen/LMP/LMP_RESOURCE_REGISTRY.jsonl`.

---

## 6. Risorse che VORREMMO / da studiare (non ancora integrate davvero)

Invita il nuovo GPT a **documentarsi** (pubblicazioni + licenze + formato dati), senza scaricare illegalmente e senza promuovere NC in pipeline commerciale:

- **T-PAS** (pattern verbali + tipi semantici) — alta priorità scientifica per generare, attenzione NC/accesso  
  https://tpas.unipv.it/ · paper LREC
- **LexIt** — preferenze distribuzionali
- **GF RGL italiana** — usarla davvero (synopsis/paradigms), non solo `--version`
- **Wiktextract / Wikizionario IT** — definizioni/POS (licenza attribuzione)
- **UniMorph IT**, Flex It
- **CoLFIS**, **wordfreq** — frequenze (ranking, non grammaticalità)
- **CompL-it / ItalWordNet / MultiWordNet / PAROLE-SIMPLE-CLIPS** — diritti da verificare (spesso NC)
- **UD Italiano** — treebank; molte release NC (ISDT/VIT)
- **Psicolinguistica** (ItAoA, LEXVAR, CONcreTEXT, Sensorimotor, ELIta, IconicITA) — editoriale/ranking
- **Benchmark** AcCompl-it, BLiMP-IT
- **Formalismi** OntoLex, PROV-O, HPSG/DELPH-IN, FCA — metodo
- Matematica: CP-SAT congiunto, column generation, automi, ipergrafi, Pareto ripetizioni

Elenco canonico: `Evergreen/LMP/LMP_SOURCES.md`.

Protocollo obbligatorio: ogni ricerca va in `Evergreen/LMP/RESEARCH_LEDGER.md` + `.jsonl`.

---

## 7. Dove sta il codice critico

- Preflight all-start: `lexmath/all_start_core.py`
- Catalogo frasi usate dalla discovery: `lexmath/catalog_load.py` → **solo editorial 029** se non passato altrimenti
- Discovery: `lexmath/discovery_cpsat.py` (unicità pagine naive solo se P≤8)
- Bidirectional (template): `lexmath/bidirectional.py`
- Unifier bug-prone: `lmp/unifier.py`, `lmp/morph_map.py`
- Limite F: `lmp/capacity_lmp.py`
- Policy: `p3c/policy_engine_028.py` (+ 029)
- GUI vocabolario/verifica: `app/views/vocab_view.py`, `verify_view.py`, `sections.py`

---

## 8. Accordo scientifico APERTO (aggancio conversazione)

Stato del dialogo al momento dell’handover: **quasi accordo, in attesa di conferma GPT/autore** su:

1. Gate micro dimensionato prima di 100×d  
2. Generatore tipato (GF/frame) al posto dei template  
3. LMP classificato A–E, misurato in formulazioni/inizi guadagnati  
4. Frequenze non necessariamente uniformi; Pareto + tetto editoriale  
5. Nucleo all-start **locale** come filtro pagine (necessario ≠ sufficiente)  
6. Sintesi congiunta y/u/x/z (+ decomposizione / column generation)  
7. Nessun Prompt 032 finché l’accordo non è chiuso

### Domande ancora aperte a GPT/autore
- Autorizzi il micro-gate (P≈12) come ufficiale?  
- Priorità T-PAS acquisizione vs Morph-it+GF solo?  
- Ottimizzare `min max_freq` con d=60, o fissare `r_max` (es. 25)?  
- Candidati GF possono entrare in patrimonio ricerca non certificato prima dell’umano?  
- Se micro-gate fallisce due volte: chiedere ammorbidimento all-start o abbassare densità?

---

## 9. Cosa NON fare

- Non dichiarare LOCK / LMP completo / libro certificato.  
- Non rilassare all-start senza autore.  
- Non adottare P3C_WINDOW come contratto.  
- Non riempire UNKNOWN fingendo integrazione.  
- Non scrivere migliaia di frasi “per fare numero F”.  
- Non ripartire da zero cancellando lexmath/LMP utili.  
- Non aprire K1/U02/R01/R04.

---

## 10. Messaggio diretto al nuovo GPT

Sei il supervisore scientifico che riprende il filo.

1. **Documentati** su Morph-it, GF RGL italiana, CP-SAT, T-PAS, bound all-start, e sui file Evergreen/LMP.  
2. **Non** rilanciare un mega-mandato inventory.  
3. **Aggancia** il dialogo dalla Sezione 8: conferma o contesta l’accordo, rispondi alle domande aperte, poi — solo con mandato autore — definisci Prompt 032 come esperimento matematico preciso.  
4. Se contesti Cursor o il GPT precedente, fallo con **TEOREMA / EVIDENZA / IPOTESI / PROPOSTA / LIMITE**.  
5. L’obiettivo non è un report ottimistico: è la **verità tecnica** verso un Oracolo davvero all-start.

### Testo di aggancio (incolla come primo messaggio operativo)

> Riprendo da Cursor dopo esaurimento contesto del GPT precedente. Ho letto `Evergreen/HANDOVER_GPT_NUOVO_20261210.md`.  
> Stato: R00 PARTIAL / LMP G1–G5 partial / G6 blocked / nucleo all-start 029 = 0 / nessun LOCK / Prompt 032 non autorizzato.  
> Accordo proposto da Cursor (Sezione 8): all-start fermo; LMP classificabile A–E e misurato in capacità generativa; micro-gate P≈12 prima di 100×d; generatore tipato GF/frame; r non necessariamente uniforme; nucleo all-start locale necessario≠sufficiente; sintesi congiunta y/u/x/z.  
> Confermo o contesto punto per punto. Rispondo alle domande aperte. Solo dopo, se l’autore autorizza, formulo Prompt 032 come esperimento matematico preciso (non come inventory theater).

Baseline Git locale nota: `baseline-pre-k0-031` (e precedenti 029/030/030revb).

Must review tecnico LMP più recente (prima di questo handover):  
`MustReview_R00_20261210_2303_K0.zip`.  
Questo pacchetto `HANDOVER_*` è **temporaneo di contesto**, non sostituisce la consegna di implementazione.

---

## In parole semplici (per l’autore)

Questo ZIP racconta al nuovo GPT cos’è Tracegen, dove siamo bloccati (le frasi belle di oggi non reggono la regola “ogni parola può iniziare”), cosa abbiamo già in casa (dizionario Morph-it, GF, solutore, GUI), cosa manca, e a che punto era la discussione strategica con l’altro GPT. Così non riparte da zero e non inventa un altro ciclo a caso.
