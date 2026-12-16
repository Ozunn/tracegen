# Alias B001.01 — prima ondata GPT, 15 dicembre 2026

Stato: AI_PROPOSED / staging. 122 riscritture originali da 135 record sorgente; 106 riflessioni e 16 consigli. Non è il lotto B001 completamente revisionato. Il registro copre tutti i 928 ID: i 759 PENDING_REVIEW non sono giudicati; 24 DEFER_CONTEXT e 10 EXCLUDED_THIS_WAVE sono decisioni preliminari motivate, non cancellazioni. Le 122 riscritture sono selezionate fra Tagore, Leonardo e Guicciardini. Leopardi non è ancora trattato. Alcune riscritture aggregano più record contigui per ricostruire il messaggio. Nessun testo sorgente modificato.

## File
- `alias_output.jsonl`: 122 candidati con fonte, hash esatti, concetto, tipo, tre tagli proposti; non sono contratti LMP o una prova di compatibilità.
- `source_decisions.jsonl`: registro separato, non importare PENDING/DEFER/EXCLUDED come Alias.
- `lettura.txt`: lettura dell'autore; `editorial.tsv`: materiale scritto esplicitamente da GPT (non generatore di varianti).
- `build_batch.py`: ricostruzione esatta dall'input B001; `report.json`: metriche.
- `preflight_import.py`: riferimento per preflight transazionale; non scrive DB. `preflight_result.json`: risultato locale.
- `benchmark.tsv`, `score_context.py`: regressione contestuale manuale e valutatore autonomo; non costituiscono un hold-out né un parser. 28 fixture; test sintetici del valutatore, non prova del software Tracegen.
- `MANDATO_CURSOR.md`: prossimo task breve, richiesta mirata delle prove mancanti.

## Comandi
`python -X utf8 build_batch.py /percorso/Alias_Input_B001.zip`
`python -X utf8 preflight_import.py /percorso/Alias_Input_B001.zip`
`python -X utf8 score_context.py`
`python -X utf8 score_context.py predictions.jsonl`

Il preflight verifica il contratto del sottolotto e rifiuta promozioni o modifiche ai testi. L'adattamento allo schema reale richiede i moduli importatore e persistenza di Cursor. Non sostituire automaticamente record live. Le proposte contengono 10 occorrenze di frammenti ripetuti; non stamparle come occorrenze duplicate. Non tagliare o cambiare un pensiero per nascondere la collisione. Diritti: ereditiamo la dichiarazione ADMISSIBLE dell'input, conservando edizione e licenza; non è una nuova certificazione legale. Nessuna approvazione umana, nessuna certificazione semantica, nessun CURRENT/LOCK.
