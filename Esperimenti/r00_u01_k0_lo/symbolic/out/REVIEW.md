# REVIEW — Prompt 032 / S00 Micro-oracolo simbolico

## Esito
**PARTIAL** (S00 funzionante, CANDIDATE, non certificato)

| Voce | Stato |
|---|---|
| Contratti Evergreen simbolici | PASS |
| AGENTS confronto critico + osservabilita' | PASS |
| Fixture 12 pagine / 81 prodotto | PASS |
| Preflight diversita' | PASS |
| Machine morph 81/81 | PASS |
| NEG1–NEG10 rilevati | PASS |
| Book Studio navigabile SYMBOLIC_PATH | PASS |
| Lab GUI Oracolo S00 | PASS |
| PDF A6 da CURRENT | PASS |
| Certificazione editoriale umana | UNKNOWN |
| Scala 100×60 | NOT DEMONSTRATED |
| LOCK | NO |
| R00 | PARTIAL |
| S01 | NON AVVIATO |

## Baseline
`baseline-pre-k0-032-s00` = `f3fc862b1d60d5586173381fbe7041e7c53e0ede`

## Riproduzione
```text
cd Tracegen
.venv_tracegen\Scripts\python.exe Esperimenti\r00_u01_k0_lo\symbolic\run_s00.py
.venv_tracegen\Scripts\python.exe -m unittest symbolic.tests_s00
Avvia_Tracegen.vbs
```
Book Studio: CURRENT simbolico. Sezione «Oracolo S00» per 81 tracce e NEG.

## T-PAS
Acquisito in modo sicuro via HTTPS Sketch Engine (non via form HTTP FBK):
`https://tpas.sketchengine.eu/tpas.cgi/download_archive?corpname=tpas`
Subset S00 in `data/tpas/tpas_s00_frames.json`; valenza collegata a `verify_trace`.
Licenza CC BY 3.0 — vedi `data/tpas/ATTRIBUTION.md`.

## Limiti
- Famiglia CANDIDATE; S_human tutti UNKNOWN
- PDF Helvetica (accenti possibili via latin-1 replace)
- Standalone HTML allineato a CURRENT dopo rebuild
