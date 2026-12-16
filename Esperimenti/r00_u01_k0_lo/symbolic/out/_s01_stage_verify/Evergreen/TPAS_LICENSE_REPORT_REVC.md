# Report T-PAS — licenza e copertura (Prompt 032 REV.C)

## Acquisizione

| Campo | Valore |
|---|---|
| Canale | HTTPS Sketch Engine SkEma |
| URL | `https://tpas.sketchengine.eu/tpas.cgi/download_archive?corpname=tpas` |
| SHA256 archivio | `030F2BD7B63968A9356E48699A4CD98E2636FC6DFC94EFB5F1730E062F8002F4` |
| Byte | 36578209 |
| File | `datbase.json`, `examples.json`, `semantic_types.json` |
| Verbi in archive | 1165 |
| Release/label | **non dichiarata** nel zip (`corpname=tpas`) |
| Estrazione | filter lemmi S00: meritare, desiderare, cercare → `tpas_s00_frames.json` |

## Licenze dichiarate altrove (non assunte sull'archivio)

- FBK `https://tpas.fbk.eu/download` → **CC BY 3.0 Unported**
- UniPV `https://tpas.unipv.it/download/` → **CC BY-NC 4.0** (pagina sito/download)

**Status Tracegen sull'archivio acquisito: `LICENSE_UNKNOWN`.**

La licenza FBK non si estende automaticamente alla copia Sketch Engine.
Nessuna integrazione produttiva non autorizzata.

## Checker S00

- Pattern dei 3 verbi: presenza di almeno un pattern con oggetto nominale tipizzato (non idioma).
- **Limite**: un verbo che ammette OD nominale **non** accetta ogni sostantivo.
- **Non** dichiara G_sem PASS.
- Perimetro: ricerca S00; non motore valenziale generale S01.

## Componenti consegnati

- `Esperimenti/r00_u01_k0_lo/symbolic/tpas_valence.py`
- `Esperimenti/r00_u01_k0_lo/symbolic/fetch_tpas_https.py`
- `Esperimenti/r00_u01_k0_lo/data/tpas/tpas_s00_frames.json` (subset)
- `Esperimenti/r00_u01_k0_lo/data/tpas/ATTRIBUTION.md`

Il database intero (~36 MB) non e' obbligatorio nel Must Review se e' presente il subset + script di fetch.
