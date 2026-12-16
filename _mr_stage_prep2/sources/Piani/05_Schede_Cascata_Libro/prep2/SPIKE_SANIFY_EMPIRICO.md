# Spike empirico sanificazione — PREP.2
Data: 2026-12-12 · Replay: `python studio/spikes/sanify_prep2/run_spike_calib.py`

## Perimetro
- 111 casi `studio/data/goldprep/sanify_calib/SANIFY_CALIBRAZIONE.jsonl` (solo `train_cal`; nessun hold-out).
- Vendor isolato: `studio/spikes/sanify_prep2/vendor` (rapidfuzz, pysbd, symspellpy).
- Nessuna modifica a Libreria live / blacklist / Lock / B000.

## Pipeline confrontate
| ID | Metodo | Exact vs ref (85) | Repairable exact (69) | mean CER | false repair su NEEDS_CONTEXT |
|---|---|---:|---:|---:|---:|
| B0 | `corpus_ocr` attuale | 12 (14%) | 0 (0%) | 0.154 | 0 |
| B1 | ftfy + B0 | 14 (16%) | 0 (0%) | 0.153 | 0 |
| B2 | ftfy + meta-strip + digit Morph univoco + join Morph conservativo + B0 | **63 (74%)** | **48 (70%)** | **0.004** | **0** |
| B3 | B2 + RapidFuzz Morph (bucket) | 63 (74%) | 48 (70%) | 0.004 | 0 |

### B2 per mutazione
- INSERT_EDITORIAL_META: 22/22 exact  
- DIGIT_SUBSTITUTION: 20/23 exact (cifra sintetica `7` → lettera se candidata Morph-it univoca)  
- SPLIT_WORD: 6/24 exact (molti KEEP: entrambi i frammenti già in Morph-it → niente join forzato)  
- TRUNCATED_WITH_MARK: 0 exact (niente ref; azione NEEDS_CONTEXT)  
- NONE / candidati: 15/20 exact  

## Dipendenze
| Tool | Esito spike | Licenza/nota | Runtime Tracegen |
|---|---|---|---|
| ftfy | utile encoding | already present | candidato future AUTO_SAFE encoding |
| Morph-it 048 | essenziale join/digit | già in repo | già usato |
| RapidFuzz | nessun guadagno su B2 qui | MIT; vendor spike | non obbligatorio |
| pySBD | probe unità OK | vendor spike | eventuale unitize staging |
| SymSpellPy | installato vendor; non batte Morph digit univoco su questo set | dizionario IT da costruire | non in runtime |
| Lingua / fastText | non installati | pesanti / modelli | NOT_TESTED |
| LanguageTool | non installato | JVM/server | NOT_TESTED offline portable |
| Tesseract | no batch scansioni PREP.2 | — | NOT_TESTED |
| OCR-D | solo metodologia CER/WER e detector→corrector | non runtime Windows portable | riferimento metriche |

## Decisioni (PREP.2)
1. **EVIDENZA:** B0 insufficiente sui 111 casi sintetici di calibrazione.  
2. **PROPOSTA:** sanificazione pre-Libreria basata su regole calibrate + Morph-it; AUTO_SAFE solo per trasformazioni meccaniche (NFC, soft hyphen, meta editoriale tipizzata, digit univoco Morph).  
3. **LIMITE:** split con entrambi i pezzi lessicali richiede PROPOSE_REPAIR / contesto, non join cieco.  
4. **TEOREMA operativo:** forma recuperabile ≠ significato inventabile; truncations restano NEEDS_CONTEXT.  
5. Nessuna promozione CURRENT / LOCK; nessun GO produttivo finché rubrica e benchmark non sono frozen.
