# Architettura D01-F

## Permanenti
ITALIAN-ONLY · NO TRANSLATION PIPELINE · NO LLM RUNTIME · SOURCE-INDEPENDENT GENERATOR

## Confini
- `Biblioteca/ITALIAN_LIBRARY/` — dati linguistici IT acquisiti (editoriale esterno al motore)
- `Tracegen_core/` — import → schema → rights registry → lingua → normalize → tokenize → morph → gate
- Fixture solo in `Tracegen_core/fixtures/` (mai nel corpus produttivo)

## Interfacce per D02
Record documentale, unita', token, occorrenza stampabile, componenti morfologici, lemmi, analisi multiple, offset, ambiguita', provenance, quarantena.

## Ricerca preservata
GF RGL, grammatiche sovrapposte, matrice, ancore/punti, apertura casuale, bidirezionalita', rivisitazioni, memoria occorrenze, prefissi, CEGIS, SyGuS, Pareto, G0-G3.
