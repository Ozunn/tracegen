# T-PAS — attribuzione, licenza e limiti (REV.C)

- Risorsa: **T-PAS** (Typed Predicate Argument Structures for Italian)
- Attribuzione: FBK / University of Pavia
- Citazione: Jezek et al., LREC 2014

## Licenza — stato onesto

| Fonte | URL | Affermazione |
|---|---|---|
| FBK download | https://tpas.fbk.eu/download | CC BY 3.0 Unported |
| UniPV download | https://tpas.unipv.it/download/ | CC BY-NC 4.0 (contenuto sito / pagina download) |
| Archivio Sketch Engine usato | `download_archive?corpname=tpas` | **licenza non dichiarata nel zip** |

**Status Tracegen sull'archivio acquisito: `LICENSE_UNKNOWN`.**

Non si assume che la licenza FBK CC BY 3.0 si estenda automaticamente alla copia Sketch Engine.
Nessuna integrazione produttiva non autorizzata finche' la licenza dell'archivio effettivo non e' chiarita.

## Acquisizione S00

- Canale HTTPS usato: `https://tpas.sketchengine.eu/tpas.cgi/download_archive?corpname=tpas`
- Da evitare: `http://hltdistributor.fbk.eu/` (form HTTP; non usare «Invia comunque»)
- SHA256 archivio: `030F2BD7B63968A9356E48699A4CD98E2636FC6DFC94EFB5F1730E062F8002F4`
- Byte: 36578209
- File: `datbase.json`, `examples.json`, `semantic_types.json`
- Verbi in archive: 1165 (conteggio Ledger)
- Runtime: solo `tpas_s00_frames.json` (3 lemmi: meritare, desiderare, cercare)
- Rigenerazione: `python -m symbolic.fetch_tpas_https` da `r00_u01_k0_lo`

## Limiti del checker

- Controlla se il verbo S00 ha almeno un pattern con oggetto nominale tipizzato (non idioma).
- **Non** implica che ogni sostantivo sia un oggetto semanticamente valido.
- **Non** dichiara G_sem PASS.
