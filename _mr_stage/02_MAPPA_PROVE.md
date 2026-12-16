# 02 MAPPA PROVE — dove trovare le evidenze

## Nucleo pacchetto
| Percorso ZIP | Contenuto |
|---|---|
| `00_LEGGIMI.md` | Ingresso |
| `01_HANDOVER_TEMP.md` | Stato + direzione + richiesta GPT |
| `02_MAPPA_PROVE.md` | Questa mappa |
| `03_AUTORE_COLLAUDO.md` | Collaudo GUI |
| `checks.json` | Criteri/test macchina |
| `manifest.json` | Hash file allegati + baseline |
| `replay/COMMANDS.md` | Comandi riproduzione test |

## Checklist e policy
| Percorso | Perche' |
|---|---|
| `sources/Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md` | Dove siamo / fasi |
| `sources/Evergreen/EDITORIAL_POLICY.md` | Filosofia libro + esclusioni |
| `sources/Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md` | Formato Must Review v2 |
| `sources/Evergreen/RASTRELLO_CASCADE_CONTRACT.md` | Cascata black/passport |
| `sources/Evergreen/PRODUCT_TARGET_BOOK_SCALE.md` | Target 100x~300 |
| `sources/Evergreen/LMP/RESEARCH_LEDGER.md` | Voce 067 lock/QA (+ contesto 061–066) |

## Codice critico Libreria / lock / viste
| Percorso | Ruolo |
|---|---|
| `sources/studio/services/library_lock.py` | Lock Libreria (= passport) |
| `sources/studio/services/library_qa_scan.py` | Scanner residui (da supersedere) |
| `sources/studio/services/rastrello_cascade.py` | Viste active/hidden/all + cascade |
| `sources/studio/services/phrase_screening.py` | Dogana meccanica |
| `sources/studio/services/corpus_ocr.py` | OCR / still_broken |
| `sources/studio/services/identity_pool.py` | Alias locked → Mix |
| `sources/studio/qml/stations/LibraryPage.qml` | UI Libreria |
| `sources/studio/qml/components/LibraryPreviewPane.qml` | Anteprima + lock |
| `sources/studio/bridge.py` / `bridge_ops.py` | Bridge GUI |

## Test e report
| Percorso | Nota |
|---|---|
| `sources/studio/tests/test_library_lock_qa.py` | Lock + visibility + OCR |
| `sources/studio/tests/test_rastrello_cascade.py` | Cascata |
| `sources/studio/tests/test_library_curation_fase7.py` | Cura pilastri |
| `sources/studio/tests/test_corpus_seal_b000.py` | Tubo B000 |
| `evidence/tests/UNITTEST_LIBRARY_BATCH.txt` | Output unittest di questo pacchetto |
| `evidence/reports/library_qa_residuals.json` | Ultima scansione residui (8 flag) |
| `evidence/reports/GOLD_SET_SPEC_DRAFT.md` | Bozza schema gold richiesto a GPT |

## Fuori ZIP (repo, su richiesta)
- `studio/data/` progetto autore (frasi live 792) — non incluso (pesante/privacy).  
- Screenshot GUI freschi — non inclusi; collaudo = `03_AUTORE_COLLAUDO.md`.  
- Vecchio Must Review 036 REV.A → `Evergreen/archive_must_review/`.
