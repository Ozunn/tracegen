# Tracegen LMP — pacchetto di specifica
Da integrare negli Evergreen dopo supervisione. Non contiene nuovi dati lessicali scaricati, né implementazione completa di Tracegen.
- LMP_SPEC.md: architettura, metodo, formule, gate e prove obbligatorie (addendum densità ~300 del 11/12/2026).
- LMP_SOURCES.md: fonti primarie e limiti di licenza, ricerca al 10 dicembre 2026.
- LMP_FIELDS.json: registro iniziale machine-readable delle dimensioni da implementare e popolare con evidenze, non schede già popolate.
- LMP_DOORS_CORE.json: mappa porte (classe, stazione, observe_path) estratta dal registro; consultabile in GUI Vocabolario → Porte profilo (`studio/services/lmp_doors.py`).
- RASTRELLO_FILTERS.json + `../RASTRELLO_MANIFESTO.md`: filtri del rastrello Vocabolario (checkbox); solo `implemented=true` eseguibili.
Il mandato integra/specializza Prompt 030 REV.B e addendum; non apre fasi, non modifica roadmap e non autorizza nuovi profili di navigazione. Non sostituire i dati effettivi con questo registro. Conservare una sola configurazione attiva e storico Git.
Target prodotto libro: `../PRODUCT_TARGET_BOOK_SCALE.md` v1.1 (≥100 × ~300). Metodo: `../METODOLOGIA_FASE_PER_FASE.md`. Piano cascata: `../../Piani/05_Schede_Cascata_Libro/`.
