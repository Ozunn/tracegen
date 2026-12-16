# TRACEGEN — Mandato 036 REV.A — Addendum decisionale

Data: 11 dicembre 2026  
Stato: **GO** (inoltrato dall'autore). Integra `MANDATO_036_PIPELINE_A5.md` e REV.A; non sostituisce i requisiti.

## Decisioni operative

1. **STOP-B condizionato.** Per la chiusura 036 REV.A il target operativo era ≥100p A5 × ~60 forme distinte/pagina (stima prudente allora vigente). **Supersessione densità (11/12/2026):** target prodotto attivo = ≥100p A5 × **~300** forme distinte/pagina — vedi `CHIARIMENTO_DENSITA_E_METODO_20261211.md` e `PRODUCT_TARGET_BOOK_SCALE.md` v1.1; le prove 100×60 restano evidenza intermedia. Vincoli rispettati, PDF fedele. Chiusura PARTIAL ammessa solo dopo fix architetturali + ricerca ragionevole + A–H dell'addendum. Distinguere FEASIBLE / OPTIMAL / INFEASIBLE / UNKNOWN / BLOCKED. Separare LAYOUT_VALID, FORMAL_PATH_VALID, LINGUISTIC_RULES_VALID, EDITORIAL_STATUS, RIGHTS_STATUS, PDF_VALID. Nessuna certificazione alla chiusura.

2. **OR-Tools:** prima costruttivo puro Python; OR-Tools solo se utile e portable-compliant; verificatore indipendente dal generatore.

3. **Pilota alias:** selezione autonoma assistita (agente + audit critico); stati SCREENED_MECHANICALLY / AI_PROPOSED / AI_REVIEWED / EXPERIMENTAL_ELIGIBLE / APPROVED_AUTHOR / REJECTED / UNKNOWN; mai APPROVED_AUTHOR inventato.

4. **Identity:** FREEZE non purge; escludere IDENTITY_UNREVIEWED dal pool produttivo; IDENTITY_RETAINED_WITH_REASON ammessa solo con valutazione esplicita.

5. **Diritti:** quarantena preventiva; RIGHTS_UNVERIFIED; no Tagore/Castellani senza verifica edizione/traduzione; fixture originali per meccanica.

6. **Gate 035:** classificare ogni FAIL (REGRESSIONE_REALE / FIXTURE_OBSOLETA / CONTRATTO_SUPERATO / TEST_INADEGUATO / UNKNOWN); contratto pipeline 036 prevale se incompatibile; non cancellare i test.

7. **Budget:** max 8 cicli significativi; checkpoint PARTIAL a fine budget.

8. **Replay:** staging autosufficiente minimale; verificare estraendo ZIP in cartella separata.

9. **DENSITY_MAX=8:** rimuovere come vincolo artificiale; densità richiesta ≠ effettiva se diverge; no clamp silenzioso.

10. **PDF:** dimostrare causa; preferire fix QPdfWriter; verifica PyMuPDF/Poppler tutte le pagine; test densità alta.

11. **104×2:** `INVALID_DIAGNOSTIC` storico; non fronte.

12. **Ordine:** percorso critico matematico → linguistico/PDF paralleli → integrazione.

13. **Produttività:** costruire conformi, non solo rifiutare.

14. **Invarianti:** GUI 7 stazioni; no S03; rettangolo non autorizzato; CURRENT protetto; R00/S02 PARTIAL; no LOCK.
