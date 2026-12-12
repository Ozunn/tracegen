# 05 — Schede LMP, cascata pipeline, libro (piano da chiacchierata 2026-12-11)

**Stato:** PIANO DI CONSAPEVOLEZZA E SEQUENZA — **non** mandato di implementazione approvato.  
**Regola d’oro:** non implementare al buio. Ogni fase esecutiva richiede: rilettura fonti collegate + GO autore/supervisione.

Questo pacchetto raccoglie **tutto** quanto concordato nella lunga chiacchierata su:

- pezzi LMP / schede profilo lasciati fuori dalla pipeline Editorial Studio (036);
- setaccio sensato del vocabolario (ammesse / esclusioni);
- schede tipo “Chrome” in Vocabolario + profilo su **ogni** forma ammessa (alias inclusi);
- risoluzione onesta degli UNKNOWN;
- rete geometrica SI/NO (matrice / stati / unificazione);
- cascata Vocabolario → … → Mix → Qualità → Libro;
- testa (schede) vs coda (Qualità) per la semantica;
- motivi degli strumenti studiati e obbligo di ri-studiare prima del codice;
- fill sensato del libro senza improvvisazione.

## File del pacchetto

| File | Contenuto |
|---|---|
| [01_Diagnosi_e_obiettivi.md](01_Diagnosi_e_obiettivi.md) | Cosa manca, obiettivo libro, vincoli 036/REV.A, verdetti |
| [02_Setaccio_vocabolario.md](02_Setaccio_vocabolario.md) | Fase 1: scrematura, blacklist, ammesse |
| [03_Schede_profilo_e_domande.md](03_Schede_profilo_e_domande.md) | Origine 173 domande, senso, nucleo porte vs soft, UI schede |
| [04_Rete_UNKNOWN_matrice.md](04_Rete_UNKNOWN_matrice.md) | SI/NO su (stato,lettura), UNKNOWN, matrice sparsa |
| [05_Cascata_pipeline.md](05_Cascata_pipeline.md) | Come le risposte devono piovere stazione per stazione |
| [06_Testa_coda_semantica.md](06_Testa_coda_semantica.md) | Schede = geometria; Qualità = botta finale |
| [07_Risorse_motivi_studio.md](07_Risorse_motivi_studio.md) | Inventario risorse: stato, perché, cosa fare |
| [08_Sequenza_esecutiva.md](08_Sequenza_esecutiva.md) | Ordine obbligatorio: studio → setaccio → schede → prova → sorgenti |
| [09_Checklist_copertura.md](09_Checklist_copertura.md) | Checklist: nulla della chiacchierata tralasciato |
| [10_Link_diretti.md](10_Link_diretti.md) | Percorsi repo + URL esterni da studiare |
| [11_CHECKLIST_AVANZAMENTO.md](11_CHECKLIST_AVANZAMENTO.md) | **Viva:** fasi FATTO/TODO fino a copertura 100×~300 |
| [12_MAPPA_PORTE_LMP.md](12_MAPPA_PORTE_LMP.md) | Fase 2: nucleo porte (JSON + GUI tab Porte) |
| [13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md](13_ADDENDUM_OPZIONE_B_UNIFICAZIONE.md) | Ricerca B-lite Spezza/Mix; citato in checklist |
| [14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md](14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md) | Audit: UNKNOWN + Mix non consuma porte |
| [15_ADDENDUM_FONTI_PER_OGNI_BUCO.md](15_ADDENDUM_FONTI_PER_OGNI_BUCO.md) | Piano fonti 1-a-1; vetrina prima della fase 4 |

## Relazione con altri piani

- Indice generale: [`../00_INDICE.md`](../00_INDICE.md)
- Pipeline GUI storico: [`../03_Tecnica/16_PIPELINE_GUI.md`](../03_Tecnica/16_PIPELINE_GUI.md)
- Fonti/ricerca storico: [`../02_Ricerca/04_Fonti_e_strumenti.md`](../02_Ricerca/04_Fonti_e_strumenti.md), [`../02_Ricerca/05_Lessico_e_semantica.md`](../02_Ricerca/05_Lessico_e_semantica.md)

## Invarianti (non negoziabili in questo piano)

- Nessun LOCK / CERTIFIED / promozione CURRENT / apertura S03 senza mandato.
- Nessun LLM giudice nel runtime Tracegen.
- UNKNOWN ≠ FAIL e UNKNOWN ≠ VALIDATED; non inventare fatti.
- Studio prima del codice; misurare utilità, non prestigio risorsa.
- Target prodotto attivo: ≥100 pagine × **~300** forme distinte (`Evergreen/PRODUCT_TARGET_BOOK_SCALE.md` v1.1;
  `Evergreen/CHIARIMENTO_DENSITA_E_METODO_20261211.md`). La ~60 era stima prudente GPT; non abbassare di nascosto.
- Metodologia obbligatoria: `Evergreen/METODOLOGIA_FASE_PER_FASE.md` (studio → logica → codice; anche subagenti).
- STOP decisionale in Agent mode (AGENTS §11d): domande all’autore su biforcazioni, dopo studio online.
- Avanzamento fasi: [`11_CHECKLIST_AVANZAMENTO.md`](11_CHECKLIST_AVANZAMENTO.md).

## In parole semplici

Qui c’è la mappa di quello che abbiamo deciso a parole: prima capire e setacciare, poi schede oneste, poi far scorrere le regole in tutta la macchina del libro, senza costruire pezzi a caso.
