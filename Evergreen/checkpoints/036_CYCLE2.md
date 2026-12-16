# Checkpoint 036 — ciclo 2 (espansione + Guardian + fronte Mix)

## Patrimonio (staging `studio/data_staging_036`)
- Import PD: Tagore +1786, Castellani +11276 frasi (diritti ADMISSIBLE registry D01)
- Screening: 8082 AMMESSA_MECCANICA / 6307 QUARANTENA (su ~14k)
- Alias identity short + batch agente: forme uniche **5535**; pool ruoli Mix ~**2700**
- UNKNOWN morph ancora alto (~15k occorrenze) — debito G4

## Produttivita' Mix (onesta)
| Target | Esito |
|---|---|
| 100×60 tipografico, max_occ=1 | NO (serve ≥6000; pool~2700) |
| 100×60 tipografico, max_occ=5 | bound globale OK (1200≤2700) ma **motore max 8 forme/simbolo** → libro 100×60 **non costruibile** |
| Fronte engine dens=2 mono-famiglia | **64 pagine** snapshot PARTIAL + PDF A5 |
| 8p dens2 bal50 | PASS (ciclo 1c) |

PDF: `studio/out/run_036/proto_A5_staging_max.pdf` (64p, sperimentale, non certificato)

## Guardian / ban / provenienza
- `guardian.py`: snapshot_gone FAIL; drift mix OBSOLETO; book check PASS su snapshot presente
- Ban forma → token↓ → pipeline stale (Guardian PARTIAL) → restore → token ripristinati
- `provenance.trace_form`: sorgente→alias→token→(pagine se in snapshot)
- Test: `test_036_guardian_provenance` 

## GUI stessa run (corretto)
- Prima run invalida: `bridge.setStation` non aggiornava `win.station` → 7 PNG identici Vocabolario
- Run valida `run036_20261211_195813`: 9 PNG distinti + PDF 64p stesso snapshot + actions.jsonl
- Path: `studio/out/run_036/gui_evidence/` ; screens_ok=true; guardian PASS

## Non fatto (resto mandato)
- Qualita' 5 viste complete
- Portable rebuild HEAD
- Must Review v2 ZIP 036
- 100×60 come prodotto: richiede nuovo contratto densita' **oppure** patrimonio+motore diversi; rettangolo solo studio
