# Domande per GPT

## 1. Strutture ancora senza giudice

Funzione: `studio/services/scale_search.py`, `grow_verified`.
Entra nel dominio solo un centro in cui `_verb(middle, "Fin")` trova un verbo finito, lemma e numero.
Sui tre pack i tagli esatti sono 116.098.
Di questi, 73.202 hanno un verbo finito nel centro e 42.896 restano `da_classificare`.
Su 300 tagli primari giudicati: 130 FORMAL_PASS, 150 FORMAL_UNKNOWN, 20 FORMAL_FAIL.
Il senso verificato e' 0. Le ammesse sono 0.

Tentativo: tenere i centri corti e non annidati alza il libro da 1.370 a 2.147 parole, non verso 300.
Allargare il giudice non e' stato fatto: e' D03.

Domanda: per D03, quali strutture fra le 42.896 vanno provate per prime, e quale prova minima le rende PASS formale senza trasformare uno UNKNOWN in PASS?
