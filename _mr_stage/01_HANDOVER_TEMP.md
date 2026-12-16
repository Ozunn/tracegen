# 01 HANDOVER — Libreria, GUI, Revisione funzionale (2026-12-12)

## 1. Contesto prodotto (una frase)
Tracegen costruisce un libro cartaceo A5 (*L'oracolo delle tracce*: introspezione, contemplazione, consapevolezza; riferimenti Tagore/Gibran/Laozi) con pipeline deterministica a 7 stazioni GUI, senza LLM nel runtime.

## 2. GUI attiva oggi (Editorial Studio QML)
Avvio autore: `Avvia_Tracegen.vbs` (tema scuro). Stazioni in `studio/qml/main.qml`:

| # | Stazione | Ruolo oggi |
|---|---|---|
| 1 | Vocabolario | Morph + Rastrello (albero filtri, restanti, Schede LMP) |
| 2 | Libreria | Frasi/pensieri; dogana attive/non attive; Lock Libreria; QA residui |
| 3 | Alias | Riscrittura/bozze; Lock Alias → Mix |
| 4 | Spezza | Token da alias; chip LMP/valenza |
| 5 | Mix | Famiglie simboliche; densita'; fattibilita' percorso LMP |
| 6 | Qualita' | Coda meccanica + annotazioni umane S0–S3 (bellezza) |
| 7 | Libro | Snapshot/PDF; CURRENT protetto |

Impostazioni = non stazione produttiva. Widgets legacy = non accessibile dal launcher.

## 3. Dove siamo nella checklist (11_CHECKLIST_AVANZAMENTO)
- Fasi 0–6: chiuse o chiuse* (densita' 100x300 **non** dimostrata; max 8x2).  
- Fase 7 Libreria: **IN_CORSO*** — wipe Bilara, pilastri curati, tubo corpus B000 certificato, adapter multi-formato, triage lista 100.  
- Libreria live: **792** frasi tutte `AMMESSA_MECCANICA`; vista default **solo attive** (~164); **~628 non attive** (blacklist); OCR defect/spezzate batch = 0 sul tubo.  
- Lock Libreria (= passport storico) e Lock Alias collegati alla cascata.  
- Scanner residui a bottone: **riconosciuto insufficiente** (quasi doppione dogana; live 8 flag, tutti gia' nascosti).

## 4. Problema aperto (causa della richiesta a GPT)
Serve uno strumento di **Revisione funzionale in Libreria** (non rastrello2) che:
1. Guardi la **frase intera** (sanita', unita', struttura aforistica, alert policy).  
2. Confronti il verdetto col posto attuale (attiva vs non attiva).  
3. **Proponga** ricollocamenti (buona nascosta → candidata attiva; sporca attiva → candidata non attiva).  
4. Lasci all'autore **Lock** (eccezione fuori cascata) e conferma.  
5. **Non** assegni PASS di bellezza/filosofia automatico (quello resta Qualita' + umano).

Filosofia libro: documentata in `EDITORIAL_POLICY.md`, **non** ancora un rubrico numerico calibrato. Per calibrare alert/ricollocamenti serve un **gold set grande (>=500)** etichettato.

## 5. Decisione autore (questa sessione)
- Gold set **>=500** (non 100–200); preparazione con ChatGPT.  
- Prima di implementare lo strumento serio in Agent: Must Review a GPT + brief strumenti esterni + specifica gold.  
- Niente implementazione superficiale “ora” e strumento serio “dopo”.

## 6. Architettura proposta (da validare, non ancora codice completo)
Piani di giudizio (non mescolare):
- **Rastrello**: token blacklist.  
- **Screening dogana**: unita' meccanica (gia' `phrase_screening` + OCR).  
- **Revisione funzionale (nuovo)**: profilo strutturale (porting logiche tipo aph-analyzer) + calibrazione rastrello frase-per-frase + alert temi policy; output = coda discordanti + proposte.  
- **Lock**: override autore.  
- **Qualita'**: bellezza umana.

Dipendenze candidate (da valutare GPT + PC ~<=85%):
- Core: Tracegen esistente + formule deterministiche aph-analyzer (zero dep).  
- Opz. leggere: `textstat` (Gulpease IT).  
- Opz. pesanti: LanguageTool IT locale (Java), spaCy IT piccolo.  
- Vietato runtime: LLM-judge, sentence-transformers, API cloud.

## 7. Cosa chiediamo a GPT (sintesi; dettaglio nel prompt chat autore)
1. **Come gestire questo Must Review** (lettura, check integrita', cosa NON fare).  
2. **Specifica operativa gold set >=500**: schema JSONL, etichette, bilanciamento, anti-bias, hold-out, come usare corpus Tracegen senza inventare testi protetti.  
3. **Strumenti esterni / repo / metriche / dipendenze** che potenziano sanita', detection aforismi IT, calibrazione filtri, senza violare no-LLM-runtime.  
4. **Controesempi** e criteri di prova (precision/recall proposte) prima del GO implementazione.  
5. Eventuali buchi nella proposta Revisione (UI scheda Libreria, registro esclusione, cascata).

## 8. GUI Libreria — comportamento attuale (empirico)
- Filtri: `active` (default) / `hidden` (solo non attive) / `all`.  
- Lock toggle su frase: eccezione blacklist a livello frase.  
- Contatori: in vista / attive / non attive / residui.  
- Causa certa demo: `son` non in blacklist → «I rami son radici…» attiva; fiore nascosta per `sei/fiore/cuor`.  
- Test: `test_library_lock_qa` (+ cascade/curation/seal) **24 PASS** nel batch di questo pacchetto.

## 9. Limiti onesti
- 100x300 non dimostrato.  
- Gibran IT PD non acquisito.  
- Scanner residui a bottone da ritirare/assorbire nella Revisione.  
- Working tree non pulito: baseline = commit + nota working tree.  
- Coerenza “filosofica” automatica **non** certificabile senza gold calibrato.

## 10. Prossimo passo dopo risposta GPT
Autore consegna gold (>=500) + scelte dipendenze → Cursor implementa Revisione funzionale completa in un colpo (GUI+motore+test+prove), non a pezzi superficiali.
