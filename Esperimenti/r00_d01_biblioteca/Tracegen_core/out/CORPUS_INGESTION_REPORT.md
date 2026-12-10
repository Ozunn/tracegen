# CORPUS_INGESTION_REPORT
## Sintesi
- Record corpus: **111**
- Dual-run hash match: **True**
- Offline / no LLM: **True** / **True**
- Gates: `{"ACCEPT_CANDIDATE": 102, "QUARANTINE_LANGUAGE": 4, "QUARANTINE_DUPLICATE": 1, "QUARANTINE_RIGHTS": 3, "QUARANTINE_LANGUAGE_UNKNOWN": 1}`
- Language status: `{"ITALIAN_COMPATIBLE": 106, "NON_ITALIAN": 3, "MIXED_LANGUAGE": 1, "LANGUAGE_UNKNOWN": 1}`

## Bucket review
- A. Testi italiani gia disponibili (AUTHOR_SUPPLIED / import): 5
- B. Traduzioni dell'agente: 92
- C. Fixture / benchmark: 16
- D. Quarantena: 9
- E. Esclusi / non ACCEPT: 0

## Pipeline
IMPORT -> SCHEMA -> LANGUAGE -> NORMALIZE -> SEGMENT -> DEDUPE -> MORPH -> GATE

## Nota
Le traduzioni agente restano PENDING_EDITORIAL_REVIEW.
