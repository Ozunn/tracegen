# Comandi esatti di riproduzione — D02

Working directory: `Esperimenti/r00_d02_grammatica`

```powershell
# 1) Morph-it! (se assente: docs/MORPHIT_REPRO.md)
python tools/hash_morphit.py

# 2) Laboratorio completo
python run_lab_d02.py

# Oppure moduli:
python build_pilot_corpus.py
python gf/compile_and_probe.py
python gf/generation_experiment.py
python morph/occurrence_model.py
python grammar_library/build_grammar_library.py
python analyze/analyze_pilot.py
python benchmark/build_benchmark.py
python verifier/g1_verifier.py
python verifier/run_benchmark.py
python tools/dual_run_compare.py
```

Variabile GF:

```powershell
$env:GF_LIB_PATH = Resolve-Path ..\r00_lingua\gf\rgl\gf-rgl-20260403\alltenses
```

Artefatti chiave in `results/`:
- `GF_COMPILE.json`, `GF_PROBE.txt`, `GENERATION_CONTROLLED.json`
- `G1_REGRESSION.json`, `G1_BENCHMARK.json`
- `MORPHIT_HASH.json`, `DUAL_RUN_COMPARE.json`
- `PREFLIGHT_CORPUS_D02.json`, `PILOT_MORPH_SUMMARY.json`
