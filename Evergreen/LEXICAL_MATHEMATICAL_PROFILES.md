# LEXICAL_MATHEMATICAL_PROFILES

## Patrimoni distinti
| Codice | Contenuto |
|--------|-----------|
| A | Dizionario italiano generale (Morph-it!) |
| B | Parole candidate |
| C | Profili linguistici (LexDB + Morph-it) |
| D | Profili matematici (metriche da catalogo) |
| E | Blacklist lessicale |
| F | Restrizioni semantiche |
| G | Catalogo dei pensieri |
| H | Vocabolario operativo (solo dopo policy + preflight) |

Non confondere i patrimoni. UNKNOWN ≠ validato.

## Scheda linguistica
Forma, lemma, letture, morfologia, accordi, frame/sensi pertinenti, restrizioni, registro, lunghezza tipografica, familiarita' se documentata, evidenze, policy.

Non inventare dati mancanti.

## Scheda matematica (derivate, non punteggi arbitrari)
start_paths, start_concepts, start_successors, middle_paths, end_paths, end_concepts, predecessors, successors, contextual_successors, semantic_diversity, grammatical_flexibility, required_dependencies, alternative_dependencies, singleton_contexts, bottleneck_contexts, minimum_required_frequency, distribution_constraints.

Distinguere proprieta' **intrinseche** (morfologia) da **dipendenti dal catalogo**.

## Stati proprieta' (addendum)
`KNOWN` · `UNKNOWN` · `NOT_APPLICABLE` · `VALIDATED`  
UNKNOWN ≠ validato. Nessuna parola incompleta e' VALIDATED.

## Letture multiple
Ogni forma conserva tutte le letture (es. `cura` = sostantivo / indicativo / imperativo).
Contratto esteso: `INTEGRAL_PROFILING_CONTRACT.md`.
