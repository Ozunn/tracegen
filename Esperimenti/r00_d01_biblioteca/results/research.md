# Ricerca D01 — fonti, strumenti, decisioni

## Fonti
| ID | Esito | Motivo |
|---|---|---|
| Leopardi Pensieri (Wikisource) | ADMISSIBLE / usata | Unità romane, qualità 100%, HTML ProofreadPage espanso via API parse |
| Giusti 1853 WS | RESTRICTED | Solo indice; qualità ~25%; sottosezioni Proverbi assenti |
| Gotti 1855 WS | RESTRICTED | Stesso limite di trascrizione |
| Crusca proverbi-italiani.org | UNKNOWN | Condizioni banca dati/estrazione non verificate; non scaricata |
| OCR IA Giusti (r00_lingua) | REJECTED/INVALIDATED | Righe OCR ≠ unità |

## Strumenti
- MediaWiki Action API `parse` (wikitext+text+revid): necessario perché il wikitext è solo `<pages …/>`.
- BeautifulSoup+lxml: estrazione `.prp-pages-output` / `<p>`.
- sqlite3 + JSONL: storage locale.
- RapidFuzz: installato, non obbligatorio per exact dedupe D01.
- mwparserfromhell: non necessario sullo spike Leopardi.

## Licenze
Opera Leopardi PD; trascrizione Wikisource tipicamente CC BY-SA (attribuzione). Registry documenta ADMISSIBLE con nota commerciale.

## API etiquette
User-Agent dedicato, cache snapshot, sleep, backoff su 429.
