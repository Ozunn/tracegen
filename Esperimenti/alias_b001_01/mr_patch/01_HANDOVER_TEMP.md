# Consegne — patch B001.01

Non è una regola permanente e non certifica il libro.

## Prima e dopo
Prima una scheda «CANDIDATO» maiuscola veniva esclusa, e una scheda «candidato» minuscola no. Una scheda approvata con lucchetto poteva passare, perché il lucchetto veniva letto prima del genitore.

Dopo il costruttore guarda prima la frase salvata. Se ha il lotto in attesa, non crea parole per il libro. Il lucchetto della scheda non viene nemmeno consultato.

## Eccezione documentata, non una riscrittura del modulo
Il controllo fornito elenca anche «bozza» tra gli stati da bloccare. Le schede vecchie usano quello stato e, se non sono in attesa, devono restare ammesse. I test già presenti lo richiedono. Il modulo `alias_staging_guard.py` non è stato modificato. Intorno, `historical_draft_without_staging` lascia passare solo una bozza senza lotto e senza divieto di produzione. I 122 hanno il lotto e `productive` falso: non passano da lì.

Una scheda «approvato» con lucchetto, da sola, può ancora risultare eleggibile. L'esclusione vera è `staging_pool_reason(scheda, frase)` in `split_service.rebuild_tokens`. Mix non ha un secondo ingresso: legge il mucchio già scritto. Quel mucchio, oggi, ha 0 pezzi di questi 122.

## Metro
`metro_safety.annotate` sta accanto al metro, non al posto. `metro_clause.py` non è stato allungato. `heuristic_formal` può essere PASS. `production_formal` resta FAIL o UNKNOWN. `production_admitted` resta falso. Il contratto delle ventiquattro porte non è stato usato su questi 122.

## Cosa contestare
1. 122 tagli che ricompongono non sono 122 frasi ammesse.
2. Il dizionario morfologico intero non è nel pacchetto. Le due prove del metro usano letture sintetiche in `replay/test_metro_safety.py`.
3. `replay/baseline/` non va installato.
4. L'annullamento del lotto non è stato provato.
5. Le schermate sono finestre vere salvate. L'autore non le ha aperte di persona in questo controllo.
6. SplitPage.qml è a 357 righe. Una patch lunga sulla finestra deve spezzare il file.
