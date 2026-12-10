# CURRENT STATUS — 10/12/2026 — R00-D01 (PARTIAL, attende supervisione)
**R00 in corso. NON COMPLETATA. Contratto NON congelato. R01 NON avviata. D02 NON iniziato.**

## Suddivisione interna R00 (non roadmap)
D01 Biblioteca · D02 GF/G1 · D03 Semantica · D04 Prefissi · D05 Sintesi/micro-libro · D06 Conclusioni.

## Mandato attuale
**Solo D01** — biblioteca autentica e acquisizione deterministica.

## Verdetto supervisione precedente (PROMPT 003)
Corpus `r00_lingua` **INVALIDATED**: OCR a righe senza unità proverbiali (paratesti inglesi/prefazioni). Artefatto storico conservato; statistiche non propagabili.

## Evidenze D01 (`Esperimenti/r00_d01_biblioteca`)
- Pipeline modulare: registry → snapshot cache MediaWiki → adapter Leopardi → normalize NFC → validate → dedupe → rights → JSONL/SQLite.
- Fonte usata VERIFIED: **Pensieri (Leopardi)** su it.wikisource (qualità 100%), 111 unità I–CXI.
- Giusti/Gotti Wikisource: trascrizione incompleta (~25%) → **RESTRICTED**, non in VERIFIED.
- Crusca proverbi-italiani.org: **UNKNOWN**, non acquisita.
- Benchmark: 6 controesempi OCR review tutti non-VERIFIED; FP=0 sui negativi; held-out positivi TP=6.
- Provenienza 100% sui VERIFIED (URL, revid, locator, hash snapshot).
- `run_all.py`: EXECUTION_SUCCESS + PROPERTY_PASS.
- Direzioni R00 precedenti (E01–E13, CEGIS, Pareto, matrice, ancore, prefissi OPEN/CLOSED/DEAD/UNKNOWN) **conservate** nei documenti; non sviluppate in D01.

## Prossimo passo
Supervisione GPT su Must review D01. Nessun auto-GO. Nessun D02.
