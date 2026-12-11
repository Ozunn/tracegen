# SINGLE_ACTIVE_BOOK

Decisione autoriale (Prompt 030 REV.B).

## Regola
Book Studio mostra **un solo libro corrente**.

Ogni aggiornamento migliorativo **sostituisce** la configurazione precedente dopo verifica indipendente.

## Cosa resta fuori dal workspace selezionabile
- Prototipi storici (pilota, dens40, window GPT, K0 microprove)
- Configurazioni di ricerca fallite o sperimentali non promosse

Il passato resta in **Git locale** e in cartelle di laboratorio/test, non come menu di libri.

## Promozione
1. Sintesi + verifica indipendente PASS
2. Solo allora sostituire `CURRENT_BOOK.json` / indice prodotto
3. Se fallisce: **non** sostituire silenziosamente l'ultima configurazione valida

## Etichette
Un prototipo NON e' un libro certificato.  
Stati ammessi: `EDITORIAL_PENDING`, `RESEARCH`, `CURRENT_CANDIDATE`, mai `CERTIFIED` senza mandato.
