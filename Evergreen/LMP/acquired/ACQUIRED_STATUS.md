# Stato acquisizione fonti LMP (2026-12-12)

Mandato: [`../AUTHOR_USE_MANDATE_20261212.md`](../AUTHOR_USE_MANDATE_20261212.md)  
Indice: `lmp_sources.sqlite` (generato da `python -m studio.services.lmp_build_index`)

| Fonte | Stato locale | Licenza dichiarata | In scheda LMP |
|---|---|---|---|
| Morph-it | già in lab | CC BY-SA / LGPL | OBSERVED |
| MultiWordNet (OMW) | `omw/wn-data-ita-mwn.tab` | CC BY 3.0 | `semantics.synset_ids` |
| ItalWordNet (OMW) | `omw/wn-data-ita-iwn.tab` | ODC-BY | stesso |
| UniMorph IT | `unimorph/ita` | CC BY-SA 3.0 | `morphology.unimorph_feats` |
| Wikizionario (Kaikki) | `wiktionary/it-extract.jsonl.gz` | CC BY-SA 4.0 | `semantics.definition_ref` |
| T-PAS (Sketch Engine zip) | `tpas/tpas_secure.zip` → 1165 verbi | LICENSE_UNKNOWN + mandato | `syntax.argument_slots` |
| T-PAS FBK form ufficiale | **serve tuo form** su tpas.fbk.eu/download | CC BY 3.0 (pagina) | quando consegni ZIP |
| LexIt | solo sito web | export non disponibile | BLOCKED_EXPORT |
| CompL-it | URL CLARIN 404 / login | CC BY-NC-SA | BLOCKED_EXPORT |
| UD Italian-ISDT train | `ud/it_isdt-ud-train.conllu` (~18 MB) | CC BY-NC-SA 3.0 tipica | file locale; adapter stats **prossima passata** |
| wordfreq | già soft in Vocabolario | Apache + CC BY-SA dati | soft |

## Comandi
```text
python -m studio.services.lmp_build_index
python -m unittest studio.tests.test_lmp_enrich_g2 -v
```

## In parole semplici
Abbiamo scaricato e collegato le fonti che si possono prendere da soli.
T-PAS ufficiale FBK e CompL-it/LexIt richiedono ancora un passaggio tuo o non hanno dump.
La scheda parola in Tracegen ora mostra anche queste fonti quando ci sono.
