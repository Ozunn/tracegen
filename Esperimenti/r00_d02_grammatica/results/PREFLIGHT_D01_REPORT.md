# Preflight correttivo D01 → ingresso D02

## Decisioni editoriali (autore + supervisore)

| Fonte | Decisione |
|-------|----------|
| Tagore — Uccelli migranti (Taglialatela) | APPROVED |
| SuttaCentral — Giovanni Zappa | APPROVED_WITH_EXCLUSIONS |
| Laozi — Castellani | APPROVED_WITH_EXCLUSIONS |
| Xin Xin Ming — Heusos | QUARANTINE |

L'approvazione riguarda fonte e direzione artistica, non ogni unita OCR e non la chiusura definitiva dei diritti.

## Correzioni

### A. Tagore
- OCR 313 ≠ 326 componimenti; presenti spezzature/frammenti.
- D02 usa **11** aforismi documentalmente verificati (trascrizione numerata / OL), non l'OCR grezzo.

### B. SuttaCentral
- Conservati `bilara_segment_ids` (es. `mn19:6.1`).
- Selezione contemplativa; esclusi rituali/anatomici/narrativi non pertinenti dal pilota attivo.

### C. Laozi
- **44 record D01-F INVALIDATED** (introduzione confusa coi capitoli).
- Recuperati **8** campioni di capitoli reali da OCR selettivo (titoli + versi). Non obbligatori tutti gli 81.

### D. Heusos
- Resta in quarantena; non usato nel corpus produttivo D02.

### Core
- `productive_corpus` solo se editorial in `{APPROVED, APPROVED_WITH_EXCLUSIONS}` (+ diritti ADMISSIBLE + controlli).
- PENDING ≠ produttivo.
- Status label: DOCUMENTARY_VALID / EXPERIMENTAL_CANDIDATE / EDITORIALLY_APPROVED / PRODUCTION_ELIGIBLE / QUARANTINED / REJECTED.
- Regressioni lingua: EN mix, ebraico, greco → MIXED/NON_IT.
- Morph-it! hash registrato; dual-run due processi: identici + controlli etichette.

## Corpus pilota risultante

Vedi `PREFLIGHT_CORPUS_D02.json`: 35 letterarie + 8 fixture.
