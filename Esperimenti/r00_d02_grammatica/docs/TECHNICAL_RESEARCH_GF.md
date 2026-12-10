# Ricerca tecnica D02 — Grammatical Framework / RGL italiana

## Fonti consultate

- https://www.grammaticalframework.org/
- https://www.grammaticalframework.org/doc/
- https://www.grammaticalframework.org/lib/doc/rgl-tutorial/index.html
- https://www.grammaticalframework.org/lib/doc/synopsis/index.html
- https://github.com/GrammaticalFramework/gf-rgl
- https://www.grammaticalframework.org/lib/src/italian/
- https://universaldependencies.org/it/
- https://parli.di.unito.it/resources_en.html

## Decisioni

| Componente | Scelta | Motivo |
|------------|--------|--------|
| GF | 3.12 portable `gf.exe` in `r00_lingua/gf/core` | Offline, Windows, no Docker |
| RGL | `gf-rgl-20260403/alltenses` | SyntaxIta / ParadigmsIta |
| Approccio | Abstract `TracegenGram` + concrete `TracegenGramIta` con `mkCl/mkNP/mkVP/...` | Non ripetere `np ++ vp` |
| Morphologia | Morph-it! 048 | Offline, licenza CC-BY-SA 2.0 |
| T-PAS / UD treebanks | Non scaricati in questo ciclo | Licenze/commerciali da verificare; non necessari al minimo D02 |
| LLM / parser neurali | Esclusi | Contratto Tracegen |

## Risultati empirici GF

- Compilazione PGF: OK (`TracegenGram.pgf`).
- Linearize `u1`: `il tempo cura le ferite`.
- Parse della stessa frase: albero `UtterS ...` / `u1`.
- Controesempi `il ogni tempo cura`, `i sogni apre ...`: parser failed (atteso).
- Limite RGL: linearize di `aprire` plurale produce `apriscono`; parse di `aprono` fallisce → **UNKNOWN di copertura**, non prova di errore italiano.

## Distinzioni obbligatorie

PASS / FAIL / UNKNOWN / TIMEOUT — un mancato parse non e' automaticamente errore grammaticale.

## Occorrenze stampabili

Allineamento concettuale a UD: `nell'acqua` = una printed_form, componenti ADP+DET+NOUN interne. Vedi `morph/occurrence_model.py`.
