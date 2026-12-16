# Licenza linguistica R_LOC (K0.5 / dossier 018)

Fonti: Treccani *Soggetto*, *Inaccusativi*; UD Italian; IRIS UniCT 20.500.11769/485134 (tratti D/Q/N).
Il registro poetico **non** costituisce da solo prova linguistica.

## Principi
- VS con verbi inaccusativi puo essere non marcato (presentazionale).
- Nomi astratti bare non sono liberamente ammessi in tutti gli ordini.
- IRIS: solo testa D come prima parola di soggetto preverbale; bare comune preverbale non e standard.
- `bare_subject_ok` non e licenza universale.
- `dentro` con `loc_domain=mental_interior` non e locativo fisico generico.

## Famiglie d'ordine (pattern → status dossier)
| Pattern | Esempio | Status | Motivo |
|---|---|---|---|
| VS_unaccusative | nasce quiete dentro | STANDARD | VS tipico + bare postverbale presentazionale |
| SV+LOC | quiete nasce dentro | REQUIRES_CONTEXT | bare preverbale astratto: fallisce D standard (IRIS) |
| LOC_initial_VS | dentro nasce quiete | POETIC_LICENSE_DOCUMENTED | frame interiore + VS; licenza poetica documentata |
| LOC_initial | dentro quiete nasce | POETIC_CANDIDATE | ammesso dal modello; naturalezza non dimostrata |
| VS_LOC | nasce dentro quiete | POETIC_CANDIDATE | VS + LOC mediale; naturalezza non dimostrata |
| LOC_medial | quiete dentro nasce | REQUIRES_CONTEXT | mediale marcato + bare preverbale |

Nessuna whitelist di stringhe. Dettaglio: `docs/DOSSIER_LINGUISTICO_R_LOC_K0.md`.
