# Specifica — Pilastro originale e ORIGINAL_READY
Versione 0.1 · 2026-12-12 · PREP.2 (solo specifica; nessuna GUI)

## 1. Scopo
Definire il canale **PILASTRO_ORIGINALE** e lo stato futuro **ORIGINAL_READY** senza implementare Alias, GUI o import produttivo. Integra `CONTRATTO_SANIFICAZIONE_E_ALIAS_80_20.md` v2 (80% riflessioni / 20% consigli diretti sul libro riempito).

## 2. Due canali, un patrimonio controllato

| Canale | Ingresso | Percorso | Esito tipico |
|---|---|---|---|
| FONTE_DERIVATA | RAW storico | sanificazione → dogana → Libreria → Rastrello → Revisione → Alias interprete | alias riformulato |
| PILASTRO_ORIGINALE | pensiero già composto | import esplicito → controlli → eventuale Alias ORIGINAL_READY | candidato già in stile Oracolo |

Nessun bypass di policy, diritti, sanità, whitelist, provenienza, Spezza/Mix/Qualità.

## 3. ORIGINAL_READY ≠ identity automatica
- **ORIGINAL_READY**: record Alias (futuro) che dichiara che il testo è già formulato nello stile editoriale e **non richiede** una seconda riscrittura automatica, ma **richiede** revisione umana/processo di ammissione.
- **IDENTITY_UNREVIEWED** (storico REV.A): blocco/freeze per testi non revisionati; non è un canale produttivo.
- Vietato promuovere ORIGINAL_READY per sola presenza di etichetta positiva o generazione esterna.

Campi minimi previsti (staging, non runtime):
`id`, `text`, `role` (`RIFLESSIONE`|`CONSIGLIO_DIRETTO`|`UNKNOWN`), `principle` (opz.), `theme`, `subtheme`, `provenance` (autore|GPT|Cursor|altro + lotto/versione), `rights_status`, `sanity_axes`, `review_state`, `eligibility`, `source_channel=PILASTRO_ORIGINALE`.

## 4. Pilota 500 (proposta)
- 400 riflessioni + 100 consigli diretti.
- Corpus produttivo **separato** da Gold SANIFY / REVIEW / futuro ALIAS_STYLE.
- Non usare hold-out Gold come ispirazione produttiva.
- Metriche: resa revisione; duplicati esatti; quasi-duplicati (soglia da congelare); ripetizioni concettuali; forme distinte; lemmi; novità lessicale marginale; distribuzione ruolo; strutture grammaticali; compatibilità combinatoria (post Spezza/Mix, non solo conteggio frasi).
- 15000 pensieri = ipotesi di budget, **non** soglia di sufficienza per ≥100×~300.

## 5. Quota 80/20
Si misura sul **risultato del libro riempito** (tracce distinte componibili), non solo sul numero di alias importati. Arrotondamento intero dichiarato. Ambiguità → UNKNOWN.

## 6. Confronto Alias esterno (futuro, fuori runtime)
1. GPT esterno in batch  
2. Agenti Cursor  
3. LLM locale offline esterno  
4. Baseline deterministica (template/regole)  

Criteri comuni: fedeltà al principio, originalità lessicale, policy, 80/20, costi, offline. Nessun LLM in Tracegen; nessun fine-tuning in PREP.2.

## 7. Risorse stilistiche (studio)
- IMPaCTS: corpus IT semplificazione parallelizzata — utile a metriche di leggibilità, non a generare alias in runtime.
- READ-IT: classificatore leggibilità IT — possibile diagnostica esterna.
- MUSST / metafore letterarie IT: riferimenti per figurative language; non gold Alias.
Licenze da verificare prima di qualsiasi uso batch.

## 8. Autorizzazioni
PREP.2: solo specifica e metriche. Vietato: GUI canale B, Alias nuovo, LOCK, CURRENT, tocco B000/blacklist/Lock live.
