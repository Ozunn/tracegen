# ANTI_SHORTCUT_AUDIT — D02-C

## Motore decisioni
`verifier/g1_engine_c.py` → coverage → allomorphy articoli → FeatureEarleyChartParser.

## Assenze verificate
- Nessuna blacklist/whitelist di frasi nel motore.
- Nessuna regex sui controesempi del benchmark.
- Nessun PASS/FAIL hardcoded per testo.

## Ammesso
- `DET_TABLE`, `PREP_ART`, `valency/frames.jsonl` (frame multipli).
- Regole allomorfia in `articles/allomorphy.py`.
- Morph-it! / fixture stesso formato.

## Fixture
Solo in test (`run_regressions_c.py`) e documentazione.
