# Registro dipendenze — R00-lingua

| Strumento | Versione | Fonte | Licenza | Windows | Portable | Prova | Limite |
|---|---|---|---|---|---|---|---|
| Python | 3.11 | python.org | PSF | si | venv locale | run_all | — |
| Morph-it! | 0.48 | PARLI/UniTO | LGPL / CC BY-SA 2.0 | si | cache lab | analyze+fold | redistribuzione dati da valutare |
| Grammatical Framework | 3.12 | gf-core release Win | GPL/LGPL componenti | si | gf.exe in lab | linearize/parse TraceMini | non parser universale IT |
| GF RGL | 20260403 | gf-rgl zip | BSD/LGPL (RGL) | si | gfo precompilati | LangIta.gfo presente | copertura != aforismi |
| pgf (pip) | — | PyPI | — | FAIL | no | build C assente | blocker runtime C |
| OR-Tools | 9.14.6206 | PyPI | Apache-2.0 | si | venv | import ok | non usato come giudice G1 |
| NetworkX / Z3 / automata | lab precedente | r00_lab | BSD/MIT | si | venv lab | storici | non ripetuti qui |
| cvc5 / NuSMV | — | docs | — | non installati | — | studio | binari esterni |
| UD treebank IT | — | UD | spesso NC | — | — | solo audit licenze | esclusi da prodotto commerciale |
| T-PAS | — | FBK | da chiarire | — | — | non scaricato | gate commerciale |
| Corpus Giusti OCR | 1853 PD | Internet Archive | pubblico dominio opera | si | cache | 300 record | OCR full non in ZIP review |

Venv, cache Morph-it completa, binari GF e OCR pesanti: esclusi dallo ZIP Must review.
