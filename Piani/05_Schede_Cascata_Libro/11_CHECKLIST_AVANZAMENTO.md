# 11 — Checklist avanzamento fasi (rete → libro ~100×300)

**Uso:** aggiornare a ogni chiusura di blocco (studio o codice).  
Stati: `TODO` · `IN_STUDIO` · `STOP_DECISIONALE` · `IN_CORSO` · `FATTO` · `BLOCCATO`.

Metodologia: [`Evergreen/METODOLOGIA_FASE_PER_FASE.md`](../../Evergreen/METODOLOGIA_FASE_PER_FASE.md)  
Densità: [`Evergreen/PRODUCT_TARGET_BOOK_SCALE.md`](../../Evergreen/PRODUCT_TARGET_BOOK_SCALE.md) v1.1 (~300)  
Cascata rastrello: [`Evergreen/RASTRELLO_CASCADE_CONTRACT.md`](../../Evergreen/RASTRELLO_CASCADE_CONTRACT.md)  
**Opzione B (unificazione Spezza/Mix):** [`13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md`](13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md) — ricerca conclusa.  
**Audit UNKNOWN + wiring:** [`14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md`](14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md) — **prove:** schede ≠ motore Mix.

Ultimo aggiornamento: **2026-12-12** (vetrina 3c*; fix GUI lista/hover/prefs; guide Impostazioni; **fase 4 aperta**).

---

## Panoramica

| # | Fase | Stato | Note / evidenza |
|---|---|---|---|
| 0 | Consapevolezza + densità/metodo/STOP | **FATTO** | Evergreen + AGENTS 11c–11f |
| 1 | Setaccio / Rastrello + **cascata viste** | **FATTO**+ | + filtro `morph_truncated` (troncamenti) default ON; v2.5.1 |
| 2 | Nucleo porte LMP | **FATTO** | `LMP_DOORS_CORE.json` + GUI tab Porte |
| 2b | G2 fonti oltre Morph | **FATTO*** | T-PAS completo OK; CompL GitHub OK; LexIt → proxy UD; *glosse CompL euristiche |
| 3 | Schede LMP + UI tab | **FATTO** | canvas: elenco restanti sx + scheda dx; fonti G2 |
| 3b | BL = scorciatoia filtri attivi | **RIMANDATO_FINE** | decisione autore: dopo fasi importanti; non blocca rete |
| 3c | Vetrina: fill+fonti (ogni buco) | **FATTO*** | *residui UNKNOWN solo order (+modifier ADJ); note `sources_exhausted_*`; LexIt no dump |
| 3d | Audit wiring schede↔Mix | **FATTO** | addendum 14: Mix non legge porte (ok: viene **dopo** vetrina) |
| 4 | Cascata Spezza/Mix (rete porte / opz. B) | **IN_CORSO** | B-lite strato 1–2: attacco porte LMP a token/pool (addendum 13) |
| 5 | Qualità (temi/senso) | **TODO** | |
| 6 | Prova pipeline → 100×~300 | **TODO** | |
| 7 | Più sorgenti se 6 incoraggia | **TODO** | |
| 8 | Preflight / matrice / CP-SAT | **TODO** | |

---

## Fase 1 — Rastrello (chiusura cascata)

### Chiuso
1. [x] Manifesto v2 + `RASTRELLO_FILTERS.json` albero + checkbox  
2. [x] Motori Morph/categorie/INT/trattini/oscenità/valutativi/impr≠impf  
2b. [x] GUI albero + ricerca con suggerimenti + lettere A–Z  
2c. [x] Default: oscenità ON; vezz/disp ON; imperativo ON; imperfetto ON; gerundio/cong/cond OFF  
2d. [x] **Forme tronche / incomplete** (`morph_truncated`): troncamento Morph (*abbondan*↔*abbondano*); default **ON**; ~40k candidati; test PASS  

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
5. [ ] Collaudo autore esplicito *cane* / *blu* / *cercare* in Schede (conferma verbale)  

Misura runtime: *cane* UNKNOWN=1; *blu*=2; verbi campione UNKNOWN=1 (solo order + nota).

---

## Fase 4 — Spezza/Mix (IN_CORSO)

Riferimento: [`13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md`](13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md)  
B-lite a strati: blacklist → morph_lock → unifier OBSERVED/VALIDATED → valenza T-PAS → GF opzionale.  
**Non** ACE/ERG in runtime Windows.

### Pacchetto ora (strato 1–2)
1. [x] `lmp_attach.summary_from_tags` → campi `lmp_ready` / `lmp_observed_n` / `lmp_upos` su token Spezza  
2. [x] `pool_by_role`: `lmp_ready=False` escluso dal Mix (UNKNOWN Morph ≠ PASS)  
3. [x] GUI Spezza: chip LMP / LMP? + contatori ultimo rebuild; test `test_lmp_attach_fase4`  
4. [ ] Unifier lab → modulo Studio (prossimo)  
5. [ ] Valenza T-PAS come obblighi di stato sul pool (dopo unifier)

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

