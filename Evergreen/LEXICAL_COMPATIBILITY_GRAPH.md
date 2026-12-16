# Grafo di compatibilita lessicale (EDGE)

Documento di ricerca R00/U01 — **non** nuova fase roadmap.

## Definizioni

- `L` = linguaggio delle chiusure ammesse (minimo editoriale: 3 parole).
- `PREFIX2(L)` = prefissi di due forme delle sequenze in `L`.
- `EDGE(a,b)` per `a≠b` se `(a,b)` e `(b,a)` sono in `PREFIX2(L)`.
- `SELF_COMPATIBLE(a)` se `(a,a)` in `PREFIX2(L)`.

## Teorema (condizione necessaria P3)

In un libro **universalmente valido** sotto profilo P3 (scelta libera tra occorrenze non usate):

1. Le forme **distinte** stampate devono formare una **clique** del grafo EDGE.
2. Se una forma non e' self-compatible, non possono esserci **due copie** di quella forma nello stesso libro universalmente valido.

Sono condizioni **necessarie**, non sufficienti. Non generalizzare a P1/P2 senza le mosse legali.

## Premesse e limiti

- Se `L` e' completo solo entro orizzonte H, il grafo e' relativo a quella garanzia.
- Non confondere: prefisso impossibile in L / non recuperabile nel multinsieme / non recuperabile entro H / UNKNOWN.
- Una clique **non** e' automaticamente un libro valido.

## Risultato frozen unione K0∪019 (controllo combinatorio)

- Forme: 14. Chiusure: 576 (24+552, overlap 0).
- Coppie: 91. Compatibili bidirezionali: 44. Incompatibili: 47.
- Self-compatible: **0**.
- Clique massima: **4** (24 clique massime).
- Conseguenza: su questo L, N≤4 per libri P3 universali a forme distinte; SAT N=5 = 0 (enumerazione esatta).

Evidenza: `results/COMPAT_GRAPH_024.json`, `results/FROZEN_UNION_024.json`.

## Breakthrough ricerca 025 (non editoriale)

- Linguaggio `closed_expand_025` (sottoclassi ADV, nominali, modali, riduplicazione, trail-IMP).
- Clique max empirica: **11**; self-compatible: piano/ora/lento.
- SAT P3 con **6 forme distinte** (es. `ascolta ancora dentro forse piano sempre`).
- Libro studio: 100 pagine a multiset **tutti distinti** (`expand_025_book100`).
- Stato: MODEL_CANDIDATE; **non** EDITORIALLY_APPROVED; non LOCK.

Evidenza: `results/PROVE_SCALE_025.json`, `results/BOOK100_025.json`.

## Correzione 027 (composizione e teorema IMP/ADV)

- Clique/blocchi SAT **locali** non certificano `BOOK_M4_GLOBAL`.
- Sotto famiglia IMP/ADV del probe (`closed_expand`, H=7): `count_IMP≤1`, `count_ADV≤6` ⇒ `N≤7`.
- Libri `feasible_026_book100/200`: M4 globale **FALSE** (cex `ascolta ascolta`, 7 ADV).
- `build_L()` resta `L_SOUND_SUBSET`, non `L_EXACT_WITHIN_H`.
- Non mantenere artificialmente la clique 11 se le proprieta lessicali la riducono.

Evidenza: `results/BOOK_GLOBAL_M4_027.json`, `results/THEOREM_IMP_ADV_027.json`,
`Evergreen/BOOK_GLOBAL_SYNTHESIS_CONTRACT.md`.

## Uso

Il grafo guida la **diagnosi linguistica inversa** (conflitti → famiglie da studiare), non giustifica archi inventati.
