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

## Allineamento matrice strumenti (ricerca + misura)
Fonte ricerca: subagente OCR/post-correzione PREP.2. Fonte misura: spike 068.

| Classe | Strumenti | Nota empirica |
|---|---|---|
| CORE | ftfy, Morph-it, regole B2 su corpus_ocr | B2 >> B0/B1 sui 111 |
| CORE QA (non OCR-repair) | RapidFuzz | delta OCR-repair = 0 su calib; resta utile dedup |
| OPZIONALE spike | SymSpellPy, pySBD (prosa), Lingua, LT, Tesseract | non in runtime; solo PROPOSE |
| NO_RUNTIME | fastText produttivo, OCR-D stack | metodo CER/WER sì; deploy no |

Nessun aggiornamento Must Review richiesto: allineamento documentale post-consegna.

## QA avversariale (subagente D) — vincoli su AUTO_SAFE
Fonte: triangolazione calib 111 + corpus_ocr + contratto v2. Le misure B2 (63/85 exact) **non** autorizzano AUTO_SAFE globale.

### Regole consolidate
- Etichetta calib REPAIR_CANDIDATE ≈ contratto PROPOSE_REPAIR, **non** AUTO_SAFE.
- Tutti i g7-* sintetici: SYNTHETIC_KNOWN_PARENT_NOT_AUTO_SAFE_CERTIFICATE.
- **25** NEEDS_CONTEXT devono restare astensione anche se lo strip del marcatore migliora l'aspetto (spike: false_abstain_repair=0).
- Join Morph solo se almeno un frammento **non** e' in lessico (protegge KEEP tipo *Una volta* / *Non ostante*).
- Digit Morph univoco e meta-strip: restano **PROPOSE_REPAIR** finche' non freeze rubrica.
- _BROKEN_WORDS hardcoded in corpus_ocr: non promuovere ad AUTO_SAFE senza audit per pattern.
- Testo riparato ≠ messaggio idoneo Alias ≠ diritti OK (es. g7-0481, g7-0445, g7-0532).

### Controesempi prioritari da tenere in regressione futura
- KEEP: sanify-new-003, sanify-new-015, sanify-new-009
- NEEDS_CONTEXT: g7-0511, g7-0523, sanify-new-010
- REPAIR non AUTO: g7-0478, g7-0516, sanify-new-020
"@

@'
# QA avversariale sanificazione — PREP.2
Versione 0.1 · 2026-12-12 · solo studio

## Verdetto
B2 migliora CER/exact sul calib, ma **AUTO_SAFE globale sarebbe pericoloso**.
Promuovere solo trasformazioni meccaniche dimostrabili (NFC, soft hyphen, hyphen-EOL dimostrato, encoding dimostrato).
Tutto il resto: PROPOSE_REPAIR o NEEDS_CONTEXT.

## Classi di rischio
1. False join (compresi pattern Tagore in corpus_ocr)
2. Digit→lettera ambigue / RapidFuzz aggressivo
3. Strip meta che maschera confini unita'
4. Completamento tronchi senza fonte
5. Flattening \n→spazio che fonde unita' documentali
6. Confusione recuperabilita' / policy / Alias / diritti

## Metriche avversariali obbligatorie (prossimo freeze)
- false_repair_on_abstain (gia' 0 su B2 spike)
- healthy_regressed su KEEP
- exact solo su REPAIR_CANDIDATE
- meaning_risk CER
- recall recupero per mutazione (SPLIT ancora debole: 6/24)
- tasso AUTO_SAFE errato su PROPOSE/NEEDS (deve restare 0)

Dettaglio id: report subagente D; sintesi in SPIKE_SANIFY_EMPIRICO.md sezione avversariale.
'@ | Set-Content -Path "Piani\05_Schede_Cascata_Libro\prep2\QA_AVVERSARIALE_SANIFY.md" -Encoding utf8

Add-Content -Path "Evergreen\LMP\RESEARCH_LEDGER.md" -Value @"

## Voce 072 — QA avversariale sanify (AUTO_SAFE limits)
- Problema: evitare promozione silenziosa di B2 / corpus_ocr ad AUTO_SAFE
- Data: 2026-12-12
- Fonti: SANIFY_CALIBRAZIONE 111; contratto v2; report subagente D; spike 068
- Evidenza: REPAIR_CANDIDATE != AUTO_SAFE; 25 NEEDS_CONTEXT; rischio false join/meta/digit; testo riparato != idoneita' Alias
- Decisione: B2 resta spike/PROPOSE; doc prep2/QA_AVVERSARIALE_SANIFY.md; nessuna promozione runtime
