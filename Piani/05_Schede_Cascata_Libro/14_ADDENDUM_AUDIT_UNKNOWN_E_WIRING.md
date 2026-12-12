# 14 — Audit investigativo: UNKNOWN, fonti G2, uso reale in Spezza/Mix

**Data:** 2026-12-12  
**Stato:** EVIDENZA da codice + prove runtime; **non** LOCK.  
**Checklist:** citato in [`11_CHECKLIST_AVANZAMENTO.md`](11_CHECKLIST_AVANZAMENTO.md).  
**Studi paralleli:** esplorazione Mix/LMP + G2 enrich (subagenti + verifica locale).

---

## Domanda dell’autore

1. Ogni UNKNOWN a cosa è collegato e perché non ha risposta netta?  
2. Siamo sicuri che fonti e porte siano collegate correttamente?  
3. Queste caratteristiche diventano oggetti matematici che matchano in Spezza/Mix? Dove sono le prove?

---

## TEOREMA (verdetto)

| Domanda | Verdetto | Classe |
|---|---|---|
| Fonti G2 → scheda Vocabolario | **Parziale ma reale** | alcune porte si riempiono; altri wiring morti/incompleti |
| UNKNOWN restanti | **Quasi tutti onesti** (manca fonte o differita) + **1–2 buchi di politica enrich** | non «magia rotta» |
| Porte LMP → match Spezza/Mix | **NO** | schede = museo produttivo; Mix non le legge |

**In una frase:** gli strumenti riempiono (in parte) la vetrina Vocabolario; il libro si costruisce ancora con Morph grezzo + lucchetti simbolici, **senza** le porte della scheda.

---

## EVIDENZA A — chi consuma le porte LMP

### Catena che ESISTE (solo Vocabolario / GUI)

```
Morph-it tag → morph_map → lmp_profile_card
         → lmp_sheet_polish (N/A, DEFERRED, anagrafe)
         → lmp_enrich (sqlite G2 → VALIDATED_SOURCE)
         → VocabProfilesPanel / VocabListPanel / bridge.profileLmpForm
```

File: `studio/services/lmp_profile_card.py`, `lmp_enrich.py`, `lmp_sheet_polish.py`,  
`vocab_card.py`, `bridge_ops.py`, QML Schede.

### Catena che NON ESISTE (libro)

`grep` su `studio/services/mix*.py`: **zero** riferimenti a `lmp_doors` / `lmp_profile` / `VALIDATED_SOURCE` / `argument_slots`.  
`studio/` non importa `lmp/unifier.py` (lab Esperimenti).  
Spezza (`split_service.py`) usa `symbolic.morph_lock.readings` + ruolo VERB/ADJ/…  
Mix usa `tokens[].role` + `morph_lock.lock_word` + `verify_trace` / `valence_rules` lab — **non** lo snapshot scheda.

**Prova strutturale:** i token in progetto dopo Spezza hanno `form/role/tags/lemmas/readings`, senza array `doors[]`.

Quindi: anche se una porta è VALIDATED_SOURCE in scheda (es. `syntax.argument_slots` da T-PAS), **Mix non la usa** per decidere se due parole «matchano».

---

## EVIDENZA B — cosa usano Spezza/Mix al posto delle porte

| Livello | Meccanismo attuale | È la scheda LMP? |
|---|---|---|
| Blacklist rastrello | sì, comanda viste/uso | no |
| Ruolo editoriale | tag Morph → VERB/ADV/ADJ/NOUN | no (semplificato) |
| Lucchetto famiglia | `morph_lock` + family contract | no |
| Verifica traccia | `verify_trace` + `valence_rules` OD | no (lab, non T-PAS scheda) |
| Unificatore HPSG-lite | prototipo `Esperimenti/.../lmp/unifier.py` | **non cablato in Studio** |

Riferimento architetturale già noto: [`13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md`](13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md). Questo audit **conferma empiricamente** il gap.

---

## EVIDENZA C — inventario UNKNOWN (prove runtime)

### Forma `cane` (NOUN) — dopo polish+enrich

| Conteggio | Valore |
|---|---|
| OBSERVED+VALIDATED | 14 |
| NOT_APPLICABLE | 28 |
| DEFERRED | 11 |
| **UNKNOWN** | **9** |
| porte totali scheda | 62 |

| Porta UNKNOWN | Collegamento reale | Perché non si chiude |
|---|---|---|
| `morphology.inflection_class` | Morph-it non espone classe flessiva | **manca fonte** |
| `morphology.paradigm_id` | idem | **manca fonte** |
| `morphology.invariance` | idem | **manca fonte** |
| `morphology.allomorph_condition` | idem | **manca fonte** |
| `morphology.agreement_constraints` | idem | **manca fonte** |
| `syntax.head_types` | DOOR_HARD_WHEN_VALIDATED; nessun enrich | **nessun writer G2** |
| `syntax.order_constraints` | idem | **nessun writer G2** |
| `syntax.modifier_slots` | idem | **nessun writer G2** |
| `semantics.semantic_traits` | CompL+Wiki gate in enrich | **politica enrich**: richiede Wiki **e** CompL insieme; con solo Wiki resta UNKNOWN anche se CompL attesta la forma |

VALIDATED su `cane`: `semantics.synset_ids` (OMW), `semantics.definition_ref` (Wiki), `identity.complit_attested` (CompL).

### Verbi (`cercare`, `mangiare`) — pattern

- T-PAS → `syntax.argument_slots` + derive (`transitivity`, requisiti S/O, `valency_min_max`, `selectional_constraints`) = **VALIDATED_SOURCE** in scheda.  
- Molti tratti Morph (person/mood/tense…) restano UNKNOWN sull’infinito: il tag è `VER:inf+pres` → **non estratti**, e **non** sono N/A perché UPOS=VERB (corretto: «non so dal tag», non «non si applica»).  
- UniMorph: `cercare` ha `V;NFIN` (derive incompleta: `NFIN` non in mappa); `mangiare` **0 righe** nel dump UniMorph acquisito (c’è `mangiarsi`, non `mangiare`).

### DEFERRED (non sono UNKNOWN spurii)

Porte `DOOR_DEFERRED` (controllo, raising, scope, …) → stato **DEFERRED** di proposito (day-2). `_set` enrich **non** le tocca. Non sono buchi di Morph.

---

## EVIDENZA D — collegamenti G2: cosa funziona / cosa è storto

| Meccanismo | Scrive porte? | Note |
|---|---|---|
| OMW | sì → `synset_ids` | OK |
| Wikizionario | sì → `definition_ref` | OK; ha priorità su CompL |
| CompL presenza | sì → `complit_attested` | **porta non in LMP_DOORS_CORE** (creata ad hoc) |
| CompL glosse | `definition_ref` solo se Wiki assente; `semantic_traits` solo se Wiki∧CompL | gate sorprendente |
| UniMorph | `unimorph_feats` + derive morfologia | query solo `form=?`; lemmi senza riga form=lemma restano vuoti |
| T-PAS | `argument_slots` + derive sintassi | OK in scheda; **Mix non legge** |
| UD LexIt-proxy | `argument_slots` solo se T-PAS assente | by design |
| Codice morto | `valency_patterns`, `predicate_argument_structure` | in enrich ma **non** nel core porte → mai in scheda |

---

## IPOTESI scartate

- «Ci sono troppi UNKNOWN perché Morph è rotto» → **scartata**: su nome i ~50 UNKNOWN iniziali erano soprattutto N/A/DEFERRED non etichettati; oggi 9 gap onesti.  
- «Le fonti non sono collegate affatto» → **scartata**: OMW/Wiki/T-PAS riempiono porte verificabili.  
- «Mix già unifica sulle porte LMP» → **scartata** con prova grep + flusso token.

---

## LIMITE / cosa manca per l’effetto desiderato

L’effetto «parole = oggetti matematici che matchano grazie alle regole della scheda» richiede la **fase 4 / B-lite** (addendum 13):

1. Spezza allega (o ricalcola) snapshot porte al token  
2. Mix filtra pool solo su OBSERVED/VALIDATED (UNKNOWN ≠ PASS)  
3. Unifier Studio (non solo lab) + valenza T-PAS come obblighi di stato  
4. `verify_trace` resta verifica indipendente  

Finché 1–3 non esistono nel runtime Studio, migliorare gli UNKNOWN **migliora la scheda**, non il matching del libro.

---

## Priorità oggettiva (proposta, da confermare autore)

1. **Cablaggio fase 4** (senza di esso ogni VALIDATED è cosmetico per il libro)  
2. Fix enrich mirati: gate `semantic_traits`; UniMorph `NFIN` + lookup lemma; allineare porte fantasma al core  
3. Non inseguire i 5 campi morfologici fini senza fonte (classe flessiva, paradigma…) — restano UNKNOWN onesti o G3

---

## In parole semplici

Abbiamo controllato con il codice e con prove vere: i dizionari esterni **sì** riempiono alcune caselle della scheda; i «non so» che restano sono quasi sempre caselle per cui **non abbiamo ancora la fonte**, oppure le abbiamo messe in «più avanti». Ma la cosa dura è questa: quando il programma spezza e mescola il libro, **non guarda quelle schede**. Usa ancora etichette grezze e lucchetti vecchi. Finché non colleghiamo schede → Spezza/Mix, le caratteristiche non diventano pezzi di un puzzle che si agganciano da soli.
