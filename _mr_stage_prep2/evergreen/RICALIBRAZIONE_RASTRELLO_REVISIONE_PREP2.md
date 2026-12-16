# Studio — ricalibrazione Rastrello e Revisione funzionale (PREP.2)
Versione 0.1 · 2026-12-12 · solo studio; nessuna implementazione produttiva

## 1. Premessa (EVIDENZA)
Il residual scan Libreria (`library_qa_scan`) non è un secondo Rastrello: ripete in larga parte segnali già gestiti da dogana/visibilità (es. flag già `hidden`). Rastrello opera su **forme/lemmi** (Morph-it + filtri); la Revisione deve operare sulla **frase intera** post-Rastrello con assi separati.

## 2. Flusso proposto (PROPOSTA)
```
RAW → Sanificazione (pre-Libreria) → Dogana → Libreria curata
    → Rastrello (hit lessicali / soft / hard)
    → Revisione funzionale (misura → approva → applica)
    → Alias (futuro; non in PREP.2)
```
Sanificazione in ingresso riduce spazzatura OCR; Revisione non reinventa uno scanner a bottone.

## 3. Assi da tenere separati
1. sanità originale (RAW)  
2. recuperabilità  
3. sanità dopo correzione  
4. messaggio intrinseco / policy  
5. idoneità Alias (riflessione / consiglio / entrambi / no)  
6. diritti  
7. Lock autore (fuori cascata; non bypass)

## 4. Metriche (da misurare, non ancora congelate)
| Metrica | Dove | Nota |
|---|---|---|
| Precisione correzioni AUTO_SAFE | SANIFY calib + futuro hold-out vietato in PREP.2 | target preliminare contratto 99% |
| Recall recupero | casi RIPARABILI con ref | B2 spike: 48/69 exact repairable |
| CER/WER | raw/hyp/ref | OCR-D style; B2 mean CER≈0.0044 su 85 ref |
| Confini unità | pySBD probe + locator | non unire fonti diverse |
| Alterazioni significato | CER> soglia + review umana | B2 meaning_risk=0 su calib |
| Falsi recuperi | NEEDS_CONTEXT cambiati | B2 false_repair_on_abstain=0 |
| Falsi sospesi | riparabili lasciati KEEP/NEEDS | split residui (entrambi i pezzi in Morph-it) |
| Astensioni | NEEDS_CONTEXT / UNKNOWN | truncations |

## 5. Invarianti
- Non toccare B000 sigillato, blacklist live, Lock, patrimonio live in PREP.2.  
- Passport locale, non riapertura globale lemma.  
- Misura in sola lettura fino a conferma.  
- Nessun LLM runtime.

## 6. Prossimo GO (dopo freeze rubrica)
Implementare Revisione funzionale in Libreria esistente; collegare proposte sanify solo dopo freeze benchmark e mandato produttivo.
