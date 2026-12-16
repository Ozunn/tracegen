# PAGE_DIVERSITY_PREFLIGHT — diversità lessicale pagine

Attivo con percorso simbolico (Prompt 032).

## Formule
- `P_max = C(N, d)` con pagine = d-sottoinsiemi senza duplicati interni
- `N >= ceil(P_symbol * d / r_max)` (necessaria sulle ripetizioni)
- `N >= d`
- `P_symbol <= P_max`

Necessarie ≠ sufficienti per qualità o fattorizzazione.

## Metriche
forme distinte, occorrenze, frequenze, Jaccard medio/max tra pagine
dello stesso simbolo, r per forma, combinazioni teoriche Π|Fi|.

## Divieto
Pagine con le stesse forme in ordine diverso **non** contano come uniche
(unicità = insieme di forme, non sequenza grafica).

Fixture S00 attesa: Jaccard = 1/3 tra pagine distinte dello stesso simbolo.
