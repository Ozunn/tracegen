# Riproduzione D02-C

## Baseline
- Git tag: `baseline-pre-d02c`
- Commit: registrato in `results_c/BASELINE.json`

## REVIEW_FIXTURE
```powershell
cd Esperimenti/r00_d02_grammatica
$env:TRACEGEN_PROFILE='REVIEW_FIXTURE'
$env:TRACEGEN_MORPHIT_PATH=(Resolve-Path 'fixtures\morph_it_mini.txt').Path
# NLTK se assente:
python -m pip install --target vendor\nltk_pkg nltk==3.9.1
python verifier/run_regressions_c.py
python mutations/systematic.py
python grammar_library/composition_matrix.py
```

Include nello ZIP: `portable/tokenize.py`, `portable/morph_it.py`, fixture, GF sources/PGF, verifier.

## FULL_RESOURCE
```powershell
$env:TRACEGEN_PROFILE='FULL_RESOURCE'
Remove-Item Env:TRACEGEN_MORPHIT_PATH -ErrorAction SilentlyContinue
python analyze/literary_parse_c.py
python gf/gf_generate_batch.py
```

Richiede Morph-it! integrale e `gf.exe` + RGL.
