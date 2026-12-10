# Spike R00 — ricerca preliminare

Ambiente isolato per prove matematiche e linguistiche. Non e il motore Tracegen.

## Riproduzione

```text
Esperimenti\r00_spike\venv\Scripts\python.exe run_all.py
```

Oppure, dopo aver ricreato il venv:

```text
python -m venv venv
venv\Scripts\python.exe -m pip install -r requirements.txt
venv\Scripts\python.exe run_all.py
```

Dipendenze pinate in `requirements.txt` e provenienza in `provenance.json`.
La cartella `venv/` e `.cache/` restano locali e non vanno in Must review.

## Artefatti

- `results/exp_structure.json` — baseline v0.2, lineare/circolare, stop
- `results/exp_linguistics.json` — famiglie, locale vs globale, negativi
- `results/exp_symbolic.json` — DFA, Z3, Hypothesis, anti-tautologia
- `results/summary.json` — esito aggregato

## Limite

Nessuna certificazione di qualita editoriale. Nessuna acquisizione corpus R01.
