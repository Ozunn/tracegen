# Audit GPT REV.E — evidenze e limiti

Eseguire `python -X utf8 audit_reve.py "MustReview_ORACOLO_PORTE_REVE_20261215_023804_HANDOVER.zip" "Tracegen_D4_RevC_24_Porte.zip"` (PyMuPDF).

Il controllo legge direttamente il PDF, verifica il manifest Must Review e confronta i 300 indirizzi di porta A con i record originali. Enumera le stringhe dei percorsi per contare i testi distinti. I mismatch di ruolo sono evidenza di perdita del ruolo originario, non una classificazione grammaticale universale. I cinque controesempi sono giudizi GPT sul testo stampato, non un Gold Set approvato. `REPORT.json` è il risultato ottenuto nello staging del supervisore.

Il replay di Cursor passa il test sintetico del selettore e controlla i conteggi PDF, ma non riesegue il milione di giudizi. Nel pacchetto mancano porta_A_100.json, porta_A_60.json e le letture morfologiche necessarie; la suite `test_oracle_porte_revd.py` ha restituito 2 PASS, 7 FAIL per risorse o moduli assenti. Non si può riprodurre la misura formale sul lessico live. Il PDF contiene direttamente controesempi alla pretesa universale.

Decisione: mantenere l'esperimento e il nuovo selettore, correggere l'analisi contestuale prima di ampliare il dominio. Importare i JSONL originali, non inferire i ruoli dal testo del PDF. Ogni modifica ai domini deve invalidare il certificato e richiedere verifica della stessa revisione che verrà stampata. La numerazione locale deve essere rigenerata dopo selezione. Non includere dati T-PAS con licenze non chiarite nella distribuzione commerciale.
