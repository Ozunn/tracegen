# Mappa prove — REV.C

| Criterio | Esito | Prova | Comando |
|---|---|---|---|
| Una frase, non tre | PASS | `read_local("A",1,1,1)` vale «La pazienza rivela un limite.» | `python -X utf8 -m pytest studio/tests/test_oracle_porte.py` |
| 160 letture, consigli 32/160 | PASS | `proof()` | stesso comando |
| 8 esempi positivi e 8 negativi | PASS | `fixture_report` | stesso comando |
| Tema nascosto nella scelta e nel PDF | PASS | il testo della scelta non contiene il tema; il manifest non ha la chiave tema | stesso comando |
| Porte non scritte | PASS | la F risponde che non è scritta; nel PDF le porte scritte sono 3 | stesso comando |
| T-PAS formale sui verbi usati | PASS_FORM | nessun UNKNOWN su questi 12 verbi | `proof()["tpas"]` |
| Tipo semantico del complemento | UNKNOWN | non mappato, non contato come superato | handover |
| 300 parole o 300 forme a pagina | NON RAGGIUNTO | massimo 13 e 13 | `proof()["diversity"]` |
| Pensiero profondo | NON CERTIFICATO | `philosophy_certified` falso | pulsante Limiti |
| Finestra scura, numeri prima della frase | PASS | `evidence/porte_frase.png` | `python -X utf8 studio/tests/grab_oracle_porte.py` |
| Libreria e CURRENT intatti | PASS | hash uguale prima e dopo | i due comandi |

Replay dallo ZIP: `python -X utf8 controlla_porte.py` dentro `replay`. Conta 160 frasi uniche e 100 pagine. Non apre la finestra.
