# Must Review — Prompt 032 REV.C (chiusura tecnica S00)

R00 PARTIAL. Nessun LOCK. Nessun S01. Famiglia invariata.

## Bloccanti chiusi

### 1 Laboratorio false PASS
- Causa: `integral_compatibility(product, product)`; sample 5; ignore esiti linguistici; `verify_trace` su FS.LEXICA globale.
- Fix: famiglia esplicita; enum completa; FAIL hard → `ok=False`; Accept formale ≠ prova linguistica; limiti computazionali.
- Caso supervisore (NEG): `ok=False`, FAIL=81.
- Caso positivo: `ok=True`, PASS=81.
- CURRENT hash invariato: `902C7218B73784F3A70BFF8392DB76DB35257FE33FE59D68CD7FCA5C016D9A1F`

### 2 Controlli residui
- `verify_morphosyntax(..., [{"status":"PASS"}])` → UNKNOWN (non PASS).
- Percorso errato su traccia parziale → FAIL.
- Preflight: N=forme distinte; dup vocab; pagine vuote; dichiarato≠stampato.
- Import annotazioni: validazione + merge; non sostituzione cieca.

### 3 Riproducibilita' e T-PAS
- Inclusi: `tpas_valence.py`, `fetch_tpas_https.py`, `tpas_s00_frames.json`, ATTRIBUTION.
- Licenza archivio Sketch Engine: **LICENSE_UNKNOWN** (FBK CC BY 3.0 ≠ UniPV CC BY-NC 4.0; zip silente).
- Fixture Morph-it: no delete preventivo; riuso se manca DB; rebuild atomico.
- OD nominale ≠ G_sem PASS.

## Debito non bloccante
Vedi `Evergreen/S00_REVC_DEBT.md`.

## Test
- `python -m unittest symbolic.tests_s00 symbolic.tests_revb symbolic.tests_revc` → 29 OK
- GUI: `app/tests/test_gui_s00_revc.py` → GUI_EVIDENCE_REVC.json

## STOP
Supervisione GPT.
