# 11 — Checklist avanzamento fasi (rete → libro ~100×300)

**Uso:** aggiornare a ogni chiusura di blocco (studio o codice).  
Stati: `TODO` · `IN_STUDIO` · `STOP_DECISIONALE` · `IN_CORSO` · `FATTO` · `BLOCCATO`.

Metodologia: [`Evergreen/METODOLOGIA_FASE_PER_FASE.md`](../../Evergreen/METODOLOGIA_FASE_PER_FASE.md)  
Densità: [`Evergreen/PRODUCT_TARGET_BOOK_SCALE.md`](../../Evergreen/PRODUCT_TARGET_BOOK_SCALE.md) v1.1 (~300)  
Cascata rastrello: [`Evergreen/RASTRELLO_CASCADE_CONTRACT.md`](../../Evergreen/RASTRELLO_CASCADE_CONTRACT.md)

Ultimo aggiornamento: **2026-12-12** (G2 fonti: WordNet/UniMorph/Wiki/T-PAS in scheda; mandato autore interno).

---

## Panoramica

| # | Fase | Stato | Note / evidenza |
|---|---|---|---|
| 0 | Consapevolezza + densità/metodo/STOP | **FATTO** | Evergreen + AGENTS 11c–11f |
| 1 | Setaccio / Rastrello + **cascata viste** | **FATTO** | albero v2+test; collaudo GUI autore OK |
| 2 | Nucleo porte LMP | **FATTO** | `LMP_DOORS_CORE.json` + GUI tab Porte |
| 2b | G2 fonti oltre Morph | **FATTO*** | T-PAS completo OK; CompL GitHub OK; LexIt → proxy UD; *glosse CompL euristiche |
| 3 | Schede LMP + UI tab | **FATTO** | + VALIDATED_SOURCE da fonti; `test_lmp_enrich_g2` 3 PASS |
| 4 | Cascata Spezza/Mix (rete porte) | **TODO** | blacklist già vincola Mix; raffinare con porte |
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
5. [x] Bridge `profileLmpForm` → `bridge_ops.profile_lmp_form`  
6. [x] Prove: `test_lmp_profile_fase3` **4 PASS** (2026-12-12)  
7. [x] Stile LexO/VocBench: una scheda, porte leggibili; niente LLM  

### Non in questa fase (corretto altrove)
- Giudizio artistico / temi → Qualità (fase 5)  
- Rete porte in Spezza/Mix → fase 4  
- 173 campi tutti VALIDATED → gate G2–G4 LMP, non day-1  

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

## In parole semplici

Oltre a Morph, Tracegen ora pesca anche WordNet, UniMorph, Wikizionario e i pattern T-PAS già scaricati: li vedi nella scheda parola. Alcune fonti (form FBK, CompL-it, LexIt) ancora non si possono prendere da soli. Non inventiamo nulla; segniamo sempre da dove viene.
