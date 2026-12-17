# 11 — Checklist avanzamento fasi (rete → libro ~100×300)

**Uso:** aggiornare a ogni chiusura di blocco (studio o codice).  
Stati: `TODO` · `IN_STUDIO` · `STOP_DECISIONALE` · `IN_CORSO` · `FATTO` · `BLOCCATO`.

Metodologia: [`Evergreen/METODOLOGIA_FASE_PER_FASE.md`](../../Evergreen/METODOLOGIA_FASE_PER_FASE.md)  
Densità: [`Evergreen/PRODUCT_TARGET_BOOK_SCALE.md`](../../Evergreen/PRODUCT_TARGET_BOOK_SCALE.md) v1.1 (~300)  
Cascata rastrello: [`Evergreen/RASTRELLO_CASCADE_CONTRACT.md`](../../Evergreen/RASTRELLO_CASCADE_CONTRACT.md)  
**Opzione B (unificazione Spezza/Mix):** [`13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md`](13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md) — ricerca conclusa.  
**Audit UNKNOWN + wiring:** [`14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md`](14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md) — **prove:** schede ≠ motore Mix.

Ultimo aggiornamento: **2026-12-15** (mandato Ventiquattro porte aperto; il pacchetto sta fuori dalla repo; il libro non e' ancora quello ufficiale).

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
44. [ ] Scelta dell'autore tra i tre modelli di chiusura. Misura fatta: massimo dimostrato 25; modello C sperimentale 1000/0/0; senza rettangolo 800 chiuse e 200 tenute da parte. Non è stata scelta una regola.
45. [x] Modello numerico D misurato, non adottato. D1 e D3 stampati e riletti dal PDF: 1000 pensieri, 0 estranei, 800/200. D2 contato (più corto, più ricerche). Scala 5000/10000/15000 solo con etichette. Prova: `test_oracle_d` 5 OK e finestra Oracolo.
46. [ ] Scelta dell'autore tra A, B, C e D1, D2, D3. Nessuna è la regola del libro.
47. [x] Oracolo D4 misurato, non adottato. Cento pagine stampate da Tracegen e rilette: 4200 voci, 2,7 miliardi di formulazioni non elencate, 80/20 sulle chiavi. Parole per pagina 316–325. Forme diverse per pagina 94–132, non 300. Cinque aperture ripetono la stessa chiusura. Prova: `test_oracle_d4` 5 OK e finestra D4.
48. [ ] Scelta dell'autore, che ora include anche D4. Nessuna è la regola del libro.
49. [x] Rev.B misurata, non adottata. Mappa di 100 pagine, cinque famiglie scritte, 625 frasi dopo la correzione di «presuppone». 300 etichette non entrano in una pagina. 129 forme, non 2000. Prova: `test_oracle_d4_revb` e finestra Famiglie.
50. [ ] Scelta dell'autore sulla regola della famiglia. Resta una proposta visibile.
51. [x] Studio del PDF a 24 porte: stesso gesto di Famiglie, altro libro (6700 pezzi, circa 75 forme diverse a pagina). Non è la regola del libro.
52. [x] Porte a tre frasi staccate: misurata e scartata. Non è il gesto. Sostituita da REV.C.
53. [ ] Scelta dell'autore: se Porte diventa la regola del libro. Per ora è una prova accanto a D4 e a Famiglie.
54. [x] REV.C misurata, non adottata. Una frase sola, temi nascosti. Porte A B C scritte: 160 letture, consigli 32 su 160. Le altre porte non sono scritte. PDF 100 pagine. Sulla pagina di testo più piena 13 parole, non 300. Il senso non è verificato in automatico. Prova: `test_oracle_porte` e finestra Porte.
55. [x] REV.D candidati misurati, non adottati. Superata da REV.E: quel selettore teneva un pezzo anche se falliva con qualcuno, e contava numeri e titoli come parole.
56. [x] REV.E misurata, non adottata. Un terzetto sbagliato fa uscire almeno un pezzo. «Nel silenzio, il pensiero rivela.» non passa. Porta A: 100 pezzi per simbolo, un milione di incroci senza errori formali. Pagine 29, 30 e 31: 443, 368 e 280 parole dei pezzi. La pagina del cerchio non arriva a 300. I consigli sulle frasi accettate delle cinque porte piccole sono il 19,61%, non l'80/20. Il senso non è certificato. Non è il libro.
57. [x] REV.F misurata, non adottata. L'audit ha mostrato che quei «zero errori» non reggevano: soggetti, predicati e oggetti erano mescolati, e i testi distinti erano 990000, non un milione. La porta A è stata rifatta dal serbatoio originale, non dal PDF. «Il volto» e «Il ricordo» restano gruppi nominali. Domini 42, 18 e 29. Incroci ricontrollati tutti: 21924, tutti formalmente possibili, nessuno con il senso verificato. Non si arriva a 300. Non è il libro.

### Aperto (decisione autore, non un buco di codice)
- Tenere i blocchi separati con un segno visibile sul foglio, oppure accettare che il libro libero produca frasi fuori corpus, oppure cambiare il target. Non è stato scelto nulla al posto dell'autore.
- Il modello a numeri (frammenti, dizionario o scheda) è una prova in più. Non sostituisce A, B e C finché l'autore non sceglie.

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

## Ventiquattro porte — mandato 15/12/2026

58. [ ] Modalita' ufficiale unica: le sette stazioni, non le finestre Porte/Famiglie/REV. Il pacchetto e' in `Storico_fuori_repo\mandato_definitivo_24_porte`, fuori dalla repo. I due file sciolti in `da smistare` erano copie identiche e sono stati tolti.
59. [x] Il PDF master ha lo stesso impronta dichiarata dal supervisore. Il conteggio esatto delle frasi distinte, rifatto qui, e' 19.000.000 (15.200.000 riflessioni, 3.800.000 consigli, nessuno in comune). Le prove matematiche piccole sono passate. Il vecchio controllo "esiste almeno una coppia buona" tiene 9 strade su 27 e non chiude il dominio; il selettore nuovo, sul caso di prova, arriva allo stesso risultato del controllo completo (18 strade) e non tratta UNKNOWN come buono.
60. [ ] Il controllo pagina-per-pagina del PDF, con la libreria gia' installata (PyMuPDF 1.28.6, non la 1.26.7 del supervisore), non conferma i testi: fra numero e frase c'e' uno spazio che lo script non si aspetta, e la pagina delle scelte ha 3 collegamenti in piu' (i salti alle tre pagine di testo). La geometria delle pagine e' a posto. Non e' una prova che il master sia sbagliato.
61. [x] Caratteri OFL scaricati fuori dalla repo (EB Garamond 12 di Octavio Pardo; Noto Sans hinted dal deposito Noto). Le impronte non coincidono con quelle del master Linux: la differenza e' dichiarata, non nascosta. ReportLab 4.4.9 installato. Ristampa del candidato di riferimento: 100 pagine. Stesso corpo tipografico su tutte le 72 pagine di testo; 64 pagine hanno lo stesso numero di righe, 8 ne hanno una in piu'. Confronto pixel a 72 dpi: tutte e 100 le pagine diverse, perche' i file dei caratteri non sono gli stessi. Prova: `test_oracle_24_render` 3 OK. Non e' il libro approvato.
62. [ ] Il testo del master non e' un libro approvato: 5242 frammenti distinti su 6700 posti, e le pagine hanno in media circa 72 forme diverse, non 300.
63. [x] Dalla schermata sono spariti i pulsanti Pack, Chiusura, Oracolo, D4, Famiglie e Porte. Copia fuori repo in `Storico_fuori_repo\modi_gui_precedenti`, con impronte. La finestra Libro si riapre e mostra ancora il candidato grafico. I motori Python di quelle prove restano nel codice: il costruttore deve ancora assorbire l'analisi del frammento intero. Non sono cancellati.
64. [x] Mix misura i candidati. 72 semi, impronte e unione dei tre pezzi a posto, tre per porta, non un incrocio libero. Serbatoio 6700 posti, 5242 diversi, 1458 ripetizioni. Senso sconosciuto su tutte le porte, zero porte pronte. I e O sono del serbatoio vecchio; Y e Z hanno i semi e zero pezzi. Prova: `test_oracle_24_census` e la schermata Mix.
65. [x] Libro mostra il PDF diagnostico da 100 pagine, lo stesso file esportato. Nessuna frase inventata al posto dei buchi. Richiesta al supervisore: 12 idee diverse per ciascuno dei 72 ruoli, in `Esperimenti/oracolo_24/deficit.jsonl`. Non è una pubblicazione.
66. [x] I 72 semi restano pensieri interi: mescolare il primo pezzo di un seme con il secondo di un altro non è ammesso. Ondata 1 della porta A: 36 candidati nuovi, nessuno già nel serbatoio, 31 con la forma attesa, 5 dubbi, senso sconosciuto, zero nel libro. Prova: `test_oracle_24_select`.
67. [x] Regola esplicita A-FRAME-1: le 3 ancore della porta A seguono «rappresentazione, parzialità, vita personale». Bocciati: oggetto invertito, altra maschera al posto della vita personale, promessa di guarigione. Un pezzo fuori elenco resta sconosciuto. L'incrocio libero non è provato. Porte pronte: 0. Prova: `test_oracle_24_frames`.
68. [x] Dominio formale della porta A controllato per intero: 15×15×15 = 3375 terzetti, tutti coerenti con la regola, 3375 frasi distinte col verificatore del supervisore. I tre semi della porta A entrano in questo conto. «non detto», «non speso» e «già pagata» sono participi dopo il nome. «il peso» resta il nome, non viene scambiato per un verbo. Non stampati come oracolo. Revisione umana ancora aperta.
69. [x] Tra quei 3375, 23625 coppie cambiano solo il verbo e tengono lo stesso soggetto e la stessa vita. Esempio in Mix e a pagina 2 del PDF. Non sono pensieri diversi. Non stampati.
70. [x] La richiesta dei pezzi mancanti, per il verbo della porta A, dice di non mandare altri verbi che stanno nella stessa frase. Esempi negativi: le tre frasi sul curriculum e il lavoro di cura. Ammessi nel libro: 0. Prova: `test_oracle_24_diagnostic`.
71. [x] I 72 semi sono in elenco nella Libreria come pensieri interi: 57 riflessioni e 15 consigli. Non approvati, non nel libro, non ricavati da un'altra frase. Il serbatoio da 6700 non è stato importato come valido. Prova: `test_oracle_24_library`.
72. [x] Schede T-PAS sui verbi dei semi: 32 verbi hanno una scheda, 4 no (ridimensiona, non legittima, può ridisegnare, riesamina). 36 pezzi centrali non sono verbi. Senso verificato: 0. Una scheda non è un via libera. Visibile in Libreria.
73. [x] La richiesta nomina i quattro verbi senza scheda, porte F, G, U e Z. Proprietà chiesta: la scheda di struttura, senza inventare il senso. Ammessi: 0. Prova: `test_oracle_24_diagnostic`.
74. [x] Sui 32 verbi che hanno scheda, il complemento è senza tipo in 27 casi, non coperto in 2, e condivide solo un nome di tipo in 3. Il tipo generico Anything non conta. Frasi verificate: 0. Visibile in Libreria. Prova: `test_oracle_24_library`.
75. [x] In Mix il motore precedente non è più in pagina: niente levette, niente «104 pagine», niente pulsante che stampava l'altro libro. Resta la misura delle ventiquattro porte. Le funzioni vecchie restano nel codice per le prove. Prova: schermata Mix.
76. [x] In Alias i semi non sono alias. «La reputazione lascia fuori la nostra storia» incrocia due semi e non è ammessa. Il seme intero non è un incrocio. Prova: `test_oracle_24_select` e schermata Alias.
77. [x] In Spezza i 72 semi non liberano pezzi nel serbatoio. L'incrocio dei due semi non viene spezzato. Pezzi liberati: 0. Prova: `test_oracle_24_select` e schermata Spezza.
78. [x] Confronto del supervisore rieseguito: il metodo vecchio tiene 9 pezzi e non chiude. Il metodo esatto e quello avido concordano su 18 frasi. Lo sconosciuto non è buono. Non è una prova sull'italiano e non approva il libro. Visibile in Mix. Prova: `test_oracle_24_choice`.
79. [x] In Qualità si vedono le 23625 coppie che cambiano solo il verbo e le tre frasi sul curriculum e il lavoro di cura. Non sono nel libro. Prova: schermata Qualità.
80. [x] In Vocabolario compaiono i quattro verbi senza scheda. Una scheda non verifica il senso. Prova: schermata Vocabolario.
81. [x] Il PDF diagnostico, a pagina 2, dice gli stessi fatti delle finestre: i quattro verbi senza scheda e che il metodo vecchio non chiude. Prova: `test_oracle_24_diagnostic` e schermata Libro.
82. [x] La pagina della porta A dice che tre semi seguono la regola e l'incrocio libero no. La porta F nomina «ridimensiona» come verbo senza scheda. Nessun numero da scegliere. Prova: `test_oracle_24_diagnostic`.
83. [x] I titoli delle porte vanno a capo sullo spazio e non si tagliano a metà parola. La porta A si legge fino a «ciò che si è». Prova: `test_oracle_24_diagnostic` e schermata Libro.
84. [x] Must Review diagnostico: un solo ZIP in `Must review/`, stato PARTIAL, porte pronte 0, nessun LOCK. Il pacchetto REV.F è in archivio. Prova: `Esperimenti/oracolo_24/pack_mr.py`.
85. [x] Porta A: 13 verbi equivalenti. Tenerne uno lascerebbe 126 frasi della stessa famiglia. I due metodi concordano e non scelgono. Prova: `test_oracle_24_repair` e pagina 2 del Libro.
86. [x] Un terzetto vietato può avere tutte le coppie buone. I due metodi chiudono il prodotto togliendo un pezzo diverso, quindi nessuno è adottato. Prova: `test_oracle_24_triple` e la prova del supervisore `test_pairwise_checks_do_not_prove_triple`.
87. [x] Il foglio di riferimento, ricontato qui, ha 19 milioni di frasi distinte e zero ripetizioni esatte, ma solo 1768 forme in tutto e da 34 a 132 forme a pagina. Non è adottato. L'obiettivo di 300 forme a pagina resta. Prova: `test_oracle_24_reference` e pagina 4 del Libro.
88. [x] Ondata B: 18 candidati. 6 copie escluse, tra cui «Prima della partenza» già nel serbatoio e due riordini dei semi. 1 promessa di guarigione respinta. Nel libro: 0. Prova: `test_oracle_24_wave` e la pagina 4.
89. [x] Il lettore ora riconosce il complemento oggetto, «certe domande» e un participio accordato. «rivela.» da solo resta un verbo senza complemento. «non si chiudono» e «restano dove erano» restano sconosciuti. Prova: `test_oracle_porte_phrase`.
90. [x] Scambio di un terzetto tra due porte 2×2×2: 16 restano 16, ma 4 originali restano, 12 sono nuovi e 12 non si raggiungono più. I pensieri interi si spostano di porta senza cambiare testo. Gli incroci non si stampano. Prova: `test_oracle_24_shuffle` e la pagina 4.
91. [x] Profilo Mix ufficiale: intensità 100 bloccata. Il pulsante Mescola applica la distribuzione ufficiale. Partenza: mescolamento 0. Dopo: 72 su 72 spostati, 72 recuperati, mescolamento 2/3. Il contratto resta quello della famiglia di origine e non diventa quello della porta di arrivo. Le 24 porte mescolate hanno tre contratti ciascuna e l'unione non è provata: incroci nuovi ammessi 0. Diritti e lucchetto si rileggono quando si applica: se sono bloccati la proposta non parte e il pensiero resta. Annulla e un secondo avvio non riscrivono il PDF. I predicati incompleti sono 36 su 72: non passano e i pensieri restano. Le 24 porte si vedono nella scheda: la porta B contiene le famiglie C, D, E e R e resta diagnostica. Incollare GPT-SEM-A-01 con GPT-SEM-B-02 è rifiutato e i testi restano. La porta B prima aveva B-01, B-02 e B-03; dopo ha C-01, D-02, E-03 e R-03. Il secondo conteggio, sui 72 pensieri, ne sposta 72, tiene insieme il pezzo ripetuto e non sceglie la porta B come unica. I 578 incroci nuovi sono tutti rifiutati perché incollano semi diversi; nessuno è ammesso. La pagina 4 del PDF diagnostico dice gli stessi 578 rifiuti e, in cima, che il massimo è 2/3 e che 49/72 lascia vuote X e Z. In Libro il piede dice «solo prova» e non presenta il diagnostico come versione ufficiale. La disposizione in uso si azzera con Annulla; la proposta resta descritta a parte. Con la proposta attiva la porta N ha meno pensieri e la porta B ne ha di più; il totale resta 72. Il secondo conteggio tiene insieme il pezzo ripetuto nella porta A, con mescolamento 49/72, ma lascia vuote le porte X e Z. La proposta resta a 2/3: è il massimo dimostrato quando tutte le ventiquattro porte restano occupate, perché nessuna porta ripete una famiglia. Quei 49/72 aprono 878 incroci, tutti rifiutati. Una prova sintetica, non italiana, mostra che tutte le coppie possono esserci mentre manca un terzetto, e che sei pezzi diversi possono fare una frase sola. I 72 testi sono tutti diversi: copie in più 0. Due schede con lo stesso testo resterebbero entrambe e conterebbero una frase. Dodici frasi usano nella proposta un altro taglio con lo stesso testo: le schede non cambiano. «Che cosa» tiene insieme due pensieri nella porta B, che ne ha cinque. Altre 14 tengono la virgola nella frase e mettono un verbo vero al centro. «punto», «silenzio» e «valuta» non sono stati letti come verbi. «Di sembrare inevitabili» è un nome: sembrare, e inevitabili dice come. «Ciò che non sappiamo nominare» è un nome: il «non» sta sul verbo. Due frasi non hanno più bisogno di un taglio nuovo, perché il verbo è già al centro: i tagli puliti sono 8, non 10. «A distinguere», «senza svanire», «prima di avere», «nel sospendere» e «a che cosa» sono nomi: la parolina davanti collega, il nome è quello dopo. «Di sembrare», «di esplorare», «nel rivedere» e «per poco» restano fuori. «Non tutte le alternative», «Quale libertà», «Che cosa» e «le differenze di chi arriva» sono nomi. «Dettagli dimenticati», «effetti lontani» e «ragioni comprensibili» sono nomi anche senza l'articolo. «Aperta la possibilità» e «visibile un limite» tengono l'aggettivo davanti e il nome dopo. «che hai rispettato», «che desideri mantenere», «che ne nasce», «che ti avevano guidato» e «che chiamiamo progresso» chiudono il nome. «formulata male», «meno invadente», «quasi invisibile» e «realisticamente possibile» restano attaccati al nome. «il significato di un insieme», «le conseguenze delle proprie azioni» e «una variabile alla volta» sono nomi: il primo nome non veniva più scambiato per un aggettivo, e «proprie» resta davanti ad «azioni». Quindici azioni all'infinito, come «Ascoltare una critica» e «Dare tempo», sono nomi: l'azione, non il verbo della frase. «il modo di usare le altre» è un nome: il modo, e «le altre» è il complemento. «valuta» si scrive uguale: vàluta è la moneta, valùta è il verbo, qui si legge valùta. «ciò che puoi ancora cambiare» è un nome, perché qui «ancora» è ancóra, di nuovo, e non àncora. La frase scritta non prende l'accento. Le altre parole doppie di queste frasi, come «critica» e «conserva», si dicono nello stesso modo: l'accento non le separa. Prova: `test_oracle_24_shuffle`, `test_oracle_24_mixbuild` e `test_oracle_24_diagnostic`.
92. [x] Lotto Alias B001 esportato e ricontrollato: 928 pensieri (Tagore 285, Leonardo 129, Guicciardini 403, Leopardi 111). Non sono 1000: il buco non è stato riempito. Marco Aurelio (I Ricordi, Moricca) e SuttaCentral restano fuori. Leopardi è nell'export, non nel catalogo produttivo. Non è un libro e non c'è un PDF nuovo. Prova: `python -X utf8 Esperimenti\alias_b001\verify_b001.py` PASS. Zip SHA256 e7820b544385d67e255707ba446b4c10d494c1c46f90d204dfe6b683cbc5a4cd.
93. [x] Stanza letto solo fuori dal programma. Errori definiti prima: 1 prima, 4 dopo. Nessuna patch. In Mix, sotto i candidati, la riga dice che la prova non è adottata. Schermata `Esperimenti/stanza_probe/evidence/mix_prova_frase.png`. Non è il libro.
94. [x] Pacchetto per GPT solo in `Must review/MustReview_PATRIMONIO_ANALISI_20261215_175208.zip`, SHA256 df8bf8ee646b56d9e20bd7af47041e4ff8129645c4b3fc8ce7767f7f7d872fec, 21 file. Audit indipendente CONFERMATO sulle misure, dentro lo ZIP. Stato parziale. Non è il libro. Spostato in archivio quando è uscito il pacchetto del sottolotto.
95. [x] Sottolotto Alias B001.01: 122 candidati, 0 approvati. Forma sulle 28 frasi: 25 prima, 28 dopo, senso UNKNOWN. ZIP `MustReview_ALIAS_B001_01_20261215_185042.zip`, SHA256 5e1cbca1e0a12ebc6cdee88d2ecbda5a308d3843734f6b8f7785f2daad098e85, 35 file. In archivio. Non è il libro.
96. [x] Patch B001.01 collegata al costruttore del pool. 122 testi invariati, 0 ingressi anche con scheda approvata e lucchetto. Tagli che ricompongono: 122. Contratto verificato: 0. Da revisionare: 122. Prove del plico rifatte dallo ZIP estratto: 13 e 2. Audit CONFERMATO dentro `MustReview_B001_01_PATCH_20261215_214915.zip`, SHA256 88716dd8db3308105bdf1365839b1523221c0f11b8a9c938cc08a2bf69041619, 31 file. In archivio. Non è il libro.
97. [x] Percorso positivo: 10 originali, 25 frammenti, 20 combinazioni. Forma 8 accettate, 4 rifiutate, 8 sconosciute. Senso sconosciuto su tutte. Ammesse 0. PDF nuovo 100 pagine, impronta 54fd5e8ede984085ae61db2d1822c34dc662d66e773828e0ec246ebc1f29721a, diverso dal PDF del plico. ZIP `Must review/MustReview_B001_01_POSITIVO_20261215_225743.zip`, SHA256 438ce5f88a82a4b3684151f49d95a9d0b1f15e748dd048dcacd31896a143c0ae, 25 file, audit CONFERMATO dentro. Il pacchetto delle 22:50 è in archivio. Decisioni umane assenti. Non è il libro.
98. [x] Sblocco B001.02. Porte D ed E non forzate in soggetto-verbo-oggetto. Macchina sul pilota: 10 accettate, 0 rifiuti, 10 non decise. Contratto annotato 20, non è via libera. Proposta GPT 16 e 4 revisioni sulla porta D. Autore assente. Ammesse 0. Due casi prima accettati ora indecisi: non è un successo. PDF 100 pagine, impronta d7b80186100c90188c30ae28ac1f69414c9fd7cb4bff79b94ac0f3a3c3573b0a, uguale allo snapshot 21be9cfc849b41ae9b96717aaa7bd3d8. I 42 non sono nel vivo; i 122 testi invariati. Prove rifatte: 12 e 10. Audit CONFERMATO dentro `Must review/MustReview_B001_02_SBLOCCO_20261216_112722.zip`, SHA256 5f3ff98b52d1ec42c2800af3cd85b0a4ec02bb531fe29716cc9915b3beafe2fc, 45 file. Il pacchetto delle 22:57 è in archivio. Non è il libro.
99. [x] TG-SCALE-01. Il PDF nuovo non legge il pilota. Tre porte, 81 percorsi, forma 24 accettate, 0 rifiuti, 57 non decise. Ammesse 0. Griglia 10×10×10 solo misurata: 54 / 160 / 786, non stampata. Parole per pagina di testo circa 1,15, non circa 300. Progetto vivo invariato, impronta d1442a02876f23af9cf33177d4891845ba07c790525c9039611143009965d2dd. Prove 8/8. ZIP archiviato `Evergreen/archive_must_review/MustReview_TG_SCALE_01_20261216_115533.zip`, SHA256 598d9a0b55f8b9be6edef055494a4acfa5a0d3b890b464ddfe131e7825ecdfa2. Non è il libro.
100. [x] TG-SCALE-02. Mille pensieri solo in copia. Sei porte stampate, 905 parole, 12,57 parole per pagina di testo, media forme per pagina 9,24. Ammesse 0. Dominio 50×50×44 verificato e non stampato. Vivo invariato. ZIP archiviato dopo TG-SCALE-03. Non è il libro.
101. [x] TG-SCALE-03 / D01, capienza della pagina. Fixture 20/50/80/100 e dominio reale 50 stampati senza cambiare gabbia. PDF 4 porte, 1370 parole, 19,03 parole per pagina, media forme 11,89, ammesse 0. La voce «300 parole o 300 forme» resta aperta. Non è il libro.
102. [x] TG-SCALE-04 / D02, patrimonio e tagli. Tre pack su una copia, 116.098 tagli esatti, PDF 15 porte, 2147 parole, 29,82 per pagina, media forme 21,25, ammesse 0. La blacklist del vocabolario non è stata ridisegnata. D03 non aperto. Non è il libro.
103. [ ] TG-SCALE-05 / D03, pezzi chiusi. Le tre frasi citate sono rifiutate. PDF 9 porte, 1307 parole, 18,15 per pagina, media forme 12,39, 43100 percorsi con forma PASS, ammesse 0. Il senso UNKNOWN può ancora essere stampato. Non è il libro. D04 non aperto.
104. [ ] TG-SCALE-06 / D03, proprietà e senso. I 38 testimoni rispettano la proprietà chiesta. PDF formale 11 porte, 1589 parole, 22,07 per pagina, media forme 15,38, ammesse 0. Il senso tipato non forma un cubo. Non è il libro. D04 non aperto.
105. [x] TG-SCALE-07 / D03, contratti. Quattro famiglie 3×3×3 e un consiglio 10×10×10. PDF tipato 4 porte, 197 parole, 2,74 per pagina, media forme 2,04, ammesse 0. La pagina non è ancora piena. Non è il libro. D04 non aperto.
106. [ ] TG-SCALE-08 / casellario. Pack 007: 960 tipate su 1000, 40 giri a vuoto, 3 verbi gemelli esclusi. Rettangolo 10×7×7 verificato e stampato come quinta porta. PDF 5 porte, 259 parole, 3,60 per pagina, media forme 2,64, ammesse 0. Non è il cubo pieno e non è il libro. D04 non aperto.
107. [ ] TG-SCALE-09 / pack 008. Proposta di tre verbi non promossa. 900 tipate su 1000; il buco è «intravisto», assente dal dizionario. La porta E non è stata sostituita. Anteprima invariata. Non è il libro. D04 non aperto.
108. [x] TG-SCALE-10 / correzione di un soggetto. «intraveduto» chiude il cubo: 1000 tipate su 1000. Porta E sostituita. PDF 5 porte, 278 parole, 3,86 per pagina, media forme 2,88, ammesse 0. La lacuna «intravisto» resta nel dizionario. Non è il libro. D04 non aperto.
109. [x] TG-SCALE-11 / porta E allargata. 4000 tipate su 4000, rettangolo 20×10×20. PDF 5 porte, 355 parole, 4,93 per pagina, media forme 3,25, 107 frammenti, ammesse 0. Venti frammenti in più, non quattromila frasi stampate. Non è il libro. D04 non aperto.
110. [x] TG-SCALE-12 / porta F, imparare da una circostanza. 3200 tipate su 3200. PDF 6 porte, 522 parole, 7,25 per pagina, media forme 4,85, 155 frammenti, ammesse 0. Le porte A–E restano. Non è il libro. D04 non aperto.
111. [x] TG-SCALE-13 / porta D corretta, porta G non stampata. 8272 tipate su 8272 dopo la rimozione di una sola chiusura. La porta nuova fa 3480 su 3600: manca «empatia» nel dizionario. PDF 6 porte, 517 parole, 7,18 per pagina, media forme 4,78, 154 frammenti, ammesse 0. Contratto non promosso. D04 non aperto.
112. [x] TG-SCALE-14 / porta G completata con una sola sostituzione. «Sensibilità» era già nel dizionario. 3600 su 3600, totale 11872. PDF 7 porte, 705 parole, 9,79 per pagina, media forme 6,42, 218 frammenti, ammesse 0. Non è il libro. D04 non aperto.
113. [x] TG-SCALE-15-R2 / otto porte misurate. A–G restano 11872. Le otto entrano: tre piene, cinque rettangoli dopo sette pezzi esclusi. PDF 15 porte, 3082 parole, 42,81 per pagina, media forme 26,89, 747 frammenti, ammesse 0. La colonna centrale resta corta. Non è il libro. D04 non aperto.
114. [x] TG-SCALE-16 / nove porte misurate. Le 81703 di prima restano. Le nove entrano come rettangoli, non con tutte le tessere arrivate. PDF 24 porte, 6617 parole, 91,9 per pagina, media forme 57,12, 1315 frammenti, ammesse 0. Centri nuovi fra 6 e 8 parole. Non è il libro da 300. D04 non aperto.
115. [ ] D04 saturazione. IN_PROGRESS, non PASS. TG-SCALE-17 aggiunge 355 pezzi, 8758 parole, 121,64 per pagina, 255050 combinazioni. Soglia 8500 superata. 300 a pagina no. Centri da tre verbi ancora fermi. D05 non aperto.
116. [ ] D04 centri. IN_PROGRESS, non PASS. TG-SCALE-18 aggiunge 123 centri. 9523 parole, 132,26 per pagina, minimo 37, 366856 combinazioni. Soglia 9500 superata. 300 a pagina no. Porta P a 37 parole. D05 non aperto.
117. [ ] D04 lotto rivisto. IN_PROGRESS, non PASS. TG-SCALE-19 aggiunge 277 tessere. 10918 parole, 151,64 per pagina, minimo 62, 546223 combinazioni. Porta P a 67 parole. Porta Q ferma a 62. 300 a pagina no. D05 non aperto.
118. [ ] D04 consentire di. IN_PROGRESS, non PASS. TG-SCALE-20 aggiunge 155 tessere. 11744 parole, 163,11 per pagina, minimo 70, 684495 combinazioni. Porta Q a 70 parole, ancora la più corta. 300 a pagina no. Archivio storico non rimescolato. D05 non aperto.
119. [ ] D04 lotto 018 e inventario dei 6100. IN_PROGRESS, non PASS. TG-SCALE-21 aggiunge 125 tessere. 12423 parole, 172,54 per pagina, minimo 70, 809909 combinazioni. Porte T e Z ferme. Centro Q fermo a 70. I 6100 sono contati, non importati. 300 a pagina no. D05 non aperto.
121. [ ] D04 copia di revisione. IN_PROGRESS, non PASS. TG-SCALE-23 non sposta il libro attivo. Sulla copia: 34 centri nuovi, 69 superfici documentate messe da parte, 18373 parole, 255,18 per pagina, minimo 99, forme medie 122,97. Dieci centri non entrano. T e Z ferme. Il libro attivo resta a 18591 parole. D05 non aperto.
120. [ ] D04 recupero storico. IN_PROGRESS, non PASS. TG-SCALE-22 giudica tutto il pool e aggiunge 1302 tessere. 18591 parole, 258,21 per pagina, minimo 75, forme medie 125, 3190407 combinazioni. Porte T e Z ferme. Il centro P non cresce. Il centro Q sale a 75. Mediana 300 non è il minimo e non sono 300 forme. D05 non aperto.

## In parole semplici

Abbiamo riempito quasi tutte le caselle con dizionari veri. Restano vuote solo quelle per cui non esiste un file scaricabile serio (ordine delle parole e pezzi dell'aggettivo): non le abbiamo inventate.

