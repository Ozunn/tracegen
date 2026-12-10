# Riproduzione R00-D01

```text
cd Esperimenti\r00_d01_biblioteca
.\venv\Scripts\python.exe run_all.py
```

Prerequisiti:
- venv con beautifulsoup4, lxml
- snapshot in `.cache/snapshots/leopardi_*.json` (già acquisiti; non richiesti nuovi download)

Solo ri-fetch (rispettare rate limit Wikimedia):

```text
# usare script di fetch con User-Agent TracegenR00D01 e backoff 429
```

Artefatti: `corpus/verified.jsonl`, `corpus/biblioteca_d01.sqlite`, `results/*`.
