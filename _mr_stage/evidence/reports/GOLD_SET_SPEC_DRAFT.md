# Bozza schema gold set (>=500) — da raffinare con GPT

Scopo: calibrare la **Revisione funzionale** in Libreria (sanita' + ricollocamento + alert policy).  
Non e' un dataset per bellezza artistica (quella resta Qualita'/umano).

## Vincoli
- N >= **500** etichette utili (autore chiede soglia alta).  
- Testi: preferire **parafrasi originali** o citazioni PD gia' in policy; non dumpare opere a diritti non chiusi.  
- Bilanciare: attive sane, non attive giuste, falsi negativi rastrello (buone nascoste), falsi positivi (sporche/fuori policy tra “ammesse”).  
- Hold-out: almeno 20% non usato in calibrazione soglie.  
- Nessun LLM nel **runtime** Tracegen; GPT puo' aiutare a **preparare** il gold offline.

## Etichette proposte (draft)
| Campo | Valori |
|---|---|
| `label_sanity` | `SANA` / `SPORCA` / `DUBBIO` |
| `label_place` | `DOVREBBE_ATTIVA` / `DOVREBBE_NON_ATTIVA` / `INDIFFERENTE` |
| `label_policy` | `IN_FILOSOFIA` / `FUORI_POLICY` / `LIMITE` |
| `reasons[]` | codici: `ocr`, `non_autonoma`, `dialogo_bundle`, `motivazionale`, `slogan`, `fuori_tema`, `black_severo`, `ok_aforisma`, … |
| `source_kind` | `oracolo_owned` / `pd_tagore_like` / `pd_laozi_like` / `synthetic_gpt` / `live_library_id` |
| `split` | `train_cal` / `holdout` |

## Formato JSONL (una riga = un esempio)
```json
{"id":"g0001","text":"...","label_sanity":"SANA","label_place":"DOVREBBE_ATTIVA","label_policy":"IN_FILOSOFIA","reasons":["ok_aforisma"],"source_kind":"synthetic_gpt","split":"train_cal","notes":""}
```

## GPT deve
1. Criticare/raffinare questo schema.  
2. Proporre bilanciamento numerico su >=500.  
3. Dare istruzioni anti-bias e di revisione umana finale dell'autore.  
4. Indicare come collegare subset alle 792 frasi live (per ID) senza rompere diritti.
