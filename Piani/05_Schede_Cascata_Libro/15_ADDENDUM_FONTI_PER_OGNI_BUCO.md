# 15 — Fonti reali porta per porta (vetrina prima della fase 4)

**Data:** 2026-12-12 (chiusura goal fonti)  
**Decisione autore:** prima riempire/tappare la vetrina (enrich + fonti); **poi** fase 4 Mix.  
**Checklist:** [`11_CHECKLIST_AVANZAMENTO.md`](11_CHECKLIST_AVANZAMENTO.md).  
**Audit:** [`14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md`](14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md).  
**Ledger:** 048 EXHAUST order/mod ADJ; 053 Flex/morphud; 054 UD aux/noun/allo.

## Autocritica AGENTS

| Obbligo | Stato |
|---|---|
| Studio locale+rete prima del patch | **sì** su coda finale (subagenti + ledger) |
| Niente soluzioni superficiali | **violato poi corretto**: proxy UniMorph su `inflection_class` ritirato |
| Prove empiriche | **sì** — 15 unittest PASS + misure runtime |
| Provenienza `source` | **sì** — flex_it / morph_it_ud / ud_isdt_* / tpas_sketch / morphit_variants |
| GUI §24 | **collaudo autore ancora dovuto** |

## Fonti cablate (VALIDATED / OBSERVED onesti)

| Porta | Fonte | Stato |
|---|---|---|
| `inflection_class` | Flex It MIT | CABLATO |
| `paradigm_id` | Flex It / Morph lemma | CABLATO |
| `invariance` | morph-it-ud | CABLATO |
| `auxiliary_selection` | UD ISDT aux (508) | CABLATO |
| `modifier_slots` (NOUN) | UD ISDT noun frames (4610) | CABLATO |
| `allomorph_condition` | Morph stesso lemma+tag, forme diverse (o False se assenti) | CABLATO |
| `infinitive_complement` | T-PAS (True/False da pattern) | CABLATO |
| prep / valenza / frame | T-PAS + UD verb frames | CABLATO |

## Residui UNKNOWN = EXHAUSTED (non inventare)

| Porta | Perché resta vuota | Verdetto |
|---|---|---|
| `syntax.order_constraints` | LexIt ha pre/post ADJ ma **solo web**, zero dump FREE | **EXHAUSTED** ledger 048 |
| `syntax.modifier_slots` (ADJ) | SCF aggettivali LexIt/PAROLE non scaricabili | **EXHAUSTED** ledger 048 |
| DEFERRED deep (control, raising, scope…) | day-2; nessun lessico lemma scaricabile 2026-12-12 | DEFERRED + nota exhausted |

## Misura chiusura (2026-12-12)

- *cane*: UNKNOWN **1** (`order_constraints` + nota exhausted)  
- *blu*: UNKNOWN **2** (order + modifier ADJ, note exhausted)  
- *cercare* / *andare* / *essere* / *mangiare*: UNKNOWN **1** (solo order)  
- Test: `test_lmp_ud_aux_noun` + flex + fase3 + enrich = **15 PASS**

## Fase 4

Solo dopo **collaudo GUI** autore sulla vetrina. Mix ancora non legge le porte (addendum 14) — corretto: viene dopo.

## In parole semplici

Quasi tutte le caselle hanno una fonte vera dietro. Le due che restano vuote non si possono riempire senza inventare: la lista ideale esiste solo sul sito LexIt, non come file da scaricare.
