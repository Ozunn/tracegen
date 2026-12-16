# Confronto empirico REV.3 vs PREP.2 (calib 111)

Replay sanify: `python -c "from studio.services.sanify_service import propose_sanify..." `  
oppure entry esterno: `python studio/tools/sanify_external_entry.py --input ... --out ...`

| Metrica | PREP.2 B2 | REV.3 sanify_service | Delta |
|---|---:|---:|---:|
| Exact vs ref (85) | 63 (74%) | **76 (89%)** | +13 |
| Repairable exact (69) | 48 (70%) | **61 (88%)** | +13 |
| SPLIT_WORD exact | 6/24 | **19/24** | +13 |
| false year 2026→2o26 | rischio map cifre | **protetto** (test) | fix |
| NEEDS_CONTEXT | 0 false repair spike | action NEEDS su mark | ok |

## Fix radice
- Join a **lista token** (non regex left-consume) → sblocca `do nne`.
- Digit→lettera solo con **una cifra tra lettere**; mai mappe su run numeriche/anni.
- `REPAIR` resta PROPOSE, non AUTO_SAFE silenzioso.

## Lock / eleggibilità
`alias_eligible_for_productive_pool`: Lock + REJECTED → False (test).

## Apostrofi
`rastrello_cascade`: L' / L’ unificati in `_canon_apos` / `_fold_token`.
