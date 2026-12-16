# 01 HANDOVER TEMP — S01 REV.C

## Stato iniziale vs finale
REV.B: autonomia senza seed ma ranking alfabetico (dici/anzi/afre/albe); valenza = blacklist; GUI micro-gate sul thread UI; preview truncata; retry = max_new.
REV.C: scan stratificato + familiarity_proxy vs alpha_poly; PASS valenziale solo con evidenza positiva documentata; matched form/lemma coerenti; retry budget 40; GUI worker+cancel+preview navigabile di tutte le pagine.

## Architettura (semplice)
Morph-it → candidati (A guidata / B autonoma) → ranking → cross_check prodotto → valence_rules → tracce S01 sperimentali. CURRENT non toccato.

## Percorsi
- symbolic/freq_rank.py, candidate_search.py, expansion_s01.py, valence_rules.py, verify_trace.py
- app/views/symbolic_lab.py + symbolic_lab_jobs.py, s01_actions.py
- Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md

## Ricerca
CoLFIS: download gratuito, licenza formale assente → LICENSE_GAP, non produttivo. Proxy familiarita' da conteggio forme lemma Morph-it.
PAROLE-SIMPLE-CLIPS: CC BY-SA 4.0 su CLARIN ma SQL ~20MB; non acquisito in questo ciclo (valenza coperto da regole originali documentate).
T-PAS: resta LICENSE_UNKNOWN / non produttivo.

## Criteri
GATE A–E: vedi checks.json e 02_MAPPA_PROVE.
Editoriale: UNKNOWN_NOT_CERTIFIED.

## Autoaudit avversariale
Corretti blocker: compatible vs UNKNOWN valenza; ok_machine/ok_valence_documented; merge target_path; editorial_tags; import GUI via merge_editorial; ranking_comparison in dettaglio ricerca.

## Controesempi residui
Ranking proxy ≠ frequenza corpus reale (CoLFIS). Lista OD positiva non e' grammatica italiana completa. Scan stratificato ≠ esaustivo globale.

## Cosa contestare
Adeguatezza lista TRANSITIVE_OD_EVIDENCE; bias residuo dello stratified scan; qualita' editoriale di salutari/occasionali.
