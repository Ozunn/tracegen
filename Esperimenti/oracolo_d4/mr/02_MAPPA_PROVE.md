# Mappa delle prove

| Criterio | Esito | Prova | Come rifarla | Limite |
| --- | --- | --- | --- | --- |
| PDF del supervisore: 100 pagine, 4200 voci, 0 errori | PASS, già rieseguito in questa sessione | `replay/supervisore/verify_print.py` | `python -X utf8 verify_print.py` dentro quella cartella | Non giudica il senso. Chiede PyMuPDF. |
| PDF di Tracegen: stesse 4200 voci, lette dal foglio | PASS | `studio/services/oracle_d4_audit.py` e `replay/tracegen/controlla_tracegen.py` | `python -X utf8 -m pytest studio/tests/test_oracle_d4.py` | Il foglio è A5 a punti interi. Corpo 10,25. |
| Tre numeri, niente somma | PASS | `oracle_d4.read_choice` | Il test rifiuta un numero messo nella sezione sbagliata |  |
| 80/20 sulle chiavi | PASS | `proof()` e la rilettura del PDF | 2 160 000 000 e 540 000 000 | È l'intenzione scritta nel frammento, non un lettore vero |
| Numeri mescolati, dizionario crescente | PASS | teste 0153, 1664, 3430; pagine 19–100 | Finestra D4, prima schermata di ogni sezione |  |
| Parole nascoste finché non si cerca | PASS | `evidence/oracolo_d4_scelte.png` poi `oracolo_d4_frase.png` | `python studio/tests/grab_oracle_d4.py` | Serve Windows e la finestra vera |
| Tema scuro | PASS | le stesse immagini |  | Il PDF è carta chiara, come un libro |
| 300 numeri sul video | PASS, più fitti | `evidence/oracolo_d4_foglio300.png` | Bottone «300 come il libro» | Sul video si sfoglia. Sul foglio sono 300 per pagina |
| 150 numeri a pagina | MISURATO | `measure_pages(68)` nel test | Entra a 9,75 punti | Circa 386 parole a pagina, fuori dalla fascia 316–325 |
| Circa 300 forme diverse a pagina | NON DIMOSTRATO | manifest: minimo 94, massimo 132 |  | Le parole stampate sono 316–325. Non sono 300 forme diverse |
| Compatibilità universale | NON DIMOSTRATA | 5 coppie su 1 800 000; esempio 415, 1501, 3538 | `oracle_d4_lang.echoes` | Il pezzo di mezzo non è stato giudicato frase per frase |
| Lotto curato 80 | PASS sul meccanico | `curated()` | 64 e 16, zero parole di contenuto in comune | Non è oro e non è il libro |
| Pilota 15 000 | PASS in memoria | `test_pilot_stays_on_disk` | Non riscrive il CSV | È un altro modello, più piccolo |
| Libro corrente intatto | PASS | `current_hash` prima e dopo test e finestra |  |  |

Il CSV da 15 000 combinazioni non è nello ZIP: pesa circa 2 MB e il test non ha bisogno di riscriverlo. Sta nel pacchetto del supervisore, in `Esperimenti/oracolo_d4/pacco_supervisore/pilot_15000/`.

Non c'è un diff di git in questo pacchetto. Il lavoro non è stato committato. I sorgenti nuovi sono in `sources/`.
