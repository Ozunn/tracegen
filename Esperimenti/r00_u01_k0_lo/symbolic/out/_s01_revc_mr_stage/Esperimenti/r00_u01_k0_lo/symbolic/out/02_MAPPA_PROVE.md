# 02 MAPPA PROVE — S01 REV.C

| Criterio | Esito | Prova | Comando | Limite |
|----------|-------|-------|---------|--------|
| A scoperta autonoma | PASS | S01_EXPANSION_REPORT auto_new | `python -m unittest symbolic.tests_s01_revc` | scan non globale |
| A ranking confronto | PASS | ranking_comparison in candidati | search_all_roles | proxy Morph-it |
| B valenza positiva | PASS | valence_rules + tests | check_od_frame(sei/dormi/meriti) | copertura parziale |
| B morph coerenza | PASS | tests matched_form_mismatch | verify_morphosyntax | — |
| C espansione 4x4 | PASS | product 256/256 | micro_gate_s01 | sperimentale |
| D GUI | PASS | GUI_EVIDENCE_S01.json + png | `python app/tests/test_gui_s01.py` | — |
| E CURRENT | PASS | hash invariato | current_book_hash | — |
| E regressioni S00 | PASS | tests_s00/tests_revc | unittest | — |

Baseline: `Must review/MustReview_R00_20261211_1245_K0_033_S01_REVB.zip` sha `4FAE5A279AA599664FC9197F8B74EEE786037D2E368CED79304EB0518AB05EB2`.
Diff: `DIFF_S01_REVC.txt`.
Esclusi (su richiesta): morphit_048.sqlite completo; cache; trascrizioni chat; ZIP storici oltre README.
