# Tracegen — Porte REV.D / contributo GPT

Materiale sperimentale, NON sostituisce le tre porte REV.C e NON è il libro.
180 frammenti originali candidati, cinque porte da 12 × 12 × 12.
8640 testi distinti: 6912 riflessioni e 1728 consigli per etichetta strutturale.
Le cinque porte sono un nuovo dataset isolato; le lettere non sono ID globali.
La verifica matematica non certifica grammatica, semantica o qualità filosofica.

- `frammenti_candidati.jsonl`: ingresso per un adapter di importazione versionato.
- `combinazioni_candidate.jsonl`: enumerazione integrale, NON gold positivo.
- `REPORT.json`: misure lessicali e cardinalità; semantica UNKNOWN.
- `controesempi.jsonl`: nuovi test avversariali sul verificatore REV.C.

Nessun LLM nel runtime, nessun CURRENT, nessun LOCK, nessun import live automatico.
Sostituire o ricollocare i frammenti difettosi, conservando motivazioni e baseline.
Non chiamare APPROVED_AUTHOR i candidati GPT. Non trattare le combinazioni come
frasi tutte già approvate. Questo è un contributo per testare un builder che scala.
