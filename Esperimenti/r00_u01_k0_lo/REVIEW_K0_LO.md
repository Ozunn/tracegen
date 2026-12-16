# REVIEW_K0_LO

**Stato: PARTIAL / CERTIFICATE_PROPOSED. Non LOCKED. Non auto-approvato.**

## Roadmap
R00 → U01 → K0 → **LO** → ritorno a K0. Gate R01–R10 invariati.

## Livelli
| Livello | Esito |
|---------|-------|
| A MATH_TEST_PASS | SÌ — fixture F1 corregge falso positivo M4 |
| B KERNEL_PASS P3 | SÌ — multinsieme `{tutto,cambia,oggi}`, B=3, tutte 6 sequenze |
| C SOURCE_PIPELINE | NO — fonte collegata ma interpretazione PARTIAL |

## Verificatore
EXISTS_CLOSE = OR; ALL_PATHS_CLOSE = AND; B solo se M4. Enumeratore indipendente concordante.

## Oggetti lessicali
Import da U01 + `tutto`/`oggi`; letture separate (es. `cura` N/V/IMP); tipi CCG candidati usati dalla regola R_FLEX.

## CCG
Utile per direzionalità (`NP/N`, `(S\NP)/NP`); ApplicationRuleSet limitato su ADV flottante. K0 usa regola tipizzata FLEX (permutazioni di {INDEF,V1,ADV}), non whitelist.

## Nucleo
Sequenze:
1. tutto cambia oggi
2. tutto oggi cambia
3. cambia tutto oggi
4. cambia oggi tutto
5. oggi tutto cambia
6. oggi cambia tutto

## M0–M5
M0 sì; M1 PARTIAL; M2 sì sul nucleo; M3/M4 sì P3; M5 non pienamente testata; B=3.

## Fonte
U01-S06 → CHANGE(EVERYTHING) → *tutto cambia oggi* (perdite: frequenza/mente). U01-S09 hash testo corretto.

## LOCK
No. Tornare a K0 con nucleo B proposto; LO può terminare.
