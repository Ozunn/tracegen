# REVIEW_GRAMMAR — Tracegen D02-B

**Stato:** D02 PARTIAL (supervisione). Precedente G1 **INVALIDATED** (blacklist). Questo ciclo: regole generali + Feature Grammar.

## Perché il vecchio G1 era sbagliato

Accettava frasi se c’era un verbo e non comparivano regex tipo `i sogni cura`.  
Esempio supervisore: *La memoria curiamo ricordi* → PASS errato.

## Come funziona ora

1. Morph-it! legge ogni parola (anche ambigua).
2. Feature Grammar NLTK costruisce un albero sull’**intera** sequenza.
3. PASS solo se esiste un albero completo con accordi unificati.
4. FAIL se il lessico di dominio c’è ma nessuna struttura è coerente.
5. OUT_OF_DOMAIN se manca lessico/valenza documentata.

Nessuna blacklist di frasi.

## Esempi

| Frase | Esito | Perché |
|-------|-------|--------|
| Il tempo cura le ferite | PASS | NP 3sg + V2 3sg + NP oggetto |
| Il tempo cura ogni ferita | PASS | `ogni` Det + N (prima blacklist sbagliava) |
| La memoria curiamo ricordi | FAIL | PERSON 3 vs 1 |
| Le strade nasce | FAIL | NUM Pl vs Sg |
| Il tempo cura le ferite e | FAIL | congiunzione senza secondo membro |
| Il tempo cura xyz | OUT_OF_DOMAIN | token fuori dominio |
| i sogni aprono strade nuove (GF) | generato OK | paradigma `aprire_102` |

## GF RGL

- `aprire` corretto via BeschIta `aprire_102` → **aprono** (non apriscono).
- Parse/linearize nel lessico TracegenGram.

## Feature Grammar

Utile: unificazione NUM/PER/GEN/VAL indipendente dal PGF.  
Non è una grammatica italiana completa: Level A + valenze dichiarate.

## Generazione / mutazioni

- 960 frasi generate da template feature (coerenza interna).
- 12/12 mutazioni/metamorfiche con etichette predefinite.

## Corpus letterario

35/35 unità pilota → **OUT_OF_DOMAIN** per il Level A attuale (subordinate, lessico, costruzioni).  
Limite documentato, non mascherato.

## Architettura proposta

**GF RGL** (generazione + parsing RGL) + **NLTK Feature Grammar** (verifica indipendente) + **Morph-it!**  
Confronto empirico: GF standalone utile per morfologia flessiva; FG necessaria per contratti PASS rigorosi senza blacklist.
