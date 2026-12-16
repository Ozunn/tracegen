# Mappa delle prove — REV.F

| Criterio | Esito | Prova | Come rifarla |
|---|---|---|---|
| Il gruppo nominale non è un predicato | PASS | `Il ricordo` e `Il volto` funzione nominal | `pytest studio/tests/test_oracle_porte_revf.py` |
| I cinque controesempi non passano | PASS | `porta_A_revf_verifica.json` campo counterexamples | stesso test |
| Tutti gli incroci, non un campione | PASS | 21924 giudizi, FAIL 0, UNKNOWN formale 0 | `python -X utf8 Esperimenti/oracolo_porte/replay/controlla_revf.py` |
| Testi distinti uguali agli incroci | PASS | 21924 = 21924 | stesso comando |
| Hash dello snapshot | PASS | `9b6097415fbbe79d88643771462cb256885a80725f03b4b3f251b401e606b180` | file `serbatoio/porta_A_100.json` |
| PDF uguale allo snapshot | PASS | le tre pagine della porta A contengono gli stessi pezzi | test `test_pdf_prints_that_same_snapshot` |
| Finestra scura, stessa frase | PASS | `evidence/porte_candidati.png`, candidati 1/1/1 | `python -X utf8 studio/tests/grab_oracle_porte.py` |
| Senso verificato | NON RAGGIUNTO | semantic_pass = 0 | verifica json |
| 300 forme | NON RAGGIUNTO | 109 forme, 205 parole | verifica json, diversity |
| Nessun CURRENT / LOCK | PASS | report approved, lock, current, philosophy tutti false | snapshot |

Il patrimonio non è stato riletto dal PDF. Il vecchio estratto `prototipo_dal_pdf.jsonl` resta sul disco e non è più usato.

Le schede T-PAS non sono nel pacchetto. Restano nel file locale già autorizzato. Senza quel file il controllo non può dire che un argomento regge, e non deve trasformare l'assenza in un successo.
