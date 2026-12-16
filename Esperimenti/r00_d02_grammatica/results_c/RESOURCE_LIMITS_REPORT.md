# RESOURCE_LIMITS_REPORT — D02-C

## Distinzioni obbligatorie

| Stato | Significato |
|-------|-------------|
| COMPLETE_ENUMERATION | tutte le analisi entro i limiti |
| TRUNCATED_ENUMERATION | raccolti solo i primi N alberi |
| TIMEOUT | scadenza temporale reale |
| RESOURCE_LIMIT | RAM/CPU/chart oltre soglia |
| ANALYSIS_ERROR | errore del motore |

`timeout_trees=20` **non** è un timeout temporale. Limita solo la raccolta.

## Limiti effettivi impostati (G1-C / FG-C)

| Risorsa | Valore tipico | Note |
|---------|---------------|------|
| Tempo parsing FG | `time_limit` secondi sul FeatureEarleyChartParser | interrompe la ricerca |
| Alberi raccolti | tetto esplicito N | se raggiunto → TRUNCATED_ENUMERATION |
| Token | rifiuto o OOD oltre soglia pratica di laboratorio | |
| Chart / profondità | legati a NLTK Earley + gramatica CNL ridotta | |
| Hardware target | CPU/RAM sotto ~85% macchina autore | monitorato in run lab |

## Implicazioni

- Un albero valido dimostra **esistenza** di una lettura, non **assenza** di altre.
- Per G2/G3 la completezza dell'enumerazione sarà vincolo separato.
- Isolamento in processo con kill controllato: candidato Windows-compatible; non obbligatorio in questo ciclo se `time_limit` basta sul dominio CNL.

## Misure osservate (LAB_D02C_RUN)

- Regressioni: ~2 s
- Batch GF 312: ~1.7 s
- Mutazioni 16: ~2 s
- Letterario 35 unità: ~2 s
- Lab totale: ~12 s
