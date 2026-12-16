# Mappa delle prove

| Criterio | Esito | Prova | Limite |
| --- | --- | --- | --- |
| 625 frasi locali, 500 e 125 | PASS | `test_oracle_d4_revb` | Dopo la correzione di «presuppone» |
| 25 frasi con «non presuppone» | CORRETTE | voce sostituita da «non obbliga a» | Il file del supervisore resta com'era |
| Incroci fra famiglie | NON TUTTI INVALIDI | esempi nel servizio | Alcuni si leggono, altri no |
| 100 pagine | PASS sulla mappa | PDF in `stampa/` | 19 lettere senza frasi |
| Circa 300 parole a pagina | NON SUL PILOTA | pagine A–E corte | 300 parole sciolte entrano a 10 pt, 300 etichette no |
| 2000 forme | NON RAGGIUNTO | 129 contro 519 di D4 | MATTR50 non basta a dirlo ricco |
| Schede profilo | PASS come misura | 106 osservate, 5 sconosciute | Non provano la tripla |
| Finestra scura, parole dopo i numeri | PASS | `evidence/revb_scelte.png` e `revb_frase.png` | Un solo gesto, non un gruppo di lettori |
| Famiglia adottata | NO | bandiera `adopted` falsa | STOP dell'autore |
| Libro corrente | INTATTO | hash prima e dopo |  |

Comandi: `python -X utf8 -m pytest studio/tests/test_oracle_d4_revb.py` e, nello zip, `python -X utf8 controlla_revb.py`.
