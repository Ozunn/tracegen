# ANTI_SHORTCUT_AUDIT — D02-B

## Verdetto

Il precedente `g1_verifier.py` (D02) conteneva `check_illegal_patterns` con regex su sequenze del benchmark (`i sogni cura`, `il memoria`, …). **INVALIDATED.**

Il motore attuale `verifier/g1_engine.py` + `feature_grammar/*`:

- **Nessuna** blacklist/whitelist di frasi.
- **Nessuna** regex sui controesempi.
- **Nessun** PASS/FAIL hardcoded per testo.
- Decisioni da: Morph-it! → feature → FeatureEarleyChartParser → copertura intera sequenza.

## Dove nascono le decisioni G1

| Decisione | Modulo | Regola generale |
|-----------|--------|-----------------|
| PASS | `parser_fg.parse_tokens` | Esiste ≥1 albero `S` che consuma tutti i token |
| FAIL | idem | Lessico completo di dominio ma 0 alberi |
| OUT_OF_DOMAIN | `build_lexicon` + missing_lex | Token senza produzione nel dominio (valenza/categoria) |
| Lingua mista | `language_check` | Script/marker non italiani |

## Accordi

- Det–N: unificazione `GEN`/`NUM` nelle regole NP.
- Soggetto–verbo: unificazione `NUM`/`PER` in `S -> NP VP`.
- Valenza: `VAL=1` vs `VAL=2` da tabella documentata `VALENCY` (non da frasi).

## Ammesso vs vietato (campione)

AMMESSO: `DET_TABLE`, `VALENCY`, `PREP_ART`, regole FG, Morph-it!.

VIETATO e assente nel motore: regex `\bi sogni cura\b`, whitelist di aforismi, alberi inventati per ID test.

## Fixture

`articulate` fixture storiche e frasi in `verifier/g1_verifier.py` HISTORICAL_* sono **solo test**, non consultate da `verify()`.

## Ricerca codice (pattern)

Eseguita ricerca di `i sogni cura`, `il memoria`, `check_illegal_patterns` nel percorso `verifier/g1_engine.py` e `feature_grammar/`: **assenti**.
