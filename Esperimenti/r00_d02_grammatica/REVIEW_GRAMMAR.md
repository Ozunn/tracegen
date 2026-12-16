# REVIEW_GRAMMAR — D02-C (CNL espressivo)

**Stato:** PARTIAL. Non auto-approvato. Attende supervisione GPT.

## Strategia
Controlled Natural Language: dominio deterministico, compositivo, morfologicamente rigoroso, abbastanza ricco per pensieri contemplativi — non un parser universale e non frasi scolastiche uniche.

## Costruzioni funzionanti
| ID | Famiglia | Esempio | Motori |
|----|----------|---------|--------|
| A | Dichiarative V1/V2 | Il tempo cura le ferite | GF+FG |
| C1 | Negazione | Non tutto cambia | FG |
| C2 | Copula | Il dubbio è fragile | FG |
| C3 | Complemento PP | La quiete nasce nel silenzio | FG |
| C4 | Modalità+inf | Possiamo ascoltare | FG |
| C5 | Coordinazione | … ricordi ma il tempo trasforma… | FG (composition) |

## Correzioni D02-B (evidenza codice, non solo report)
- Articoli: *Lo tempo* / *Gli sogni* / *Lo silenzio* → REJECTED (`article_allomorphy`).
- Input: `@`, `#`, `.`/`!` interni → REJECTED (`input_not_fully_consumable`).
- Valenze: *cambiare* V1 e V2.
- GF: **312** linearizzazioni reali (`method=GF_LINEARIZATION`).
- Mutazioni sistematiche: **16/16**.
- Dual-run: hash canonico identico, fp=0.
- Letterario: estratto autentico *Il cielo dura.* verificato; unità intere **0/35**.

## Metriche regressione REVIEW_FIXTURE
TP=9 TN=8 FP=0 FN=0 (n=17). UNKNOWN/TIMEOUT sul set regressioni: 0.

## Limiti aperti
Unità letterarie complete 0/35 (cause: MISSING_LEXEME, ORTHOGRAPHIC_PROBLEM). Relative/condizionali profonde ancora non dimostrate come famiglie generali. Tensore libro non implementato. D03 non avviata.
