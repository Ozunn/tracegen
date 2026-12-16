# Schema dello staging B001.01

Percorso del codice: `studio/services/alias_b001_staging.py`.
I record stanno nel progetto locale, con `staging_lot` = `alias_b001_01`. Non sono un secondo database e non sono il libro.

Campi per ogni pensiero:
- `external_id`: identificativo del file GPT, per esempio B001-GPT-0001.
- `text` e `text_sha256`: testo esatto, non riscritto.
- `source_ids` e `source_links`: pensieri di origine, autore, edizione, licenza.
- `editorial_type`: REFLECTION o ADVICE.
- `concept`: concetto dichiarato, non verificato.
- `parts_proposal`: tre pezzi proposti. Non sono un PASS.
- `preview_state`: candidato. Revisione e approvazione sono stati diversi e questi record non li hanno.
- `human_approved`: falso. `productive`: falso. `locked`: falso.
- `formal_status` e `semantic_status`: UNKNOWN.
- `fragment_conflict`: nome del pezzo ripetuto, se c'è.

Ingresso: `import_lot`. È tutto o niente. La seconda volta non duplica.
Uscita: `undo_lot`. Toglie solo questo sottolotto e rimette l'istantanea precedente.
Un ingresso spegne l'istantanea attiva e non ne pubblica una nuova.

Il file `source_decisions.jsonl` resta fuori dall'elenco Alias. Le voci PENDING, DEFER ed EXCLUDED non diventano pensieri.
