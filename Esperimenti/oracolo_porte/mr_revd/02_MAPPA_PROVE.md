# Mappa delle prove

| Criterio | Esito | Prova | Limite |
| --- | --- | --- | --- |
| Un terzetto sbagliato fa uscire un pezzo | Misurato | `test_one_bad_triple_cannot_keep_every_fragment` e `replay/controlla_revd.py` | Non è una prova universale del serbatoio intero |
| «rivela.» senza oggetto non passa | Misurato | `test_door_b_requires_the_object` | Vale per il predicato controllato, non per ogni frase italiana |
| Parole dei pezzi distinte dai numeri | Misurato | manifesto pagina 30: parole dei pezzi 368, elementi stampati di più | Il testo estratto dal PDF conta anche numeri e titoli |
| Numeri mescolati e pagina indicata | Misurato | scelta della lettera A, «pagina 29» | Le porte non scritte dicono «non scritta» |
| Non è 80/20 | Misurato | `rapporto_porte.json`: 19,61% consigli sulle frasi accettate | La porta A grande è solo riflessione |
| 100 pezzi per simbolo | Misurato | `serbatoio/porta_A_100.json`, un milione di incroci, zero errori | Una porta sola. Le altre no |
| 300 parole dei pezzi | Parziale | pagine 29 e 30 sopra; pagina 31 a 280 | 40 oggetti più lunghi non hanno retto |
| 300 forme | Non raggiunto | forme sotto 300 su ogni pagina | Non va dichiarato |
| Senso | Non certificato | il verdetto in finestra lo dice | Nessuna certificazione filosofica |
| Zip dei 6700 | Assente | si è letto il PDF del prototipo, 6700 righe | Non è un corpus approvato |

Comandi, dalla cartella del progetto:

`python -X utf8 -m pytest studio/tests/test_oracle_porte_revd.py studio/tests/test_oracle_porte.py`

Dentro `replay`, dopo aver estratto lo ZIP:

`python -X utf8 controlla_revd.py`
