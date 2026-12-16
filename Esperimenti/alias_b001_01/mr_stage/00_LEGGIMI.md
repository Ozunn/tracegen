# Must Review — Alias B001.01

Fase: importazione del sottolotto e diagnosi del metro. 15 dicembre 2026.
Stato: PARZIALE. Non è il libro. Nessun LOCK, nessun CURRENT, nessuna certificazione. Nessun PDF nuovo.

## Mandato
122 pensieri in staging, senza riscrittura. Libreria e Spezza verificate sulla finestra.
Metro corretto: un verbo non sparisce solo perché la parola è anche un nome.
Niente parser nuovo. Niente mescolamento dei 72 semi.

## Risultato
- Staging: 122 candidati, 0 approvati, 0 nel pool del libro.
- Giudizio formale sulle 28 frasi pubbliche: 25 giusti prima, 28 dopo.
- Il senso di quelle 28 è UNKNOWN. Non è un giudizio di significato.
- Schermate: `evidence/libreria_candidati.png`, `evidence/spezza_proposta.png`.

## Per la patch successiva
I sorgenti sono nel pacchetto, non solo un rapporto.
Gruppo misura: `sources/studio/services/oracle_porte_*.py`, `oracle_24_census.py`, `metro_clause.py`.
Tagli già prodotti: `evidence/prima.json`, `evidence/tagli.json`, script in `replay/`.
Gruppo import: `sources/studio/services/alias_b001_staging.py`, `sources/SCHEMA_STAGING.md`, `sources/AGENTS.md`, test di andata e ritorno in `replay/`.

## Verdetto separato
`evidence/AUDIT_INDIPENDENTE.md`: CONFERMATO, solo questo sottolotto. Il libro non è finito.

## Non fatto
Il dizionario morfologico intero non è allegato: non è un estratto con licenza ridistribuibile verificata qui.
I pesi di Stanza non sono allegati: il modello italiano non è commerciale.
Punto aperto per la patch successiva: `identity_pool.py` esclude lo stato «CANDIDATO» maiuscolo. I 122 sono salvati «candidato». Oggi non entrano nel libro perché non hanno scheda Alias. La prova automatica non controlla lo stato salvato.

## Ordine
1. Questo foglio. 2. `01_HANDOVER_TEMP.md`. 3. `02_MAPPA_PROVE.md`. 4. `03_AUTORE_COLLAUDO.md`. 5. I sorgenti del gruppo che si vuole patchare.
