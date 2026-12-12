# 03 — Schede profilo e domande (le 173)

## Origine delle domande (non mito)

Le domande **non** nascono come batteria già calibrata sul libro Tracegen. Nascono da:

- Prompt 031 / pacchetto LMP — [`Evergreen/LMP/LMP_SPEC.md`](../../Evergreen/LMP/LMP_SPEC.md)
- Registro — [`Evergreen/LMP/LMP_FIELDS.json`](../../Evergreen/LMP/LMP_FIELDS.json)  
  stato esplicito: `FIELD_REGISTRY_NOT_POPULATED` = inventario, non fatti acquisiti
- Modelli di riferimento nello SPEC: OntoLex-Lemon, UD/UniMorph, HPSG/unificazione, Generative Lexicon, norme psico, tipografia, CP-SAT/matrici

**Quindi:** mappa scientifica di “cosa *potremmo* sapere”, non checklist già validata domanda-per-domanda per la rete SI/NO.

## Conteggio per area (report)

Da [`Evergreen/LMP/LMP_COVERAGE_REPORT.json`](../../Evergreen/LMP/LMP_COVERAGE_REPORT.json):

| Area | N | Ruolo tipico |
|---|---:|---|
| identity | 12 | Anagrafe forma/lemma/letture |
| morphology | 24 | **Porte** (genere, numero, modo…) |
| syntax | 25 | **Porte** (slot, reggenza, ordine…) |
| semantics | 25 | Misto: selezione dura sì; logical_form/qualia = ambizioso day-1 |
| usage | 23 | Soft statistico (frequenza ≠ grammatica) |
| ergonomics | 20 | Soft / layout |
| editorial | 10 | Policy / setaccio |
| mathematics | 34 | Livello libro (D, F, b…), non tratto di “cane” |
| **Totale** | **173** | |

Campo `role` nel JSON: `hard_if_applicable`, `hard_if_validated`, `soft_statistical`, `soft_statistical_or_layout`, `hard_policy_or_review`, `identity`…

## Hanno senso? Possiamo fare meglio?

**Sì come mappa di ricerca. No tutte come porte della rete.**

Criterio autore (cioccolato): chiedi a tutti la stessa domanda funzionale, poi sai per esclusione.  
Criterio geometrico: ogni **porta** deve avere risposta precisa (SI / NO / N/A motivato) usabile in transizione `(stato, lettura)`.

### Nucleo geometrico (estratto — fase 2 FATTO)

Mappa ufficiale: [`12_MAPPA_PORTE_LMP.md`](12_MAPPA_PORTE_LMP.md) + `Evergreen/LMP/LMP_DOORS_CORE.json`  
(consultabile in GUI: Vocabolario → **Porte profilo**).

Priorità day-1 dalle 173 + percorso simbolico □…○:

- morfologia: upos, gender, number, person, verb_form, mood, tense, definiteness, agreement_constraints, …
- sintassi: argument_slots, object/subject_requirement, preposition_government, order_constraints, clitic_compatibility, …
- semantica dura: semantic_traits / selectional_constraints **solo se VALIDATED**

### Soft (non porte Mix)

usage.*, ergonomics.* (tranne misure tipografiche in layout), ranking emotivo, PMI, Zipf…

### Da rendere disponibile all’autore in GUI

Vista leggibile: per ogni `field_id` → domanda in italiano (`meaning`) → tipo risposta → Match / Preferenza / Policy / Libro-math.  
Fonte verità: `LMP_FIELDS.json` (non duplicare a mano in un secondo elenco che diverge).

## UI concordata (Vocabolario a schede tipo Chrome) — **implementata 2026-12-12**

1. **Tab Elenco parole** — cerca, filtri, restanti/blacklist; bottone **Scheda LMP**.
2. **Tab Porte profilo** — mappa 173 (fase 2).
3. **Tab Schede LMP** — `VocabProfilesPanel`: una forma → porte OBSERVED/UNKNOWN (`profileLmpForm`).
4. **Tab Rastrello** — setaccio cascata.

“Senza esclusioni” dal motore profili = profila anche grafie in alias; **non** = riaprire la blacklist nella tab schede.

Spec GUI: [`Evergreen/DESKTOP_RESEARCH_STUDIO_SPEC.md`](../../Evergreen/DESKTOP_RESEARCH_STUDIO_SPEC.md)  
Osservabilità: [`AGENTS.md`](../../AGENTS.md) §24 — funzionalità esplorabile in GUI, non solo JSON.

## Lab già esistente (da riutilizzare, non reinventare)

- [`Esperimenti/r00_u01_k0_lo/lmp/profile_lmp.py`](../../Esperimenti/r00_u01_k0_lo/lmp/profile_lmp.py)
- [`Esperimenti/r00_u01_k0_lo/lmp/fields_registry.py`](../../Esperimenti/r00_u01_k0_lo/lmp/fields_registry.py)
- [`Esperimenti/r00_u01_k0_lo/lmp/morph_map.py`](../../Esperimenti/r00_u01_k0_lo/lmp/morph_map.py)
- [`Esperimenti/r00_u01_k0_lo/lexmath/integral_profile.py`](../../Esperimenti/r00_u01_k0_lo/lexmath/integral_profile.py)
- Contratti: [`Evergreen/INTEGRAL_PROFILING_CONTRACT.md`](../../Evergreen/INTEGRAL_PROFILING_CONTRACT.md), [`Evergreen/LEXICAL_MATHEMATICAL_PROFILES.md`](../../Evergreen/LEXICAL_MATHEMATICAL_PROFILES.md)

Dialogo scientifico: *riutilizzare selettivo (tratti, non 173×UNKNOWN)* —  
[`Evergreen/SCIENTIFIC_DIALOGUE_SYMBOLIC_ORACLE_20261211.md`](../../Evergreen/SCIENTIFIC_DIALOGUE_SYMBOLIC_ORACLE_20261211.md)

## Gate LMP (non saltare)

G1 audit → G2 import → G3 profili → G4 motore → G5 matrice → G6 sintesi.  
**Non saltare G2–G4 per inseguire 100 pagine.**

## In parole semplici

Le 173 domande sono un catalogo scientifico. Per il libro servono soprattutto le porte sì/no (accordo, argomenti…). In Vocabolario: una scheda lista parole, una scheda profili su tutto ciò che è ammesso. L’elenco domande deve restare leggibile anche all’autore.
