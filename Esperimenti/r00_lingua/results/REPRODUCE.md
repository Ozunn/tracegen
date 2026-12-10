# Comandi di riproduzione — R00-lingua

Ambiente: Windows, Python 3.11, venv gia creato in `Esperimenti/r00_lingua/venv`.

```text
cd Esperimenti\r00_lingua
.\venv\Scripts\python.exe run_all.py
```

Script singoli (stesso cwd):

```text
.\venv\Scripts\python.exe math_dp.py
.\venv\Scripts\python.exe build_corpus.py
.\venv\Scripts\python.exe g1_sequence.py
.\venv\Scripts\python.exe benchmark_g1.py
.\venv\Scripts\python.exe prefixes.py
.\venv\Scripts\python.exe g2_g3.py
.\venv\Scripts\python.exe gf_spike.py
.\venv\Scripts\python.exe cegis_real.py
.\venv\Scripts\python.exe microlibro.py
```

Prerequisiti locali non nello ZIP: `gf/core/gf.exe`, cache Morph-it `.cache/current_version/morph-it_048.txt`, eventuali OCR in `.cache/` per ricostruire il corpus (script `build_corpus.py`).

Assert chiave in `run_all.py`: math match supervisore; benchmark CE GPT ok e FP=0; corpus>=100; CEGIS cambia candidato e verify_ok finale.
