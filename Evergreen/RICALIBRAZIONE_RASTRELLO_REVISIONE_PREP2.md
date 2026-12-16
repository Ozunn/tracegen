# Studio — ricalibrazione Rastrello e Revisione funzionale (PREP.2)
Versione 0.2 · 2026-12-12 · solo studio; nessuna implementazione produttiva
Fonte triangolazione codice: subagente B PREP.2 (fe92ec79)

## 1. Premessa (EVIDENZA)
Il residual scan Libreria (`library_qa_scan`) non è un secondo Rastrello. Rastrello opera su **forme** (Morph-it + filtri → registry → blacklist → cascata). Lo screening (`phrase.screen`) e il QA residui valutano **testo intero** con euristiche OCR; il QA **non** scrive blacklist. La Revisione deve operare sulla **frase intera** post-Rastrello con assi separati e supersedere il QA a bottone (già etichettato «da supersedere» in Must Review goldprep).

## 2. Ruoli distinti (cause certe dal codice)

| Ruolo | Moduli | Azione |
|---|---|---|
| Rastrello | `rastrello_run`, `rastrello_morph`, `rastrello_cascade` | aggiunge forme a esclusioni; nasconde frasi/alias via hit black; anteprima→conferma |
| Dogana / screening | `phrase_screening`, `corpus_ocr.still_broken` | scrive `phrase.screen` (meccanica + diritti); nasconde se non ok |
| QA residui | `library_qa_scan`, bridge `scan_library_residuals` | solo elenco/report JSON; nessuna exclusion |
| Lock Libreria | `library_lock` | passport puntuale: annulla solo `black_hide`; non bypass diritti né screen |

Perché residual ≠ rastrello²: granularità (forma vs frase), azione (nasconde vs elenca), copertura (rastrello non riesegue `still_broken` sul corpus), obiettivo (BL a valle vs sporcizia meccanica anche tra hidden).

## 3. Flusso proposto (PROPOSTA)
```
RAW → Sanificazione (pre-Libreria) → Dogana → Libreria curata
    → Rastrello (hit lessicali / soft / hard)
    → Revisione funzionale (misura → approva → applica)
    → Alias (futuro; non in PREP.2)
```
Misura in sola lettura; Approva per asse (AUTO_SAFE / PROPOSE_REPAIR / sospensione / contesto); Applica atomico con invalidazione proposte se cambiano hash/lock/blacklist.

## 4. Assi da tenere separati
1. sanità originale (RAW)
2. recuperabilità
3. sanità dopo correzione
4. messaggio intrinseco / policy (non dal rastrello)
5. idoneità Alias (riflessione / consiglio / entrambi / no)
6. diritti (fail-closed; lock non bypass)
7. Lock autore (fuori cascata)

## 5. Metriche (da misurare, non ancora congelate)
| Metrica | Dove | Nota |
|---|---|---|
| Precisione correzioni AUTO_SAFE | SANIFY calib | target preliminare contratto 99% |
| Recall recupero | REPAIR_CANDIDATE vs spike | B2: 48/69 exact repairable |
| CER/WER | raw/hyp/ref | B2 mean CER≈0.0044 su 85 ref |
| Falsi recuperi | NEEDS_CONTEXT cambiati | B2 false_abstain_repair=0 |
| Falsi sospesi | KEEP/flag su sano | screen.reasons vs gold futuro |
| Astensioni | NEEDS_CONTEXT / UNKNOWN | truncations; rights UNKNOWN |
| Recall difetti OCR (diagnostica) | `library_qa_residuals.json` | baseline live documentata; da supersedere |
| Effetto cascata | `cascade_last` / viste | black vs screen_hidden |

## 6. Invarianti
- Non toccare B000, blacklist live, Lock, patrimonio live in PREP.2.
- Nessun secondo scanner residui; supersedere QA, non duplicarlo.
- Passport locale frase; non riapertura globale lemma.
- Nessun LLM runtime; nessuna auto-AMMESSA editoriale silenziosa.
- Non promuovere `library_qa_residuals` a gate LOCK/CURRENT.

## 7. Prossimo GO (dopo freeze rubrica)
Implementare Revisione funzionale in Libreria esistente; collegare proposte sanify solo dopo freeze benchmark e mandato produttivo.
