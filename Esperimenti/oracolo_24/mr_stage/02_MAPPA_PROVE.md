# Mappa delle prove

Nessun criterio qui è PASS del libro. PARTIAL significa: la misura c'è,
il libro no. Il goal è stato chiuso su richiesta dell'autore il 15
dicembre 2026. La chiusura non cambia questi esiti.

| Criterio | Esito | Prova | Limite |
| --- | --- | --- | --- |
| 100 pagine, stesso foglio di Libro | PARTIAL | replay/Oracolo_diagnostico_A5.pdf e evidence/libro_copertina.png | Diagnostico, non pubblicazione |
| Mescolamento 2/3, tetto con 24 porte piene | PARTIAL | studio/tests/test_oracle_24_mixbuild.py e evidence/mix_candidati.png | Non è un PASS linguistico |
| Altro conteggio 275/432, non adottato | PARTIAL | la riga Mix «L'altro conteggio fa 275/432» | Solo spostamento, non l'italiano |
| Incroci nuovi 607, ammessi 0 | PARTIAL | la riga Mix «Incroci rifiutati: 607. Ammessi: 0» | Non si stampa l'incrocio |
| Forme: 104 nomi, 8 sconosciuti, 30 spezzati, 1 ambiguo | PARTIAL | evidence/mix_candidati.png, riga «Pezzi: 212» | La forma non è il senso |
| Porta A: 3375 frasi, 23625 coppie di verbo | PARTIAL | studio/tests/test_oracle_24_frames.py | Non stampate. I tre semi ci stanno |
| 15 verbi equivalenti, nessuna scelta | PARTIAL | studio/tests/test_oracle_24_repair.py | Nessun verbo congelato |
| Schede: 42 presenti, 4 assenti, 0 sensi | PARTIAL | studio/tests/test_oracle_24_library.py | CC BY-NC, non nello ZIP. Una scheda non è un via libera |
| Tagli della stessa frase: 8 puliti, 13 con la virgola | PARTIAL | studio/tests/test_oracle_24_mixbuild.py | Le schede dei semi non sono riscritte |
| Scambio di un terzetto: 16, 4, 12, 12 | PARTIAL | studio/tests/test_oracle_24_shuffle.py | Il totale non conserva il patrimonio |
| Foglio di riferimento ricontato | PARTIAL | studio/tests/test_oracle_24_reference.py e evidence/libro_richiesta.png | 19 milioni di frasi, 1768 forme, non adottato |
| Motore precedente non avviabile da Mix | PARTIAL | evidence/mix_candidati.png | Il codice vecchio resta per altre prove |

Comandi, dalla cartella del progetto, con Python 3.11:

```
python -X utf8 -m pytest -q studio/tests/test_oracle_24_mixbuild.py studio/tests/test_oracle_24_frames.py studio/tests/test_oracle_24_library.py studio/tests/test_oracle_24_diagnostic.py studio/tests/test_oracle_24_shuffle.py
```

Questi test hanno bisogno del progetto e, per le schede, del file locale
delle schede. Non sono ripetibili dal solo ZIP. Il foglio e le schermate
sì: si aprono senza eseguire nulla. La schermata Mix allegata mostra
«Nome: 104» e «Sconosciuto: 8».

Non allegato, e perché: il serbatoio da 6700 righe e i font restano fuori.
Le schede T-PAS non si redistribuiscono. Il PDF modello del supervisore
non è questo foglio. Alias_Input_B001.zip non è stato trovato.

Diff rispetto a un commit: l'albero di lavoro non è stato committato
per questa consegna. Questo ZIP non è quel diff. È lo stato misurato.
