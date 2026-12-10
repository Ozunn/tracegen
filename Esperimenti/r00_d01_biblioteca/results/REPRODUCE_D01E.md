# Riproduzione D01-E

```powershell
cd Esperimenti\r00_d01_biblioteca
.\venv\Scripts\python.exe run_all.py
```

Oppure passi singoli:

```powershell
.\venv\Scripts\python.exe freeze_dhp_snapshot.py
.\venv\Scripts\python.exe build_d01d_source_library.py
.\venv\Scripts\python.exe test_contract.py
.\venv\Scripts\python.exe test_d01d_integrity.py
.\venv\Scripts\python.exe build_translation_queue.py
.\venv\Scripts\python.exe Tracegen_core\run_ingestion_spike.py
.\venv\Scripts\python.exe Tracegen_core\test_ingestion.py
.\venv\Scripts\python.exe Tracegen_core\build_review_italian.py
.\venv\Scripts\python.exe package_must_review.py
```

Artefatti chiave:
- `Tracegen_core/out/ITALIAN_CORPUS.jsonl`
- `results/REVIEW_ITALIAN_CORPUS.html`
- `results/TRANSLATION_QUEUE.jsonl`
- `results/CHATGPT_EXPORT_LOT_001.jsonl`
- `results/INGESTION_SPIKE_REPORT.json` (`dual_run_hash_match`)

Nota: `spike_translate_d01d.py` e' uno stub DISCONTINUED (exit 2).
