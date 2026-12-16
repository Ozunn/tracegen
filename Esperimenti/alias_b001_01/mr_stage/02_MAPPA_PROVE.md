# Mappa delle prove

Comandi dalla cartella del progetto, con l'ambiente già presente. I file citati sono in questo ZIP.

| Criterio | Esito | Prova | Come rifarla | Limite |
|---|---|---|---|---|
| Tre verificatori GPT | PASS | build, preflight, score sintetico | script in `replay/` | Lo score senza predizioni non valuta il metro |
| 122 in staging, testo invariato | PASS | `sources/studio/services/alias_b001_staging.py` | `replay/test_alias_b001_staging.py` | Non è un'approvazione |
| Reinserimento e annullamento | PASS | stesso test | stessa funzione | — |
| Registro 928 non importato come Alias | PASS | `replay/source_decisions.jsonl` | il test rifiuta i PENDING | — |
| Libreria, 122 candidati, 0 ammesse | PASS di schermata | `evidence/libreria_candidati.png` | aprire Libreria, filtro alias_b001_01 | L'autore non l'ha aperta di persona |
| Spezza, proposta e forzatura | PASS di schermata | `evidence/spezza_proposta.png` | aprire Spezza, stesso filtro | I pezzi non entrano nel pool |
| Metro prima | 25/28, 3 scarti falsi, 1 predicato errato | `evidence/benchmark_prima_score.json` | `replay/score_context.py` su `benchmark_prima.jsonl` | C01 C02 C03 C22 |
| Metro dopo, forma | 28/28, porta formale chiusa | `evidence/benchmark_dopo_score.json` | stesso valutatore su `benchmark_dopo.jsonl` | Il senso è UNKNOWN |
| Niente eccezione sulla frase | PASS di lettura | `metro_clause.py` non cita le 28 frasi | cercare il testo delle frasi nel file | — |
| Stanza nel prodotto | NON adottato | assente dai sorgenti nuovi | — | `tagli.json` è solo diagnostica |
| Libro 100 pagine | NON FATTO | — | — | Nessun PDF |

Per riprodurre gli errori fuori dalla repository bastano `replay/score_context.py`, `replay/benchmark.tsv` e i due JSONL. Non serve il database delle frasi.
Per leggere perché il metro sbagliava, aprire `metro_clause.py` e `oracle_porte_context.py`.
