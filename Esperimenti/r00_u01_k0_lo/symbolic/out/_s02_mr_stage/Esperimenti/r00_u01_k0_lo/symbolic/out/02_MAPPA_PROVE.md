# 02 MAPPA PROVE — S02 / 034

| Criterio | Esito | Prova | Comando | Limite |
|----------|-------|-------|---------|--------|
| G0 cancel | PASS | tests_gate0 + tests_gui_cancel | `python -m unittest symbolic.tests_gate0_s02 symbolic.tests_gui_cancel` | — |
| G0 fixture balli | PASS | morph_fixture + cross_check | same | — |
| G1 ranking | PASS lab | S02_RANKING_COMPARE.json | `python symbolic/ranking_compare_s02.py` | proxy ≠ corpus freq |
| G2 contratto | PASS | family_contract + unknown blocked | tests_s02_adversarial | — |
| G3 famiglie | PASS | S0 + S02_ADV_VFUT | verify_trace | 2/3 min |
| G4 coesistenza | PASS | S02_MIXED_BOOK.json | build_mixed_book | no biforcazioni |
| G5 GUI | PASS lab | symbolic_lab + jobs | Avvia_Tracegen.vbs | — |
| G6 audit | PASS lab | tests_s02_adversarial | unittest | held-out |
| E CURRENT | PASS | hash invariato | current_book_hash | — |

Baseline: `Must review/MustReview_R00_20261211_1309_K0_033_S01_REVC.zip`.
Diff: `DIFF_S02_034.txt`.
DB completo Morph-it escluso dallo ZIP (fixture inclusa).
