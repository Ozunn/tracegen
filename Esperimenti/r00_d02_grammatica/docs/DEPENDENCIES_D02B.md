# Dipendenze D02-B

## Grammatical Framework
- Binary: `Esperimenti/r00_lingua/gf/core/gf.exe`
- RGL: `gf-rgl-20260403/alltenses` (include BeschIta.gfo, ParadigmsIta.gfo)
- Uso: `GF_LIB_PATH=<alltenses> gf -make TracegenGramIta.gf`
- Paradigma aprire: `mkV (aprire_102 "aprire")` via BeschIta
- Artefatto: `gf/TracegenGram.pgf`

## Morph-it!
- Versione 048 — vedi `MORPHIT_REPRO.md`
- SHA256: `705da3220c8b7dafa0731f057303da0c474efe248abe6d7ae331d1e470fd55fa`

## NLTK (Feature Grammar)
- Versione: 3.9.1
- Installazione isolata:
```powershell
python -m pip install --target Esperimenti\r00_d02_grammatica\vendor\nltk_pkg nltk==3.9.1
```
- Usato: `FeatureGrammar`, `FeatureEarleyChartParser` (niente modelli neurali/statistici NLTK)
- Licenza: Apache 2.0

## Architettura raccomandata
GF (generazione/parsing RGL) + Feature Grammar NLTK (verifica indipendente accordi/struttura) + Morph-it! (letture morfologiche).
