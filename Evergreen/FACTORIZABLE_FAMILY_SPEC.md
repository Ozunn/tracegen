# FACTORIZABLE_FAMILY_SPEC

Una famiglia è fattorizzabile se Accept = F1 × F2 × … × Fk
(prodotto pieno), non un sottoinsieme sparso.

## Fixture S00 (CANDIDATE)
- ID: `S0_SUPERVISOR_V2S_ADJFP`
- Schema: V.ind.pres.2s + ADV + ADJ.fp + NOUN.fp
- F1 = meriti, desideri, cerchi
- F2 = davvero, ancora, sempre
- F3 = nuove, diverse, migliori
- F4 = occasioni, possibilità, prospettive
- Sequenza simboli: square, triangle, rhombus, circle
- N=3, d=2, P_symbol=3, pagine=12, occorrenze=24, tracce teoriche=81
- Stato: **CANDIDATE** (non certificata editorialmente)

## Regole
- Generare le tracce dal prodotto cartesiano, non da lista hardcodata.
- Ogni inserimento in Fi richiede rivalidazione del prodotto.
- Polisemia Morph-it: non invalida una forma se esiste la lettura richiesta.
