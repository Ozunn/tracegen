# P3C — Compatible Choice Contract

**Decisione autoriale (Prompt 028 REV.B): vincolante.**  
P3 universale originario: **SOSPESO** come strategia principale.  
Roadmap R00–R10 invariata. Nessun LOCK automatico.

## Intento prodotto

Il lettore apre qualsiasi pagina, sceglie spontaneamente una parola,
sfoglia liberamente, sceglie parole **compatibili** col pensiero in corso,
fino a un pensiero compiuto (introspettivo / contemplativo / incoraggiante / riflessivo).

Non si garantisce piu' che **qualsiasi** sequenza arbitraria di parole stampate sia valida.

## Definizioni

- `L` = formulazioni ammesse del **catalogo editoriale attivo**
- `C(s)` = forme che proseguono il prefisso `s` verso qualche formulazione in `L`
- `W(p)` = forme stampate sulla pagina `p` (occorrenze fisiche distinte)

## Garanzia P3C

Per ogni prefisso compatibile raggiungibile e non concluso,
e per ogni pagina selezionabile,
esiste almeno una occorrenza ancora disponibile che mantiene una prosecuzione valida in `L`.

## Stati di traccia

| Stato | Significato |
|---|---|
| `OPEN_COMPATIBLE` | prefisso in corso, esiste C(s) non vuoto nel catalogo |
| `CLOSED_CATALOG` | prefisso e' formulazione completa di L |
| `OUT_OF_CATALOG` | scelta fuori dal linguaggio editoriale (possibile fisicamente, non certificata) |
| `UNKNOWN` | evidenza insufficiente / predicato ternario |

## Vincoli fisici (invariati)

- Nessuna aggiunta invisibile, riordinamento, correzione
- Nessun riuso dello stesso `occ_id`
- Rivisitazione di pagina consentita
- Minimo editoriale: 3 parole
- Orizzonte sperimentale iniziale: 8 parole

## Inizio valido

Studiare e preservare: ogni parola stampata puo' essere inizio valido.
Se il requisito blocca la sintesi: evidenza separata, niente rimozione silenziosa.

## Piano B (autorizzato solo con supervisione)

Selezione di brevi frammenti invece di singole parole.
Non adottarlo silenziosamente.

## Non equivalenza

P3C ≠ vecchio P3 universale.
Una pagina locale valida ≠ libro certificato.
