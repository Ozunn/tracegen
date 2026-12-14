# 11 — Checklist avanzamento fasi (rete → libro ~100×300)

**Uso:** aggiornare a ogni chiusura di blocco (studio o codice).  
Stati: `TODO` · `IN_STUDIO` · `STOP_DECISIONALE` · `IN_CORSO` · `FATTO` · `BLOCCATO`.

Metodologia: [`Evergreen/METODOLOGIA_FASE_PER_FASE.md`](../../Evergreen/METODOLOGIA_FASE_PER_FASE.md)  
Densità: [`Evergreen/PRODUCT_TARGET_BOOK_SCALE.md`](../../Evergreen/PRODUCT_TARGET_BOOK_SCALE.md) v1.1 (~300)  
Cascata rastrello: [`Evergreen/RASTRELLO_CASCADE_CONTRACT.md`](../../Evergreen/RASTRELLO_CASCADE_CONTRACT.md)  
**Opzione B (unificazione Spezza/Mix):** [`13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md`](13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md) — ricerca conclusa.  
**Audit UNKNOWN + wiring:** [`14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md`](14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md) — **prove:** schede ≠ motore Mix.

Ultimo aggiornamento: **2026-12-14** (P001 in libreria; corpo a misura di 300; zoom come pagina stampata, fino al 400%).

---

## Panoramica

| # | Fase | Stato | Note / evidenza |
|---|---|---|---|
| 0 | Consapevolezza + densità/metodo/STOP | **FATTO** | Evergreen + AGENTS 11c–11f |
| 1 | Setaccio / Rastrello + **cascata viste** | **FATTO**+ | `morph_truncated` v2.5.3 (VER+sonoranti); `morph_adj_esco`+sup ON |
| 2 | Nucleo porte LMP | **FATTO** | `LMP_DOORS_CORE.json` + GUI tab Porte |
| 2b | G2 fonti oltre Morph | **FATTO*** | T-PAS completo OK; CompL GitHub OK; LexIt → proxy UD; *glosse CompL euristiche |
| 3 | Schede LMP + UI tab | **FATTO** | canvas: elenco restanti sx + scheda dx; fonti G2 |
| 3b | BL = scorciatoia filtri attivi | **RIMANDATO_FINE** | decisione autore: dopo fasi importanti; non blocca rete |
| 3c | Vetrina: fill+fonti (ogni buco) | **FATTO*** | *residui UNKNOWN solo order (+modifier ADJ); note `sources_exhausted_*`; LexIt no dump |
| 3d | Audit wiring schede↔Mix | **FATTO** | addendum 14: Mix non legge porte (ok: viene **dopo** vetrina) |
| 4 | Cascata Spezza/Mix (rete porte / opz. B) | **FATTO*** | B-lite strati 0–3; *GF PGF (strato 4) opzionale |
| 5 | Qualità (temi/senso) | **FATTO*** | coda meccanica in `run_quality` + GUI; *artistico = solo S0–S3 umano |
| 6 | Prova pipeline → 100×~300 | **FATTO*** | ladder onesta; max dimostrato **8×2**; *100×300 NON dimostrato (pool Spezza) |
| 7 | Più sorgenti se 6 incoraggia | **IN_CORSO*** | Libreria differita. P001 misurato, non promuove |
| 8 | Preflight / matrice / CP-SAT | **TODO** | |

## P001 — corpus chiuso (misura, non chiusura del libro)

39. [x] 1000 frasi P001 nell'elenco unico della libreria, origine `P001`, insieme alle 951 già presenti. Prova: `test_pack_console` e ingest sulla libreria viva.
40. [x] I 40 blocchi sono chiusi uno per uno. Fusi, il lettore può comporre frasi che non sono nel corpus. Il gruppo senza estranee copre 25 frasi.
41. [x] Mix legge la porta della categoria (`morphology.upos`): alterarla fa uscire la parola. La frase estranea resta grammaticalmente possibile. Non è un filtro invisibile.
42. [ ] Libro da 100 pagine per circa 300 forme: non dimostrato. Dopo i filtri la pagina più piena ha 54 parole. Senza filtri il massimo del pack era 90. Serve una decisione dell'autore prima di P002.
43. [x] Corpo a misura di circa 300 parole, e zoom che ingrandisce il foglio già composto (50%–400%) senza spostare le parole. Prova: stesse posizioni a 100%, 300% e 400%; scala visiva 1 e 3; 54 parole dentro il foglio.

### Aperto (decisione autore, non un buco di codice)
- Tenere i blocchi separati con un segno visibile sul foglio, oppure accettare che il libro libero produca frasi fuori corpus, oppure cambiare il target. Non è stato scelto nulla al posto dell'autore.

## Panoramica — nota P001

P001 è una fonte della libreria, non un secondo programma. Non certifica e non tocca CURRENT. 516 frasi restano nascoste dalla lista nera già presente.

---

## Fase 1 — Rastrello (chiusura cascata)

### Chiuso
1. [x] Manifesto v2 + `RASTRELLO_FILTERS.json` albero + checkbox  
2. [x] Motori Morph/categorie/INT/trattini/oscenità/valutativi/impr≠impf  
2b. [x] GUI albero + ricerca con suggerimenti + lettere A–Z  
2c. [x] Default: oscenità ON; vezz/disp ON; imperativo ON; imperfetto ON; gerundio/cong/cond OFF  
2d. [x] **Forme tronche / incomplete** (`morph_truncated`): v2.5.3 VER consonante + DET/ADV/ADJ orfani; niente falsi *film*; +*consumeron*; test PASS  
2e. [x] **Aggettivi -esco / superlativi**: `morph_adj_esco` + `morph_adj_superlative` ON (*andreotteschi* / *andreotteschissima*)  
2f. [x] **Bug strutturali**: `forms_for_category` NPR=0 (senza tag) + LIMIT cieco; lettere isolate non funzionali → symbols; +2704 NPR; test structural PASS; GUI: `B` non in restanti

3. [x] Contratto cascata black/white documentato  
4. [x] Layout Rastrello a tutta area + contatori forme/BL/frasi/alias  
5. [x] Vocabolario: default solo restanti; flag «Escluse in grigio»  
6. [x] Anteprima impatto + conferma prima di applicare  
7. [x] Alias: sospensione `SOSPESO_BLACK` / DERIVATA + vista nascosti  
8. [x] Libreria: nascondi frasi con black; notifica N; passport frase  
9. [x] Prove unitarie: `test_rastrello` + `test_rastrello_cascade` + `test_rastrello_tree_v2`  
10. [x] Collaudo GUI autore (§24): Vocabolario / Rastrello async+barra+albero+anteprima / Libreria / Alias — **dichiarato OK 2026-12-12**

---

## Fase 3 — Schede LMP + UI

### Chiuso (evidenza)
1. [x] `lmp_profile_card.profile_from_tags` / `profile_form`: Morph **OBSERVED**, sintassi/semantica **UNKNOWN** onesto  
2. [x] Scheda da `LMP_DOORS_CORE` (ANAGRAFE + porte hard/deferred), non inventata  
3. [x] Hover/dettaglio elenco: `lmp_doors` + `meaning_it`  
4. [x] Tab **Schede LMP** (`VocabProfilesPanel`) + bottone «Scheda LMP» dall’elenco  
4b. [x] Canvas: stessa lista Vocabolario ma **solo restanti**; click → anteprima scheda a destra  
5. [x] Bridge `profileLmpForm` → `bridge_ops.profile_lmp_form`  
6. [x] Prove: `test_lmp_profile_fase3` **4 PASS** (2026-12-12)  
7. [x] Stile LexO/VocBench: una scheda, porte leggibili; niente LLM  

### Non in questa fase (corretto altrove)
- Giudizio artistico / temi → Qualità (fase 5)  
- Rete porte in Spezza/Mix → fase 4 (addendum B)  
- 173 campi tutti VALIDATED → gate G2–G4 LMP, non day-1  
- BL come scorciatoia filtri attivi → **fine checklist** (3b RIMANDATO_FINE)  

### Log decisione BL (2026-12-12)
Autore: la BL **deve** mostrare i tipi blacklistati / filtri attivi come scorciatoia del Rastrello, ma è **opzionale** e va fatta **alla fine di tutto**. Ora contano le cose importanti (rete Spezza/Mix).

---

## Fase 3c — Riduzione UNKNOWN (priorità corrente)

### Cause certe (audit `cane`)
- Anagrafe (`language`, `form_id`, `lexeme_ids`, …) lasciata UNKNOWN pur essendo letterale  
- Porte **verbali** su nomi lasciate UNKNOWN invece di **NOT_APPLICABLE**  
- Porte **DOOR_DEFERRED** contate come UNKNOWN (buco falso)  
- Enrich incompleto: UniMorph/T-PAS non propagati su porte morphology/sintassi derivate  

### Fatto codice (evidenza test)
1. [x] `lmp_sheet_polish.py` — anagrafe + N/A per UPOS + stato DEFERRED  
2. [x] `lmp_enrich_derive.py` — tratti UniMorph + transitività/valenza da T-PAS  
3. [x] `morph_map` ADJ gender/number/degree  
4. [x] GUI contatori: noti / N/A / differite / UNKNOWN  
5. [x] Test: `test_lmp_profile_fase3` + `test_lmp_enrich_g2` **8 PASS**  
6. [x] Misura `cane`: UNKNOWN ~53 → **9** (resto = gap onesti senza fonte)  

### Residui UNKNOWN onesti (EXHAUSTED 2026-12-12)
1. [x] Flex It + morph-it-ud + UD aux/noun + allomorfi Morph — **cablati** (test 15 PASS)  
2. [x] `order_constraints` — **EXHAUSTED** (LexIt web-only; ledger 048)  
3. [x] `modifier_slots` ADJ — **EXHAUSTED** (stesso)  
4. [x] Fix GUI collaudo: lista clitici, pagine Schede, hover porte, prefs sidecar, guide Impostazioni+DEFERRED  
5. [x] Collaudo autore Schede (*cane*/*blu*/*cercare*): OK 2026-12-12 (pochi UNKNOWN; sbavatura tronchi → fix mirror)  

Misura runtime: *cane* UNKNOWN=1; *blu*=2; verbi campione UNKNOWN=1 (solo order + nota).

---

## Fase 4 — Spezza/Mix (**FATTO***)

Riferimento: [`13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md`](13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md) · ledger 056–059.

### Decisione autore (2026-12-12)
KEEP `lmp_attach`; collaudo OK; Procedi; lista = solo restanti rastrello.

### Fatto (evidenza)
1. [x] Mirror registry→blacklist + `active_form_keys` in list/stats/Spezza/Mix (`cercar` nascosto)  
2. [x] `lmp_attach` + `lmp_doors_morph` + chip Spezza  
3. [x] `lmp_unifier` Studio + pool Mix `token_fits_role`  
4. [x] Test mirror + attach + unifier PASS  
5. [x] Valenza T-PAS obblighi/gate (`lmp_valence` + chip Spezza + FeasibilityPanel)  
6. [x] Unificazione **percorso** famiglia (`compose_path` + `path_unification_gate`; test_lmp_path_fase4 PASS)  
7. [x] GUI Mix: riga «Percorso LMP» nel pannello fattibilità  

### Fuori pacchetto ora (oggettivamente altrove)
- GF PGF costruzioni certificate = strato 4 **opzionale** (addendum 13)  
- Gate temi/senso = **fase 5 Qualità** (non Mix)

---

## Fase 5 — Qualità coda (**FATTO***)

Riferimento: [`06_Testa_coda_semantica.md`](06_Testa_coda_semantica.md) · ledger 060.

### Decisione autore (2026-12-12)
Entrambe le fasi 5 e 6 in ordine roadmap; niente salti; implementazioni usate; no bug.

### Fatto (evidenza)
1. [x] `quality_coda_audit`: leak blacklist, compose_path su set stampati, densità prodotto, alert soft freq  
2. [x] `run_quality` espone `coda` / `coda_ok` / `quality_gate` / `product_density` (usato, non dead)  
3. [x] GUI Qualità: Panoramica + Percorsi + Diagnostica JSON con coda  
4. [x] Annotazioni S0–S3 restano umane; `CERTIFIED_BOOK=false`; nessun LLM  
5. [x] Test `test_quality_coda_fase5` (+ annotazioni list) PASS  
6. [x] Empirico snapshot `snap_20261211_171303_5e4e3a`: path 2/2 OK; leak `custodisci` (snapshot stale vs BL); densità max/set=8 gap=292  
7. [x] Follow-up explore: `surface_policy` (screening+temi = alert); GUI annotazioni S0–S3 in Pensieri (`QualityAnnotPanel`); list/export/import via `pipelineOp`  

### Fuori pacchetto (corretto altrove)
- Giudizio «bello / pubblicabile» = solo autore (annotazioni in GUI)  
- 100×300 = fase 6 / patrimonio, non «perdonato» da Qualità  
- PASS semantico automatico = **vietato** (solo alert)  

---

## Fase 6 — Prova densità (**FATTO*** — massimo onesto)

### Fatto (evidenza)
1. [x] `product_density_ladder.ladder_probe` scale 8×2 → 104×300 (n_pages multipli di 8)  
2. [x] Collegato in coda Qualità (`density_ladder` in report GUI)  
3. [x] Test `test_density_ladder_fase6` **3 PASS**  
4. [x] Empirico pool Spezza attuale: VERB=11 ADV=5 ADJ=10 NOUN=7 → **solo micro_8×2 FEASIBLE**; first block `small_16x4` = `insufficient_distinct_forms`  
5. [x] `claims_100x300=false`; `demonstrated=false` — target Evergreen **non** abbassato  
6. [x] Follow-up mappa densità: GUI Mix **Forme/simbolo** `to: 80→300` (allineato a `mix["density"]` = forme/pagina-simbolo); nota A/B→104  
7. [x] Fix radice: `build_book` con **max_occ globale** tra famiglie A/B (prima feasibility verde, build FAIL su doppioni); ladder verifica anche `build_ok`  

### Ostacolo certo (non ipotesi)
Patrimonio token Spezza/Mix insufficiente per densità>2 a scale maggiori. 8×2 ora **build+audit OK** sul pool attuale; 100×300 resta non dimostrato.  
Slider GUI arriva a 300; oltre 8×2 il blocco resta il pool.

---

## Log decisioni autore

| Data | Fase | Domanda | Scelta | Dove |
|---|---|---|---|---|
| 2026-12-12 | 1 | Trattini | Esclusi | chat |
| 2026-12-12 | 1 | Rastrello manifesto+checkbox | Sì | RASTRELLO_MANIFESTO |
| 2026-12-12 | 1 | Black = non usare + non vedere (default tutte le finestre) | **Sì** | RASTRELLO_CASCADE_CONTRACT |
| 2026-12-12 | 1 | White operativa = non-black = deve usare | **Sì** | stesso |
| 2026-12-12 | 1 | Alias con forma black | Sospendi tutti (B1) | chat |
| 2026-12-12 | 1 | Libreria | Nascondi + notifica N + passport / ripristino forma | chat |
| 2026-12-12 | 1 | Fase 3 | Dopo chiusura cascata rastrello | chat |
| 2026-12-12 | 1 | Albero filtri + cerca + A–Z | Sì | chat |
| 2026-12-12 | 1 | Default oscenità / tempi P-P-F / imperativo / vezz-disp | Sì | chat |
| 2026-12-12 | 1 | Collaudo GUI cascata | **OK** → apri fase 3 | chat |
| 2026-12-12 | 3 | Schede LMP day-1 Morph + UNKNOWN onesto | **Sì** (LexO-like) | chat / RESEARCH_LEDGER 045 |
| 2026-12-12 | G2 | Usare tutte le fonti (anche NC) per rete libro interna | **Sì** | AUTHOR_USE_MANDATE_20261212 |
| 2026-12-12 | 3 | Schede = lista restanti + anteprima dx | **Sì** | chat |
| 2026-12-12 | 3b | BL scorciatoia filtri attivi | **Fine di tutto** | chat |
| 2026-12-12 | B | Studio unificazione Spezza/Mix | Addendum 13; B-lite; **prima UNKNOWN** | chat / 13_ADDENDUM |
| 2026-12-12 | 1 | Escludere forme «non finite» tipo abbondan | **Sì** — filtro tronchi ON | chat / morph_truncated |
| 2026-12-12 | 3d | Porte scheda usate da Mix? | **NO** (prove codice) — serve fase 4 | chat / 14_ADDENDUM |
| 2026-12-12 | 5+6 | Entrambe in ordine roadmap? | **Sì** — no salti; usate+testate | chat |
| 2026-12-12 | Lib | Svuota frasi vecchie dal PC | **Sì** (frasi/alias/token; vocab OK) | chat |
| 2026-12-12 | Lib | Pilastri Tagore+Gibran+Laozi | **Tutte**; Gibran IT gap → Oracolo author_owned | chat |
| 2026-12-12 | Lib | Togli Bilara | **Sì** — fuori catalogo produttivo | chat |
| 2026-12-12 | Lib | Vista = principalmente ammesse | **Sì** (+ blacklist) | chat |

---

## Fase 7 — REV.3 Implementazione (GO)

### Fatto (evidenza)
1. [x] sanify_service/session in app (2026 protetto; join token; PROPOSE)
2. [x] Empirico calib 76/85 exact; split 19/24 (vs PREP.2 63/85 e 6/24)
3. [x] LibraryFase7Panel in Libreria (analizza/sessione/revisione/P000 + Approva/Applica)
4. [x] library_review misura→approva→applica; Lock≠REJECTED eleggibile
5. [x] Pilastri P000 staging + report; entry sanify_external_entry.py
6. [x] Hang avvio: causa `text_hits` ricostruiva 165k blacklist a ogni frase; cache + warm thread; vista ~41 ms a caldo
7. [x] GUI collaudo: `f7_ui_poll` + shot pack; 02 PROPOSE_REPAIR+proposta; 07 misura; 12 import 100; Approva/Applica revisione
8. [x] Audit avversariale locale (`test_fase7_adversarial`) + entry esterni sanify/review + replay ZIP
9. [x] Foto 01–14 **distinte** (no byte-gemelle) in `studio/out/screens_fase7_rev3/` + dentro ZIP evidence
10. [x] **REV.3b:** niente `demo_*`; se manca SOSPENDI/RECUPERA si mostrano stati reali (CORREGGI/VERIFICA)
11. [x] Hang avvio (2° radice): VocabProfiles/Rastrello/Doors non caricano Morph a boot se tab nascosta; stazioni lazy su `bridge.station`
12. [x] Must Review v2 (pre-REV.3b): ZIP `…20261213_002137…` archiviato
13. [x] **REV.3b** Theme scuro pannello F7; misura `limit=0` → GUI `n=792/lib=792 demo=False`
14. [x] Sanità meccanica ≠ pertinenza messaggio; punct_guard; Lock/diritti in `apply_review`
15. [x] 14 PNG hash-distinte (reshot 2026-12-14); replay + `morphit_min.sqlite`
16. [x] Must Review ufficiale: `MustReview_FASE7_REV3_LibSanify_20261214_114813_HANDOVER.zip` SHA256 `AC534B1160B85B76CFDFCE45808EF4CDB7D22C47FF7A651955661B0AF9027C1F`; replay OK (14 shot + lexicon + project_min)
17. [x] AGENTS 0a–0g + PROTOCOLLO §10 aggiornati (addendum supervisione GPT 2026-12-14)
18. [x] Libreria GUI a schede: Elenco / Sorgenti / Fase 7 / Blacklist frasi (Theme scuro)
19. [x] Blacklist **frasi** separata dal rastrello (forme): `phrase_blacklist.py` + hide in cascata
20. [x] Purge nonsense hard-remove: 7 frasi (incl. «V ì tao.»); log `phrase_blacklist_removed.jsonl`; test 4 PASS
21. [x] OCR riparabile («ri cordanza») lasciato come KEEP_FIX (non cancellato)
22. [x] UX: anteprima Frasi via `page.current` + Flickable (fix ScrollView width=0)
23. [x] Ordine schede: Sorgenti → Frasi → Pulizia → Blacklist; TabBar Theme scuro
24. [x] Sorgenti: carte colorate + Importa/Vedi/Cartella/Togli + conteggio `in_library`
25. [x] Pulizia (ex Fase 7): 3 blocchi (prova frase / revisione / pilastri)
26. [x] Blacklist frasi: liste su `Theme.surface` (niente bianco su testo chiaro)
27. [x] Hang/lentezza: `list_phrases_view` cold~850ms → cache warm **0ms**; niente copia set(165k)
28. [x] Timer Pulizia solo se scheda visibile; refresh per-scheda; debounce cerca 280ms
29. [x] Warm thread: black_keys + list_phrases_view active all'avvio
30. [x] Follow-up [Profile bridge](b3566766-c4aa-4669-94ab-3d2059fff36e): QA scan senza `save_project` (~67ms); `black_keys` non si invalida per mtime
31. [x] Follow-up [Investigate Library GUI hang](ff42094d-ee4f-43ff-a4fe-fbbfcf75445d): `saveUiPrefs` senza `dataChanged` (spezza ciclo persist→refresh)
32. [x] Anteprima Frasi: binding su `selected`+`rows` (non solo `var current`); icone lock/sparkles/folder/link/trash in alto
33. [x] Icona sparkles: Frasi → Pulizia con frase precaricata (`openInPulizia`)
34. [x] Pulizia ergonomica: `scanLibraryAnomalies` intera libreria + lista multi-select + dettaglio + bulk elim/lock; OCR avanzato opzionale
35. [x] Test `test_library_anomaly_scan` **3 PASS**; scan live **11 anomale** (9 OCR + 2 dialogo) / 951 frasi ~0.9s; report `library_anomalies_last.json`
36. [x] Frasi di default all'apertura (scheda 1); la frase ricordata non viene cancellata prima di leggere le preferenze
37. [x] Anteprima Frasi: il clic copia il testo nel riquadro (il collegamento `var` non si aggiornava). Pagine da 20: frecce e numero. Test `test_library_phrase_pager` **PASS**
38. [x] Alfabeto tolto. Contatore = elenco del filtro (`In elenco: N` e `residui in questa vista`). Scheda mancante non conta come ammessa. Test lock_qa + pager **PASS**

### Aperto
- Hold-out privato supervisore (chiave esterna; non in Cursor)
- Alias ORIGINAL_READY in corpus produttivo (volutamente solo staging; no CURRENT/LOCK)
- Riparare a mano KEEP_FIX OCR residui (es. ricordanza)

---

## Fase 7 — PREP.2 Sanificazione (studio)

### Fatto (evidenza spike, non GO)
1. [x] Contratto `CONTRATTO_SANIFICAZIONE_E_ALIAS_80_20` **v2** (80% riflessioni / 20% consigli sul libro); v1 archiviato
2. [x] Spike isolato B0–B3 su 111 `SANIFY_CALIBRAZIONE` — report `studio/spikes/sanify_prep2/out/`
3. [x] B2 (ftfy+Morph digit univoco+join conservativo): exact_ref 63/85; repairable 48/69; CER≈0.004; false_abstain=0
4. [x] Spec `PILASTRO_ORIGINALE_E_ORIGINAL_READY_SPEC` + studio ricalibrazione Rastrello/Revisione
5. [x] RESEARCH_LEDGER 068–069; invarianti: no Libreria/B000/blacklist/Lock/Alias/GUI/LOCK

### Non fatto (voluto)
- Revisione funzionale produttiva; Alias 80/20; canale Pilastri in GUI; hold-out; CURRENT/LOCK

---

## Fase 7 — Libreria curata (pilastri + aforismi)

### Fatto (evidenza)
1. [x] Wipe controllato: 1327 frasi / 501 alias / 82 token Spezza rimossi; vocabolario/blacklist intatti  
2. [x] Catalogo: Bilara + fixture D01 + sample rimossi da acquisizione produttiva  
3. [x] Ingest curato: Tagore 313 + Laozi capitoli 393 + Leonardo 131 + Oracolo 40 = **877** tutte `AMMESSA_MECCANICA`  
4. [x] Vista Libreria: nasconde quarantena meccanica; help GUI aggiornato  
5. [x] Test `test_library_curation_fase7` **5 PASS** (+ screening/cascade regressione OK)  
6. [x] Gibran IT PD non acquisito (policy): tono vita/rapporti in `oracolo_riflessioni`  

### Residuo
- ~679 frasi ancora nascoste dal rastrello blacklist (comportamento corretto).  

### Probe densità post-cura (2026-12-12, background)
- Alias: **877 BOZZA sperimentali** (non APPROVATO_AUTORE; G3 non auto-riscrive).  
- Spezza: **8104** token; pool Mix ready VERB=491 ADV=**44** ADJ=197 NOUN=466.  
- Ladder: solo **micro_8×2** OK (build+feas); da **16×4** in poi `insufficient_distinct_forms` (dopo lock famiglia ADV collassa).  
- Target **≥100×~300**: `demonstrated=false` / `claims_100x300=false`. Report: `studio/data/reports/alias_split_density_probe.json`.

### Tubo corpus + Alias A (2026-12-12) — evidenza
- Decisioni autore: Alias **A** offline; acquisizione batch con controllo; ogni fase certificata.  
- Registry pin + zone `00..50`; REJECTED (Leopardi/Florio proverbi/Bilara) **bloccati**.  
- Batch **B000_seal_tagore** `CERTIFIED.json` OK; Libreria dopo reseal: **792** frasi, OCR defect **0**, spezzate **0**, tutte `AMMESSA_MECCANICA`.  
- Alias offline: `studio/data/corpus/alias_offline/` (INBOX/OUTBOX).  
- Test: `test_corpus_seal_b000` **5 PASS**.  
- Ancora **non** acquisite centinaia di migliaia: sistema pronto; prossimi batch solo se pin+diritti+qualità OK.  
- **Adapter multi-formato** + triage lista 100: `SOURCE_TRIAGE_LISTA100.md`; `corpus_ingest.ingest_source`; test adapter **6 PASS**.  
- Unitize v2 per genere (`aforisma|citazione|capitolo_verso|prosa_riflessiva`); PySBD opzionale.

### Dogana residui + lock a livelli (2026-12-12) — evidenza
1. [x] Causa certa rastrello: `son` **assente** da blacklist; fiore #33 nascosta per `sei/fiore/cuor` (non per `son`)  
2. [x] Lock Libreria (= passport) toggle in GUI; abilita passaggio ad Alias nonostante black  
3. [x] Lock Alias: non sospeso dal rastrello; eligible verso Mix/libro  
4. [x] Scanner residui Libreria (pulsante cerca + filtro «Solo residui»); report `library_qa_residuals.json`  
5. [x] OCR: aggiunti `esu beranza`, `mu sica`, `ri cordanza`, …; `text_hits` ignora sola punteggiatura  
6. [x] Test `test_library_lock_qa` **8 PASS**; live scan **8 residui / 0 visibili** su 792 frasi  
7. [x] Vista Libreria a 3 modi: **active** (default) / **hidden** (solo non attive) / **all**; non ripristina più «tutte» dal vecchio show_hidden  
8. [x] Autore: scanner residui ≠ Revisione funzionale; serve strumento serio + **gold set >=500** (prep GPT)  
9. [x] Must Review HANDOVER `FASE7_LibReview_GoldPrep` in `Must review/` (sostituisce ZIP 036 REV.A ufficiale)  

### Prossimo (STOP prep → GPT)
- [x] GPT: Must Review verificato + PREP gold (540 candidati; hold-out privato non a Cursor)  
- [x] Cursor: campione live congelato `studio/out/goldprep/` (100+200 + challenge; no labels)  
- [ ] Autore/GPT: etichette + freeze Gold Set  
- [ ] Solo dopo GO: implementare Revisione funzionale completa (no pezzo superficiale)

## Decisione autore (2026-12-12)

**Vetrina e fonti prima → fase 4 dopo.**  
Piano porta→fonte: [`15_ADDENDUM_FONTI_PER_OGNI_BUCO.md`](15_ADDENDUM_FONTI_PER_OGNI_BUCO.md).

### Fatto (fonti reali)

Flex It + morph-it-ud + **UD aux** + **UD noun modifiers** + allomorfi Morph. Proxy superficiale ritirato.

### Residui (esausti, non inventati)

`syntax.order_constraints` e `syntax.modifier_slots` (ADJ): LexIt avrebbe i dati ma **non c'e dump**. Note in scheda: `sources_exhausted_*`.

**Collaudo GUI:** Schede LMP su *cane* / *blu* / *cercare* (ancora da fare dall'autore).

## In parole semplici

Abbiamo riempito quasi tutte le caselle con dizionari veri. Restano vuote solo quelle per cui non esiste un file scaricabile serio (ordine delle parole e pezzi dell'aggettivo): non le abbiamo inventate.

