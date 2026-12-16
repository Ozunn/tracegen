# PAGE COVERAGE SYNTHESIS — P3C + CP-SAT

## Teorema necessario

Se una continuazione `C(s)` e' un singleton `{w}`, allora `w` deve comparire
su ogni pagina selezionabile.

## Bound formulazioni

`F >= D * ceil(P / r)`

con: ogni forma stampata puo' iniziare; ogni pagina selezionabile dopo;
massimo `r` pagine per forma. Necessario, non sufficiente.

Esempio: P=100, D=500, r=20 ⇒ F ≥ 2500.

## CP-SAT

Modello reale OR-Tools: variabili `x[p,w]`, densita, copertura continuazioni K,
cap frequenza, massimizzazione varieta. Esiti: OPTIMAL/FEASIBLE/INFEASIBLE/UNKNOWN.

Verificatore indipendente obbligatorio sulle pagine prodotte.
