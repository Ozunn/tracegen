# Triage lista fonti autore (1–100) vs EDITORIAL_POLICY

Data: 2026-12-12 · dogana Tracegen · fail-closed  
Policy: `Evergreen/EDITORIAL_POLICY.md` + `REGISTRY.json`.

Legenda classi:
- **ALLOW_NOW** — acquisibile subito via tubo (pin+hash)
- **ALLOW_WITH_PIN** — utile, ma solo dopo pin URL/hash/diritti
- **CONSULT_ONLY** — consultazione umana, niente scrape massivo
- **QUARANTINE** — diritti/tono da chiudere prima
- **REJECT_POLICY** — vietato da policy (non acquisire)
- **REJECT_RIGHTS** — rischio diritti terzi / uso commerciale

## Conflitti espliciti con la lista (STOP policy)

| # | Voce | Motivo |
|---|---|---|
| 20 | frasi-motivazionali GitHub | slogan/motivazionali esclusi |
| 22, 81–88 | proverbi | proverbi inflazionati esclusi (anche Giusti OCR REJECTED) |
| 31–33, 38–39 | portali mindset/motivazionali | esclusione tono |
| 58 | Epitteto (anche PD Leopardi) | **REJECTED** Epitteto |
| 59–61 | Leopardi Zibaldone/Operette/Pensieri | **REJECTED** Pensieri di Leopardi |
| 26–40 (copia massiva) | portali aforismi commerciali | CONSULT_ONLY / REJECT_RIGHTS se dump intero |
| 41–55 | blog/cliniche psicologia | REJECT_RIGHTS (contenuti terzi; non PD automatico) |
| 90–94, 99 | Reddit/Quora/Medium/blog | REJECT_RIGHTS + rumore |
| 72 | Sun Tzu | attenzione: non confondere con Epitteto; strategico ≠ Oracolo → QUARANTINE tono |

## Fascia 1–15 Archivi PD — sintesi

| # | Fonte | Classe | Adapter | Priorità libro |
|---|---|---|---|---|
| 1 | Wikiquote IT | ALLOW_WITH_PIN | `wikiquote_xml` (dump ufficiale) | **Alta** |
| 2 | Liber Liber | ALLOW_WITH_PIN | `epub_plain` / `txt_plain` per opera | Alta |
| 3 | Wikisource IT | ALLOW_WITH_PIN | `wikisource_plain` / dump | Alta |
| 4 | Gutenberg IT | ALLOW_WITH_PIN | `gutenberg_txt` | Media |
| 5 | Internet Archive IT | ALLOW_WITH_PIN | `txt_plain`+OCR | Media (OCR) |
| 6 | Biblioteca Italiana | QUARANTINE | ToS/accesso | — |
| 7 | IntraText | QUARANTINE | ToS | — |
| 8 | Classicitaliani.it | QUARANTINE | ToS | — |
| 9–10 | Internet Culturale / BEIC | CONSULT_ONLY | cataloghi | — |
| 11–12 | OAPEN / DOAB IT | QUARANTINE | licenze miste OA | Bassa |
| 13 | Open Library IT | QUARANTINE | prestito ≠ PD | — |
| 14–15 | BNCF / Gallica IT | ALLOW_WITH_PIN | opera-per-opera + OCR | Media |

## Fascia 16–25 Dataset

| # | Fonte | Classe | Note |
|---|---|---|---|
| 16–19 | GitHub quotes | QUARANTINE | provenance debole; verificare licenza file |
| 20 | motivazionali | REJECT_POLICY | |
| 21 | manuzio scripts | ALLOW_WITH_PIN | solo tool, non corpus |
| 22 | proverbi | REJECT_POLICY | |
| 23 | Kaggle | QUARANTINE | licenza uploader |
| 24 | HF IT | QUARANTINE | card+licenza per dataset |
| 25 | Wikiquote dump XML | ALLOW_WITH_PIN | **stesso di #1**, via ufficiale |

## Fascia 26–40 Portali

Tutti **CONSULT_ONLY** (selezione singola umana). Niente mirror massivo nel tubo.

## Fascia 41–55 Psicologia istituzionale/commerciale

**REJECT_RIGHTS** / CONSULT_ONLY per spunti umani. Non ingest automatico di articoli clinici o blog.

## Fascia 56–80 Opere PD (mine)

| # | Opera | Classe | Note |
|---|---|---|---|
| 56–57 | Marco Aurelio / Seneca IT storiche | ALLOW_WITH_PIN | tono stoico: vagliare anti-prescrittivo |
| 58 | Epitteto | REJECT_POLICY | |
| 59–61 | Leopardi | REJECT_POLICY | |
| 62–63 | Guicciardini / Machiavelli | QUARANTINE | tono politico/realistico |
| 65–67, 69–70, 74–76 | Rochefoucauld, Pascal, Schopenhauer, Nietzsche, Montaigne, Emerson, Thoreau | ALLOW_WITH_PIN | solo traduzioni IT storiche pin+diritti |
| 68 | Gibran Profeta | ALLOW_WITH_PIN | gap già noto: edizione IT diritti |
| 71 | Tao / Laozi | ALLOW_NOW | già in dogana (Castellani capitoli) |
| 72 | Sun Tzu | QUARANTINE | |
| 77–80 | Allen / Fletcher / Adler / Freud | QUARANTINE–REJECT_RIGHTS | edizioni/traduzioni spesso non libere |

## Fascia 81–89 Proverbi

**REJECT_POLICY** (tutti).

## Fascia 90–100 Community

**REJECT_RIGHTS** / CONSULT_ONLY. TED sottotitoli: QUARANTINE licenza. RaiPlay: REJECT_RIGHTS.

## Top 8 per il libro (ordine dogana)

Confermato da triage strutturato (subagente 2026-12-12) su policy+REGISTRY:

| # | Fonte | Stato |
|---|---|---|
| 1 | Laozi Castellani (#71) | ALLOW_NOW (già sealed) |
| 2 | Tagore Taglialatela (#73) | ALLOW_NOW (B000/B001) |
| 3 | Leonardo Wikisource (#76) | ALLOW_NOW |
| 4 | Wikiquote IT dump (#1/#25) | ALLOW_WITH_PIN — **prossimo batch consigliato** |
| 5 | Wikisource + Liber Liber (#2/#3) | ALLOW_WITH_PIN opera-per-opera |
| 6 | Aurelio / Seneca IT (#56–57) | ALLOW_WITH_PIN (anti-prescrittivo) |
| 7 | Montaigne + Emerson IT (#70/#74) | ALLOW_WITH_PIN |
| 8 | Oracolo author_owned | già in REGISTRY (tono psiche senza scrape 41–55) |

Fuori top finché non pinmati: Gibran IT (#68 gap diritti), Gutenberg catalogo intero, IA OCR grezzo.

## Regola d’oro acquisizione

Niente “scarica tutta la lista”.  
Ogni pezzo: **pin in REGISTRY → hash → adapter formato → OCR → unitize(genre) → screen → CERTIFIED**.
