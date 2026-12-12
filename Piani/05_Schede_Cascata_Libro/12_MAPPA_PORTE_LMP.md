# 12 — Mappa porte LMP (fase 2)

**Stato:** FATTO come mappa documentata + consultabile in GUI (2026-12-12).  
**Non** equivale a profili VALIDATED su ogni forma (fase 3 / gate G3).

Fonte verità campi: `Evergreen/LMP/LMP_FIELDS.json` (173).  
Mappa porte: `Evergreen/LMP/LMP_DOORS_CORE.json`.  
Servizio: `studio/services/lmp_doors.py`.  
GUI: Vocabolario → tab **Porte profilo**.

## Criterio (stato dell’arte + Tracegen)

- Unificazione / accordo (HPSG-like, PNG): tratti morfologici condivisi chiudono o rifiutano una lettura.
- OntoLex-Morph: vincoli tipizzati, non inventati.
- Soft statistico (Zipf, PMI) ≠ porta dura.
- Temi editoriali → Qualità, non Mix day-1.
- Mathematics.* → libro/preflight, non porta di forma.

## Classi

| Classe | Significato | Uso pipeline |
|---|---|---|
| ANAGRAFE | id/lemma/letture | scheda |
| DOOR_HARD_OBSERVABLE | Morph-it → morph_map oggi | Mix unificazione |
| DOOR_HARD_PARTIAL | Morph parziale | Mix se noto |
| DOOR_HARD_APPLICABLE | SI/NO/N/A obbligatorio quando pertinente | Mix quando noto |
| DOOR_HARD_WHEN_VALIDATED | solo con evidenza | Mix tipato |
| DOOR_DEFERRED | sintassi avanzata | dopo fonti |
| NOT_DAY1_DOOR | semantica ambiziosa | ricerca/Qualità |
| SOFT_PREFERENCE | ranking | Mix preferenza |
| SOFT_LAYOUT | tipografia | Libro |
| POLICY | setaccio/temi | Vocabolario / Qualità |
| BOOK_MATH | metriche | Libro |
| CATALOG_ONLY | inventario | scheda |

## Nucleo Mix day-1 (estratto)

Morfologia osservabile: `upos`, `xpos`, `gender`, `number`, `person`, `verb_form`, `mood`, `tense` (+ partial: degree, pron_type, definiteness, contraction, invariance).

Sintassi (quando VALIDATED): `argument_slots`, `subject_requirement`, `object_requirement`, `preposition_government`, `order_constraints`, `clitic_compatibility`, `transitivity`, `valency_min_max`, `infinitive_complement`, `modifier_slots`, `head_types`.

Semantica dura (quando VALIDATED): `semantic_traits`, `selectional_constraints`, `argument_role_types`.

Conteggio esatto e tabella completa: JSON `class_counts` / `doors[]`.

## Deliverable fase 2

- [x] Tabella/JSON field_id → domanda → classe → stazione → observe_path  
- [x] Nessuna UI schede-per-forma senza questa mappa (fase 3 consumerà la mappa)  
- [x] Consultabile in GUI Vocabolario  
- [x] Test `test_lmp_doors_fase2.py`  
- [x] Ledger + checklist  

## In parole semplici

Abbiamo scritto l’elenco ufficiale delle “porte” sì/no del profilo: quali contano per Mix, quali sono solo preferenza, quali vanno in Qualità. Puoi leggerlo dentro Tracegen nella scheda Porte profilo. Compilare le risposte su ogni parola è il passo successivo.
