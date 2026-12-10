# R00 lab — ampliamento sperimentale

Laboratorio modulare (non motore produttivo).

## Riproduzione

```text
Esperimenti\r00_lab\venv\Scripts\python.exe run_all.py
```

`run_all.py` fallisce se le proprieta dichiarate non reggono.

## Moduli
- `model.py` — page/occ/surface/lemma/funzioni + navigazione
- `acceptors.py` — G1/G2/G3; accordo solo soggetto-verbo
- `enum_nav.py` — enumerazione con memoria occorrenze
- `verify_indep.py` — DFA da regola, Z3 nativo, anti-tautologia
- `fixtures.py` — libri mini + pilota concetti
- `exp_core.py` — E01–E13 raggruppati + prova 1944

## Output
`results/exp_core.json`, `results/summary.json`, `results/matrix_E01_E13.md`
