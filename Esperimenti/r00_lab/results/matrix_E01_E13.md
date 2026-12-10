# Matrice comparativa E01–E13 — R00 lab 10/12/2026

Legenda stato: DONE = eseguito con evidenza; PARTIAL = iniziato/limiti; DEFERRED = documentato, costo sproporzionato o fase successiva.

| ID | Ipotesi | Metodo | Esito sintetico | Stato | Decisione proposta |
|---|---|---|---|---|---|
| E01 | Pagine miste controllate aumentano varietà senza FULL cieco | enum circular bound4 + G1 feature | 3024 percorsi; 1320 G1 pass len>=3; esempi misti | DONE | Promettente; non certificare naturalezza |
| E02 | Parole multifunzione utili | fixture `tempo` S/N | Disambiguazione nello stato necessaria | PARTIAL | Continuare con parser a feature |
| E03 | Ancora obbligatoria puo chiudere troppo presto | controesempio k=2 | FAIL editoriale se stop forzato a 2 | DONE | Non adottare B obbligatorio ingenuo |
| E04 | Profili A/C/D | analisi + D tipografico | A e D equivalenti linguisticamente se punto non concatenato | PARTIAL | Sperimentare C contestuale |
| E05 | Recovery dopo chiusura | scenario manuale | Possibile ripartenza; seconda chiusura non garantita | PARTIAL | Formalizzare bound recovery |
| E06 | Grafo/tensore | NetworkX + nota tensore | free=completo+self; tensore non risolve lingua | DONE | Usare grafo esplicito = mosse cartacee |
| E07 | Salti/direzioni | neighbors modes | linear/circular/free/jump confrontati | PARTIAL | Free riflette apertura casuale assoluta |
| E08 | Rivisita pagina senza reuse occ | enum+adversarial | no_closure bound4=6048; delay a k=6 | DONE | Requisito rivisita confermato; memoria occ_id |
| E09 | Periodi complessi | nota | Congiunzioni/subordinate non esaustive | PARTIAL/DEFERRED | Ampliare lessico in R00 o R02 |
| E10 | Biblioteca pilota | 3 concept originali | Provenienza ok; no corpus massivo | PARTIAL | Ampliare fonti ammissibili senza R01 massivo |
| E11 | Conformita filosofica | C003 danger | FAIL tipato su danger_advice | PARTIAL | Hard G2 polarita; profondita UNKNOWN |
| E12 | CEGIS/SyGuS | Z3 CEGIS mini | UNSAT su spazio ruoli S,V,T | PARTIAL | Prioritario; cvc5/NuSMV non installati (binari) |
| E13 | Multiobiettivo | CP-SAT densita | OPTIMAL densita grezza=20 | PARTIAL | Pareto reale ancora da costruire |

## Proprieta distinte (non equivalenti)
- Esistenza continuazione != inevitabilita chiusura
- Inevitabilita != ogni arresto valido
- Inevitabilita entro bound B != recovery dopo chiusura
- G2 tipato != coerenza/profondita letteraria
