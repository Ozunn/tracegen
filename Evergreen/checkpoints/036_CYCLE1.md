# Checkpoint 036 — ciclo 1 (acquisizione + fondazioni)

## Completato
- Contratto acquisito: `Evergreen/CONTRATTO_PIPELINE_EDITORIALE.md`
- Mandato: `Evergreen/MANDATO_036_PIPELINE_A5.md`
- Baseline: `Evergreen/BASELINE_036.md` (HEAD ce5028e, CURRENT 902C7218… invariato)
- AGENTS / CURRENT_STATUS / CONTRATTO_PRODOTTO riallineati a 036 + 7 stazioni
- Preset KDP A5 148×210 mm in `kdp_layout`
- `phrase_screening` meccanico su staging: 1027 AMMESSA_MECCANICA / 300 QUARANTENA (su 1327)
- G3: riprodotto `Ciò ancora sguardo cambia`; auto-simplify NON lo propone piu' come alias
- `exclusion_registry` + `pipelineOp` bridge
- Test: `studio.tests.test_036_g2_g3_foundation`

## Gap onesti (non PASS)
- Forme token uniche ~62 << 6000 (bound 100×60 cap1)
- Alias APPROVATO_AUTORE = 1; serve batch semantico reale (no cancellazione)
- Densita' motore 1..8 ancora distinta da 60 forme tipografiche/pagina
- Guardian indipendente, 5 viste Qualita', PDF stesso run, Must Review 036: da fare
- GUI Library non ha ancora bottone screening (servizio pronto)

## Ciclo 1b — follow-up subagenti (integrato)
- [Audit Mix](e6d39805-35d2-4222-b91c-705919e52799): 100×60 impossibile con pool ~33; densità UI era mappata male (60→motore 1)
- [Inventario lessico](1fa8cbba-7480-4de6-a863-4900307b92a4): Morph-it 405399 forme; solo blacklist binaria; fonti D01/Bilara/PD
- Fix applicati: `words_per_page` + `max_occ` + densità motore separati in Mix/UI; `editorial_classify` (0 AMMESSA auto su campione 5000)
- Test: `test_036_mix_density_align` + foundation OK

## Ciclo 1c — import batch alias [Alias semantici](b7ddcaba-79c4-471d-a6d7-0033dbecbeae)
- Import staging: 200/200; G3 alias preserva «può ancora aprirsi» (non mutilato)
- Spezza experimental_drafts: 3624 token, **775 forme uniche** (pool ruoli ~434)
- Mix produttivo: scale 8 dens2 PASS → `snap_20261211_205318_f82bfd`
- 100×60 tipografico ancora NO (serve ≥6000 forme; pool tipografico ~434)
- Report: `studio/out/run_036/alias_import_spezza_report.json`

## Prossimo ciclo
1. Scala Mix ladder + PDF snapshot staging
2. Ridurre UNKNOWN in Spezza (G4 morph)
3. Ban/restore GUI + Guardian
4. Evidenze stessa run + Must Review
