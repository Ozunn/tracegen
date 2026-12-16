# Mappa prove

| Criterio | Esito | Prova | Limite |
| --- | --- | --- | --- |
| Pilota non è la fonte del job nuovo | PASS | `sources/studio/services/scale_diagnostic.py` | Il pilota resta se il job non c'è |
| Libro legge il job se presente | PASS | `book_service.load_oracle_book` | Non promuove CURRENT |
| Provenienza non è un veto linguistico | PASS | `scale_domain.search_cube` e `provenance_counter` ammesso 0 | Il contatore storico non è stato riscritto |
| 3×3×3, due famiglie, 27 percorsi | PASS | `evidence/snapshot.json` porte e paths 81 su 3 porte | Non è un PASS del libro |
| 10×10×10 misurato, non stampato | MISURATO | snapshot `width_10`: 54 / 160 / 786 | Contiene rifiuti |
| 25 e 50 per posizione | NON ESEGUITO | la griglia 10 ha già 160 rifiuti | Allargarla non verifica la porta |
| «Dipende» non promosso | PASS | snapshot `witnesses.reggenza` = FORMAL_UNKNOWN | Non è distinto da una scheda inutilizzabile |
| Accordo errato | PASS | witnesses `accordo` = FORMAL_FAIL | |
| Giornale su copie | PASS | `studio/tests/test_tg_scale_01.py` 8 prove | Il vivo non è collegato |
| Vivo intatto | PASS | impronta `d1442a02…` prima e dopo | |
| PDF nuovo 100 pagine | PASS | `evidence/Oracolo_TG_SCALE_01_DIAGNOSTICO.pdf` | Diagnostico, ammesse 0 |
| Densità vicina al riferimento | FAIL | circa 1,15 parole per pagina di testo | Non è stato mascherato |
| Pack non auto-approvato | PASS | `pack/PACK_CONTRACT.json` | Non importato |

Comandi, dalla radice, con il Python del progetto: `python -X utf8 -m studio.tests.test_tg_scale_01` e `python -X utf8 Esperimenti/tg_scale_01/census.py`. Il job è già costruito; rilanciarlo rigenera il PDF.

Il diff dei file toccati rispetto a `33dc69a` è `evidence/DIFF_TG_SCALE_01.txt`. Non è l'intero albero.
