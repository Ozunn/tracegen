# Mappa delle prove

| Criterio | Esito | Prova | Come ripeterla |
|---|---|---|---|
| verify.py in UTF-8 | PASS | stdout 800/200 | `python -X utf8 verify.py` nella cartella del pacco |
| verify.py con cp1252 | FAIL atteso | test_verify_needs_utf8_on_windows | `python verify.py` su Windows |
| PDF supervisore D1 | PASS 1000/0/0 | oracle_audit.audit_d1 | unittest test_printed_pdfs |
| PDF supervisore D3 | PASS dopo la maiuscola sulla prima parola | oracle_audit.audit_d3 | stesso test |
| PDF Tracegen D1, 43 pagine | PASS | Esperimenti/oracolo_numerico_d/stampa | stesso test |
| PDF Tracegen D3, 22 pagine | PASS | stessa cartella | stesso test |
| Pagina di etichette | PASS, niente fuori foglio | Oracolo_campione_etichette_A5.pdf | stesso test |
| Errori di chiave | PASS | zeri, somma, banche, scheda assente, id duplicato | test_frozen_choices_and_errors |
| Scala 1000 reale | PASS | 43 e 22 pagine, 79 forme sulla pagina più piena | test_scale |
| Scala 5000/10000/15000 | PASS come proiezione | etichette, non frasi; libri interi non stampati | test_scale |
| 10007 | descritto, non scelto | 1 buco stretto, oppure 93 buchi comodi | test_scale |
| 100×300 | non dimostrato | 79 e 13, non 300 | densità nel report di scala |
| GUI Windows | PASS | evidence/oracolo_d1_frase.png, oracolo_d3_prima.png, oracolo_d3_dopo.png | python studio/tests/grab_oracle_d.py |
| CURRENT | non toccato | hash uguale prima e dopo i test | test_frozen_choices_and_errors |
| Regola del libro | STOP | nessuna | decisione dell'autore |

Comando unico: `python -m unittest studio.tests.test_oracle_d`

Il test dei PDF usa PySide6 e la lettura del PDF (fitz). Non gira senza finestra grafica di Windows.
