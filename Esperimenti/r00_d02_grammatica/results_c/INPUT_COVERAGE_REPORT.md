# INPUT_COVERAGE_REPORT — D02-C

## Distinzioni

| Livello | Significato |
|---------|-------------|
| RAW_INPUT | stringa grezza ricevuta |
| NORMALIZED_INPUT | dopo normalizzazione autorizzata versionata |
| PRINTED_OCCURRENCES | token selezionabili dal lettore |
| SYNTACTIC_TOKENS | token passati al parser |
| CONSUMED_TOKENS | token effettivamente usati dall'analisi |
| AUTHORIZED_NORMALIZATION | regole esplicite (spazi, fine frase opzionale) |
| UNRECOGNIZED_INPUT | residui non motivati → rifiuto |

Modulo: `inputcov/coverage.py`. Profili: `TESTO_LETTERARIO` / `LITERARY_DEFAULT`, `TRACCIA_STAMPABILE`, `TRACCIA_SENZA_PUNTEGGIATURA` (sperimentale esplicito).

## Comportamento corretto (regressioni)

| Input | Esito | Motivo |
|-------|-------|--------|
| `Il tempo cura @ le ferite.` | REJECTED | `input_not_fully_consumable` |
| `Il tempo cura # le ferite.` | REJECTED | idem |
| `Il tempo. Cura le ferite.` | REJECTED | punto interno non autorizzato come unica frase |
| `Il tempo! cura le ferite.` | REJECTED | esclamativo interno |

Nessun token non-WORD viene silenziosamente scartato con FULL_SEQUENCE.

## Limitazioni

- Due frasi separate non vengono fuse in un'unica analisi.
- Apostrofi interni alla parola restano parte del token morfologico.
- Punteggiatura finale isolata può essere gestita dalla normalizzazione autorizzata; non equivale a accettare punteggiatura interna arbitraria.
