# Riproduzione D01-F

```powershell
cd Esperimenti\r00_d01_biblioteca
.\venv\Scripts\python.exe run_all.py
.\venv\Scripts\python.exe package_must_review.py
```

Prerequisito Morph-it!:
- File: `Esperimenti/r00_lingua/.cache/current_version/morph-it_048.txt`
- Vedi `Tracegen_core/vendor/MORPHIT_INSTALL.md`
- Modulo proprietario incluso: `Tracegen_core/vendor/morph_it.py`

Artefatti:
- `Biblioteca/ITALIAN_LIBRARY/ITALIAN_LIBRARY.jsonl`
- `results/REVIEW_ITALIAN_LIBRARY.html`
- `results/SOURCE_REGISTRY.json`
- `results/EDITORIAL_DECISIONS.csv`
- `results/BONIFICA_D01F.json`
- `results/INGESTION_SPIKE_REPORT.json` (`dual_run_full_canonical_match`)
