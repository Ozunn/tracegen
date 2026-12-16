# Mappa delle prove

| Criterio | Esito | Prova | Comando |
|---|---|---|---|
| 1000 id unici, testo = txt, 800/200 | PASS | `test_a` in test_closed_corpus_p001 | `python -m unittest studio.tests.test_closed_corpus_p001` |
| 40 blocchi chiusi da soli | PASS | REPORT.json summary.blocks | stesso test |
| Fusione con intrusi, senza elencare milioni di tuple | PASS della misura, FAIL della chiusura | witness in REPORT.json; prodotto via math.prod | stesso test, controllo indipendente sul blocco B01 (25 tuple) |
| Copertura massima senza intrusi = 25 | PASS | best_closed exhaustive | stesso test |
| Porta upos altera l'ammissione | PASS | summary.door | stesso test, serve Morph-it locale (non nello ZIP, circa 45 MB) |
| Frase estranea ancora accettata dalla lingua | PASS | paths.frase_estranea.ok true e tupla assente dal corpus | stesso test |
| Libreria viva e CURRENT intatti | PASS | hash prima/dopo nel test | stesso test |
| GUI: pannello, Spezza, Qualità, Libro | PASS in finestra offscreen | evidence/p001_*.png | la parte test_b |
| 100 pagine × 300 forme | NON DIMOSTRATO | density.max_forme_su_un_simbolo = 90 | REPORT.json |
| REPORT.json originale | ASSENTE | nel pacchetto c'erano solo csv, txt, mandato, contratto | input/ |

Limite: le foto sono della finestra di collaudo, non un libro certificato. Il rettangolo non è nel libro di default.
