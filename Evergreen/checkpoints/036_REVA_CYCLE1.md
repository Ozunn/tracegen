# Checkpoint 036 REV.A — ciclo 1

## Fatto
- Addendum registrato: `Evergreen/MANDATO_036_REVA_ADDENDUM.md`
- Causa certa max_occ: `distinct_combos` via itertools ripeteva il primo elemento (controesempio 26/27)
- Nuovo `mix_allocator.py` (sliding window + greedy cap)
- `layout_verifier.py` indipendente
- Rimosso `DENSITY_MAX=8` artificiale; Mix UI densita' fino a 80
- `mix_engine` / `mix_feasibility` sotto 399 righe
- Guardian: rifiuta `duplicate_page_id`; non si fida di `book_valid` produttore
- Test: `test_036_reva_allocator.py` + regressioni 036 → 11 PASS
- Fixture astratta GPT 100x60: LAYOUT_VALID, freq esatta 5, 1200 forme

## In corso (subagenti)
- PDF clipping causa/fix
- Diritti quarantena + screening

## Non fatto
- Scala linguistica conforme
- Pilota alias 100
- Must Review autosufficiente
- OR-Tools (non necessario se costruttivo basta)
