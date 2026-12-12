# Stato acquisizione fonti LMP (2026-12-12)

Mandato: [`../AUTHOR_USE_MANDATE_20261212.md`](../AUTHOR_USE_MANDATE_20261212.md)  
Indice: `lmp_sources.sqlite` ← `python -m studio.services.lmp_build_index`

## Risposte chiare ai 3 pezzi

### 1) T-PAS — «copia di lavoro» vs «via ufficiale»
- **Già usiamo il pacchetto intero** (1165 verbi) preso in precedenza via Sketch Engine.
- «Via ufficiale» = solo il form sul sito FBK. **Non serve** se tu confermi (come ora) che l’acquisizione precedente vale come permesso.
- Stato aggiornato: `AUTHOR_CONFIRMED_PRIOR_ACQUISITION`. Niente blocco.

### 2) LexIt — senza quale file?
- LexIt **non pubblica alcun file** da scaricare: esiste solo il sito web.
- **Come si risolve:** costruiamo un **sostituto** dagli stessi tipi di informazione (frasi annotate UD Italian-ISDT): frame verbo → soggetto/oggetto/…  
  Tabella `ud_verb_frame` (~1948 frame). Non è il marchio LexIt; fa lo stesso mestiere per la rete.

### 3) CompL-it — altro modo
- CLARIN web dava pagina HTML (non il file).
- **Preso da GitHub release ufficiale** CNR:  
  `CompL-it/releases/v1.0/CompL-it-2024.02.22.ttl.gz` (~24 MB)  
  → ~593 834 forme/lemmi indicizzati + glosse.

## Tabella

| Fonte | Stato | In scheda |
|---|---|---|
| T-PAS zip completo | **IN USO** (permesso autore) | slot argomentali |
| LexIt ufficiale | nessun dump | — |
| Proxy LexIt (UD) | **IN USO** | slot se manca T-PAS |
| CompL-it GitHub v1.0 | **IN USO** | glosse / tratti |
| OMW / UniMorph / Wiki / Morph | **IN USO** | come prima |

## Comandi
```text
python -m studio.services.lmp_build_index
python -m unittest studio.tests.test_lmp_enrich_g2 -v
```

## In parole semplici
T-PAS c’era già e lo usiamo. LexIt non manda file: lo sostituiamo con i dati UD. CompL-it l’abbiamo preso da GitHub invece che dal sito che non apriva.
