# INTEGRAL_PROFILING_CONTRACT

Addendum autoriale vincolante (dopo 030 REV.B).

## Scoperta matematica
Tracegen **scopre** la configurazione funzionante.
Non riceve dall'agente una distribuzione delle parole decisa a mano.

INPUT: patrimonio formulazioni, dizionario profilato, policy, P, d, r, K, all-start, lunghezze.  
OUTPUT: vocabolario selezionato, formulazioni attive, distribuzione, pagine, certificato **oppure** controesempio.

## Stati proprieta'
`KNOWN` · `UNKNOWN` · `NOT_APPLICABLE` · `VALIDATED`

- UNKNOWN ≠ validato
- Nessuna parola incompleta e' VALIDATED
- Non inventare proprieta' mancanti

## Letture multiple
Ogni forma conserva **tutte** le letture pertinenti (es. `cura` = N / VER:ind / VER:impr).
Non ridurre a una sola categoria. Distinguere forma / lemma / lettura / senso.

## Motore bidirezionale
A. pensiero → parole → profili  
B. profili → interazioni → costruzioni → pensieri candidati  

Nuove formulazioni: policy + verifiche; **no** auto-approvazione solo perche' comode matematicamente.

## Risorse
Riutilizzare Morph-it!, LexDB, GF RGL; T-PAS solo se disponibile e lecito.
Per ciascuna: file acquisiti, proprieta' importate, moduli, test, limiti/licenze.
Se non integrata: dichiararlo.

## Libro unico
Solo la migliore configurazione corrente in Book Studio. Passato in Git.
