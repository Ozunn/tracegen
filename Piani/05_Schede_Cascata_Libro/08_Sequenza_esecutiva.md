# 08 — Sequenza esecutiva (no implementazione al buio)

**Questo file ordina il lavoro. Non è un GO automatico.**  
Ogni blocco richiede: studio fonti → piano esecutivo breve → mandato/GO → codice → prove in GUI → Must Review se richiesto.

## Sequenza obbligatoria (concordata in chiacchierata)

```
0. Consapevolezza (QUESTO PACCHETTO)     ← FATTO
1. Setaccio vocabolario → esclusioni/ammesse  ← FATTO
2. Nucleo porte da LMP_FIELDS (+ mappa)       ← FATTO (12 + LMP_DOORS_CORE)
3. Schede su tutte le ammesse (alias inclusi) + UI  ← prossimo
4. Collegare unificatore/rete alla cascata (Spezza/Mix)
5. Qualità: botta finale + diagnostica legata alle stesse porte
6. Riprova pipeline (scale crescenti verso 100×~300; no falsi verdi)
7. Se incoraggia → acquisire più sorgenti (G2) e ripetere profili
8. Solo dopo: preflight/matrice/CP-SAT verso scala 100×~300
```

**Obbligo metodo:** ogni blocco rispetta `Evergreen/METODOLOGIA_FASE_PER_FASE.md`
(smontare → studiare locale+rete → alternative → logica → codice → GUI → ledger).  
**STOP decisionale (anche Agent mode):** su biforcazioni, dopo studio online, chiedere all’autore (AGENTS §11d) prima del patch.  
**Traccia:** aggiornare [`11_CHECKLIST_AVANZAMENTO.md`](11_CHECKLIST_AVANZAMENTO.md) a ogni chiusura di fase.  
Target densità: `PRODUCT_TARGET_BOOK_SCALE.md` v1.1 (~300, non 60).

## Blocco 0 — Consapevolezza (done quando questo pacchetto è letto)

- [ ] Autore e agente hanno letto `00_INDICE` … `10_Link_diretti`
- [ ] Nessuna feature LMP GUI/Mix senza aver riaperto `07_Risorse_motivi_studio`

## Blocco 1 — Setaccio — FATTO (2026-12-12)

Studio: contratto pipeline Vocabolario; `vocab_*`; ledger 036-G1 / 038.  
Output: classify v2 + zipf soft + registro; GUI stato/comune.  
Stop se: auto-AMMESSA di massa senza prova. *(rispettato)*

## Blocco 2 — Mappa porte — FATTO (2026-12-12)

Studio: `LMP_FIELDS.json`; SPEC; dialogo selettivo; HPSG/OntoLex-Morph.  
Output: `LMP_DOORS_CORE.json` + `12_MAPPA_PORTE_LMP.md` + tab GUI Porte.  
Stop se: si implementa UI schede-per-forma senza questa tabella. *(rispettato; schede = blocco 3)*

## Blocco 3 — Schede + UI

Studio: `profile_lmp.py`, INTEGRAL_PROFILING, DESKTOP spec.  
Output: tab Profili; ogni ammessa ha scheda; UNKNOWN/N/A visibili; elenco domande consultabile.  
Stop se: schede solo file JSON fuori GUI (viola AGENTS §24).

## Blocco 4 — Cascata motore

Studio: unifier, morph_lock, verify_trace, mix_*; SYMBOLIC_PATH.  
Output: Mix rifiuta pool senza porte chiuse; archi da unificazione.  
Stop se: si alza densità senza rete.

## Blocco 5 — Qualità coda

Studio: contratto §06; quality_service; separazione livelli.  
Output: FAIL/UNKNOWN semantici e di percorso collegati a snapshot; non PASS finti.  
Stop se: Qualità usata per “perdonare” buchi geometrici a monte.

## Blocco 6 — Prova pipeline

- Scala piccola vera + caso impossibile dichiarato
- Dual-run / verificatore indipendente dove richiesto
- Nessun LOCK/CURRENT
- Confrontare: ammesse N, porte chiuse %, densità FEASIBLE, FAIL Qualità

## Blocco 7 — Più sorgenti

Solo se Blocco 6 incoraggia.  
Ordine SOURCES: Wikizionario/wordfreq/UniMorph prima delle NC.  
Ogni acquisizione → ledger + hash + licenza.

## Blocco 8 — Scala matematica libro

capacity, preflight, discovery CP-SAT, diversità pagine.  
Target 100×~300 resta; se INFEASIBLE mostrare ostacolo (pool/porte/layout/diritti).

## Cosa non fare mai in questa sequenza

- Implementare “un pezzetto Mix” ignorando schede
- Riempire UNKNOWN con LLM gold
- Promuovere T-PAS/CompL-it in produttivo senza licenza
- Dichiarare 100×300 (o qualsiasi densità) raggiunto con fixture o densità falsa
- Aprire S03 / LOCK di sfuggita

## Must Review / supervisione

Formato: [`Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md`](../../Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md)  
Registro componenti a inizio/fine mandato: `COMPONENT_REGISTRY.*`

## In parole semplici

Prima capire e setacciare, poi domande-porte, poi schede visibili, poi collegarle a Mix, poi Qualità, poi prova, poi (solo se va bene) nuove fonti. Saltare i passi = odissea al buio.
