# Corpus Tracegen — tubo sigillato (AGENTS 11b–11f)

Zone immutabili (pratica professionale: data contract + provenance per campione):

| Zona | Contenuto | Regola |
|---|---|---|
| `00_manifests` | Pin sorgente (URL, hash atteso, diritti, rifiuto policy) | Niente download senza pin |
| `10_raw` | Byte scaricati intatti | Mai sovrascrivere |
| `20_normalized` | OCR clean + Unicode | Deterministico, versionato |
| `30_units` | Unita' pensiero (merge spezzate / split) | Adapter per genere |
| `40_screened` | Solo AMMESSA_MECCANICA + diritti | Fail-closed |
| `50_certified` | Pronto per Libreria Studio | Serve `checks.json` OK |

Alias offline (scelta autore **A**): `alias_offline/INBOX` → prep esterna → `OUTBOX` → import Studio.  
Niente LLM nel runtime Tracegen.

Policy: rispettare `Evergreen/EDITORIAL_POLICY.md` (REJECTED: Leopardi, Epitteto, Bilara, proverbi Tatoeba…).

## Adapter formati (riconoscimento automatico)

| Adapter | Input tipico | Uso |
|---|---|---|
| `jsonl_rows` | `.jsonl` Tracegen / ITALIAN_LIBRARY | aforismi già unitizzati |
| `json_list` | `.json` author→quotes | dataset GitHub curati |
| `txt_lines` | `.txt` una riga = un pensiero | seed / Leonardo |
| `gutenberg_txt` | Gutenberg plain | taglia header/footer PG |
| `csv_column` | `.csv` | colonne text/quote |
| `epub_plain` | `.epub` Liber Liber | XHTML→paragrafi |
| `wikiquote_xml` | dump `pages-articles(.bz2)` | citazioni `*`; esclude Proverbi |

Ingresso unico: `corpus_ingest.ingest_source(source_id)` → zone → `CERTIFIED.json`.  
Triage lista 1–100: `SOURCE_TRIAGE_LISTA100.md`.
