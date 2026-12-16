# Checkpoint S02 — Prompt 034

Aggiornato: 2026-12-11

## GATE 0 — consolidamento S01
- Stato: **PASS laboratorio**
- Cancel: `CANCELLED` (no KeyError `square`, no commit parziale)
- Fixture: `balli` presente; compatible=False con UNKNOWN valenza
- Scan: `stratified_prefixes(26)` = a–z
- GUI cancel: JobWorker emette CANCELLED, CURRENT e report invariati
  (`symbolic.tests_gui_cancel`)
- Prove: `symbolic.tests_gate0_s02` + `symbolic.tests_gui_cancel`

## S02 — motore multifamiglia
- Stato: **tecnico laboratorio** (non certificato; no LOCK)
- Famiglie: `S0_SUPERVISOR_V2S_ADJFP` (path A) + `S02_ADV_VFUT_ADJ_N` (path B)
- Contratto: `family_contract.py` — schema ignoto = UNKNOWN/BLOCKED
- Coesistenza: `coexistence.py` → `S02_MIXED_BOOK.json`
- Ranking: confronto alpha_poly / paradigm_breadth / editorial_filter
  (`S02_RANKING_COMPARE.json`); paradigm ≠ frequenza corpus
- GUI: scelta famiglia, libro misto, preview con miniatura/percorso
- R00 resta PARTIAL. S03 non aperta.

## Invarianti
CURRENT protetto; max 399 righe/sorgente; Windows portable; no LLM runtime.
