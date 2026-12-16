# Consegne — sottolotto B001.01

Non è una regola permanente e non certifica il libro.

## Prima e dopo
Prima i 122 non erano in Libreria. Il metro, se una parola finita era anche un nome, la toglieva dai candidati verbi. «conserva» spariva e restava il verbo della frase secondaria.

Dopo i 122 sono candidati. Il metro tiene le due letture. Sulle 28 frasi il predicato principale di «conserva» torna «conserva». Il senso resta non giudicato.

## Import
File: `sources/studio/services/alias_b001_staging.py`.
Schema: `sources/SCHEMA_STAGING.md`.
Testo esatto, hash, fonte, tipo, concetto, proposta di taglio. Stato candidato, non approvato, non produttivo, non lucchettato.
Reinserire non duplica. Annullare toglie i 122 e ripristina l'istantanea precedente. Un ingresso invalida l'istantanea attiva senza pubblicarne una nuova.
I 759 in attesa, i 24 rinviati e i 10 esclusi del registro non entrano come Alias. Registro: `replay/source_decisions.jsonl`.
Nove gruppi di pezzi ripetuti restano nel testo e sono segnati: riconosci, non dipende, non cancella, non garantisce, non coincide, non esclude, non sostituisce, favorisce, non esaurisce.

## Metro
`metro_clause.py` è il metodo nuovo. Non è una lista di frasi. Il vecchio scarto «se è anche un nome, non è un verbo» si può ancora accendere per confrontare, e non è la verità.
Grammatica, taglio, ruolo e senso sono conti separati. Un taglio che ricompone il testo non dimostra la grammatica.
`replay/benchmark_dopo.jsonl` ha formal, main_predicate e semantic. semantic è UNKNOWN su tutte e 28.
Lo score 28/28 è il giudizio formale e il predicato, non il senso.

## Cosa contestare
1. 28/28 non è il significato. C22, C23 e C24 sono senso FAIL nel foglio, e il metro li lascia UNKNOWN.
2. Il dizionario completo non è nel pacchetto: fuori dal repo il metro non ricalcola le letture senza Morph-it locale.
3. `tagli.json` viene da Stanza in ambiente isolato. I pesi non sono commerciali. Non vanno nel prodotto.
4. `metro_clause.py` è a 398 righe, sotto il tetto di 399. Una patch lunga deve spezzare il file, non allungarlo.
5. Le schermate mostrano la finestra. L'autore non le ha aperte di persona.
6. `studio/services/identity_pool.py`, funzione `alias_eligible_for_productive_pool`, esclude `status` uguale a «CANDIDATO». I record salvano `status` = «candidato». La prova in `studio/tests/test_alias_b001_staging.py` passa un dizionario con «CANDIDATO» maiuscolo, non il record salvato. Oggi i 122 restano fuori perché non hanno scheda Alias e non hanno token. Se dopo qualcuno crea la scheda, quel controllo non li ferma.

## Limite
Nessun parser nuovo. Nessun libro. Nessuna certificazione. I 72 semi non sono stati rimescolati.
