# Specifica — Pilastro originale e ORIGINAL_READY
Versione 0.2 · 2026-12-12 · PREP.2 (solo specifica; nessuna GUI)
Integrazione: subagente C + fonti web verificate su IMPaCTS/READ-IT

## 1. Scopo
Definire il canale **PILASTRO_ORIGINALE** e lo stato futuro **ORIGINAL_READY** senza implementare Alias, GUI o import produttivo. Integra `CONTRATTO_SANIFICAZIONE_E_ALIAS_80_20.md` v2 (80% riflessioni / 20% consigli diretti sul libro riempito).

## 2. Due canali, un patrimonio controllato

| Canale | Ingresso | Percorso | Esito tipico |
|---|---|---|---|
| FONTE_DERIVATA | RAW storico | sanificazione → dogana → Libreria → Rastrello → Revisione → Alias interprete | alias riformulato (`ALIAS_DERIVATO`) |
| PILASTRO_ORIGINALE | pensiero già composto | import esplicito staging → stessi gate → eventuale `ORIGINAL_READY` | candidato già in stile Oracolo |

Nessun bypass di policy, diritti, sanità, whitelist, provenienza, Spezza/Mix/Qualità. Nessuna promozione automatica.

## 3. ORIGINAL_READY ≠ identity automatica

| Aspetto | ALIAS_DERIVATO | ORIGINAL_READY |
|---|---|---|
| Ingresso | Solo dopo Libreria + Review | Import esplicito; meno riscrittura obbligatoria |
| Testo finale | Riformulazione da principio | Già idoneo; principio = annotazione/revisione |
| Sorgente testuale | `source_id` + locator | Assente come citazione; no imitazione opere |
| Stati | misura → approva → applica | `CANDIDATO` → `REVISIONATO` → `ELEGGIBILE` → `APPROVATO_AUTORE` |

- **IDENTITY_UNREVIEWED** (REV.A): resta blocco Spezza/Mix; **non** promuovere a ORIGINAL_READY senza revisione diritti + autore.
- Provenienza obbligatoria: autore o agente identificato (lotto, versione), hash, diritti `AUTHOR_OWNED` / licenza compatibile / altrimenti `RIGHTS_UNKNOWN` → fail-closed.

Campi staging minimi: `id`, `text`, `role` (`RIFLESSIONE`|`CONSIGLIO_DIRETTO`|`UNKNOWN`), `principle`, `theme`, `subtheme`, `provenance`, `rights_status`, `sanity_axes`, `review_state`, `eligibility`, `source_channel`, `source_hash`, `kind`, `version`.

## 4. Pilota 500 e metriche
- 400 riflessioni + 100 consigli; lotti piccoli; secondo passaggio revisione.
- Corpus **disgiunto** da Gold SANIFY / REVIEW / ALIAS_STYLE; no hold-out come ispirazione.
- 15000 = ipotesi budget, non soglia di sufficienza per ≥100×~300.

| Famiglia | Metrica |
|---|---|
| Accettazione | % candidato → revisionato → eleggibile → approvato |
| Duplicati | esatti (norm); quasi-duplicati (soglia da congelare; embedding solo offline esterno) |
| 80/20 | ruolo sul libro composabile; UNKNOWN se non verificabile |
| Forme / lemmi | distinte normalizzate; Morph-it; novità marginale |
| Combinatoria | smoke Spezza/Mix su campione (testo nuovo ≠ idoneità) |
| Costo | ore revisione / 100 candidati |

## 5. Diritti fail-closed (entrambi i canali)
Incertezza → RIGHTS_UNKNOWN → blocco. US PD ≠ PD IT/UE senza verifica. Parafrasi quasi-identica vietata. Lock autore non bypassa diritti. Solo unità già ammissibili in batch esterni; no overlap gold.

## 6. Risorse stilistiche (verificate / corrette)
- **IMPaCTS**: Italian Multilevel Parallel Corpus for Text Simplification (~1.4M coppie original–simple) — utile a metriche di leggibilità/semplificazione, **non** a generare alias in runtime né fine-tuning Tracegen. (LREC 2026 / Papucci et al.)
- **READ-IT**: classificatore leggibilità IT (Repubblica vs Due Parole) — diagnostica esterna possibile.
- **MUSST**: acronimo da ancorare prima dell'uso produttivo; non trattare come gold Alias.
- Adiacenti utili: SARI, protocolli semplificazione, indici leggibilità IT (Gulpease) — solo valutazione esterna; non sostituiscono giudizio umano su policy/originalità/diritti.

## 7. Confronto Alias esterno (futuro; fuori runtime)
| ID | Baseline |
|---|---|
| B0 | Deterministica (regole + Morph-it; astensione se bassa confidenza) |
| B1 | GPT batch (stesso JSONL/prompt/lotto) |
| B2 | Agenti Cursor (stessi vincoli) |
| B3 | LLM locale offline (stesso prompt; hardware documentato) |

Criteri per asse: conservazione principio; originalità; naturalezza; tipo 80/20; policy; combinatoria; costo; astensione. Nessun fine-tuning; nessun LLM in Tracegen; vincitore per asse, non monolitico. Dettaglio: `Piani/.../prep2/ALIAS_EXTERNAL_BASELINES_PREP2.md`.

## 8. Autorizzazioni
PREP.2: solo specifica. Vietato GUI canale B, Alias nuovo, LOCK, CURRENT, tocco B000/blacklist/Lock live.
