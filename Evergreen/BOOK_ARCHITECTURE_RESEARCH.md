# BOOK_ARCHITECTURE_RESEARCH — aggiornato 022

## Prodotto
Vedi `PRODUCT_TARGET_BOOK_SCALE.md`. Micro-universi ≠ libro.
Vedi anche `PAGE_DIVERSITY_CONTRACT.md` e `BOOK_STUDIO_UX_SPEC.md`.

## 022 — diversita stampata
- Cap monofamiglia 019 senza doppioni interni: **26** pagine distinte.
- ABCD periodico = REPETITION_OF_MATHEMATICAL_STRUCTURE utile; **non** avanzamento editoriale se ripetuto come contenuto stampato.
- Sintesi `architecture/diverse_books/` con DUPLICATE_PAGE=0 e WITHIN=0.
- Pagine miste: probe piccole; densita alta limitata dall'inventario forme senza inventare parole.

## Case sensitivity
Nome canonico: `expansion/AUTHORIAL_THOUGHTS.jsonl` (non `authorIAL_...`).
ZIP 020 su filesystem case-sensitive poteva fallire 1/10; corretto in 021.

## Esperimento P1 (riprodotto)
Anello periodico pagine A-B-C-D (famiglie IMP / LOC / TEMP / MANNER).
- 100p → 250 occ; 4800 percorsi@4; 3600@3 + 1200@4; B=4; 136 superfici; 68 core.
- 200p → 500 occ; 9600 percorsi@4; stesso invariante.
Non sono permutazioni complete del libro: orizzonte 4 scelte.
Linguistica/editoriale: modello 019 parziale; PENDING.

## Invariante
Ogni finestra di 4 pagine consecutive (entrambe le direzioni) contiene una pagina per famiglia.
Se IMP nelle prime 3 → R_IMP_2ADV; se solo alla 4 → R_IMP_3ADV.
Indipendente dal numero totale di pagine **solo** per anelli periodici compatibili.

## BAD_H (alfabeto 10, H=4)
10000 seq; 7216 BAD; 691 vettori; 0 UNKNOWN; N4: 24 SAT / 691 non-SAT.

## P3
Obiettivo di ricerca. Unita periodica N=10 in P3: M4_FALSE nel frozen 019.
P1 non implica P3. Non adottare P1 senza decisione autoriale.

## Densita
Linguistica attuale ~2.5 occ/pagina, pagine monofamiglia (non ancora miste).
Astratto: scalabilita combinatoria via invariante locale + densita oggetti/pagina.

## Migliorie proposte (tooling)
- Vincolo REGULAR (Pesant): grapho a livelli |Q|·(H+1) per propagare chiusure su finestre.
- Antichain / simulazioni: ridurre prodotti di automi quando si confrontano linguaggi di chiusura.
- Non installare solver finche enumerazione+invarianti bastano.
