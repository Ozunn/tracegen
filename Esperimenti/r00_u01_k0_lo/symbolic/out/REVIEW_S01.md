# REVIEW S01 — Prompt 033 REV.B

**R00 PARTIAL. Nessun LOCK. S02 chiusa. Libro non certificato.**

## Verdetto laboratorio
- Gate automatico = **ricerca autonoma (B)** senza `SEED_FORMS` / preferenze parola.
- Modalità **A guidata** conservata (seed preferiti se lock+cross ok).
- Espansione autonoma dimostrata: `dici` / `anzi` / `afre` / `albe`
  - via = `tag_scan_ordered` (non `seed_lookup`)
  - matched_readings pertinenti ai ruoli (VER.ind.pres.2s, ADV, ADJ.pos.f.p, NOUN-F:p)
- Prodotto sperimentale 4×4 = **256/256 PASS_MACHINE**; CURRENT invariato.
- Qualità editoriale: **UNKNOWN** umana; esempi deboli possibili (es. `afre`).

## Livelli (non confondere)
| Livello | Ruolo |
|---------|--------|
| PASS_FORMAL | percorso + famiglia |
| PASS_SCHEMA | lucchetto Morph-it + morfosinassi tratti |
| valence | regole OD S01 (PASS/FAIL/UNKNOWN) |
| semantic_editorial | scala S0–S3 umana |
| PASS_MACHINE | macchina formale+schema (+valenza non FAIL) ≠ linguistica integrale |

## Correzioni REV.B
1. Autonomia vs seed separati; confronto guidata/autonoma nel report.
2. `cross_check`: prodotto completo o `BLOCKED` (niente `[:3]`).
3. `verify_morphosyntax`: tratti ROLE_SPECS sulle matched (no fake PASS su NOUN ovunque).
4. Valenza produttiva = `valence_rules` (non LICENSE_UNKNOWN).
5. GUI: corpus S00/S01, worker, preview, export, famiglia corretta.
6. ID stabili `tr_*`; merge rifiuta surface mismatch prima di mutare.
7. Fixture aggiornata; DIFF reale; **un solo ZIP** in Must review/.

## Controesempi
- `dormi … occasioni` → valence FAIL → overall FAIL (non PASS linguistico completo).
- Quarta forma incompatibile su rombo → cross `compatible=False`.
- Evidenze con tag sbagliati → morphosyntax non PASS.

## STOP
Attendere supervisione GPT. Non aprire S02. Non dichiarare LOCK.
