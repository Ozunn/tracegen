# AGENTS.md — regole comportamentali obbligatorie (Tracegen)

Leggere questo file **all'inizio di ogni task** prima di agire.

## Protocollo permanente — supervisione e Must Review
0. Obbligatorio: `Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md`
   (adozione v1.0 / Must Review v2). Non duplicarlo qui.
   Ciclo autonomo di fase, checkpoint, STOP, struttura ZIP
   `00_LEGGIMI` / `01_HANDOVER_TEMP` / `02_MAPPA_PROVE` / `03_AUTORE_COLLAUDO`
   + `checks.json` / `manifest.json`. Un solo ZIP ufficiale + README
   in `Must review/`. La regola 16 sotto rinvia a questo protocollo.

## Lingua e chiarezza
1. Rispondere sempre in **italiano**.
2. L'utente non e programmatore: spiegare in modo chiaro e didascalico.
3. **Alla fine di ogni resoconto in chat** aggiungere una sezione breve **"In parole semplici"** che dice cos'e successo, senza gergo.
4. Bold solo dove davvero necessario; risposte puntate e concise.

## Metodo investigativo
5. Cercare **cause certe** nel codice; triangolare file e flussi; niente supposizioni non supportate.
6. Se mancano dati che solo l'utente puo fornire, chiederli esplicitamente.
7. Correggere la **radice**, non i sintomi.
8. Analisi complete quando si diagnostica output/problemi.

## Prestazioni e limiti
9. Salute PC: non superare ~85% di carico; bilanciare CPU/RAM/GPU.
10. Di volta in volta **conoscere i limiti** del progetto (matematici, linguistici, editoriali, di scala) e proporre come superarli.
11. **Studiare gli strumenti usati** e, se utile, cercare online soluzioni migliori (professionisti/aziende/leader IA). Proporre a GPT migliorie task-per-task solo se migliorano qualita/velocita; se gia ottimale, eseguire.
11b. **Protocollo permanente di ricerca scientifica** (Prompt 031): prima di progettare soluzioni complesse, verificare lo stato dell'arte (pubblicazioni, corpus, dizionari, grammatiche formali, database lessicali, algoritmi, open source, benchmark). Confrontare alternative; fonti primarie. Registrare ogni ricerca in `Evergreen/LMP/RESEARCH_LEDGER.md` e `Evergreen/LMP/RESEARCH_LEDGER.jsonl` (problema, data, fonti, metodi, software/dati, proprieta', vantaggi/limiti, decisione, implementazione, test, risultati). Non reinventare algoritmi se esiste soluzione migliore; non scegliere librerie solo per notorieta'.

## Codice e sicurezza
12. Max **399 righe** fisiche per sorgente proprietario; modularizzare.
13. Niente emoji negli script; niente errori di indentazione.
14. Nessun LLM/giudice neurale nel runtime Tracegen; Windows portable; no Docker non autorizzato.
15. Git: commit/push solo se richiesto; no force push; no amend non autorizzato.
16. Must review: solo ZIP corrente + README esterno; formato e contenuti
    secondo `Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md` (v2).

## Tracegen / roadmap
17. Rispettare Evergreen, roadmap R00–R10, contratto prodotto.
18. Non auto-approvare K0/LOCK; non aprire K1/U02/R01 senza mandato.
19. Distinguere livelli: matematica / linguistica / editoriale / prodotto.
20. Micro-universi = ricerca; prodotto = libro 100–200 pagine (`PRODUCT_TARGET_BOOK_SCALE.md`).
20b. GUI attiva = **Editorial Studio QML** (mandato 035 REV.A): sei stazioni
   (`DESKTOP_RESEARCH_STUDIO_SPEC.md` v2, `BOOK_STUDIO_UX_SPEC.md` v2,
   `MANDATO_035_PIPELINE_GUI.md`). Book Studio = stazione P6.
   Vecchia GUI Widgets a 10 sezioni: **non accessibile** dal launcher.
   Non e la GUI R04 commerciale.
20c. Pagine realmente differenti e politica doppioni: `PAGE_DIVERSITY_CONTRACT.md`.
20d. Avvio autore dalla radice: `Avvia_Tracegen.vbs` (desktop locale, tema scuro, senza finestra CMD).
20g. Libro unico in Book Studio: `Evergreen/SINGLE_ACTIVE_BOOK.md`.
20h. **Percorso simbolico attivo** (Prompt 032): `Evergreen/SYMBOLIC_PATH_CONTRACT.md`,
   `FACTORIZABLE_FAMILY_SPEC.md`, `PAGE_DIVERSITY_PREFLIGHT.md`.
   All-start / P3C misto = **storici** in `Evergreen/archive_contracts/` (non attivi).
20i. Preflight matematico: `Evergreen/MATHEMATICAL_PREFLIGHT.md` + `PAGE_DIVERSITY_PREFLIGHT.md`.
20j. Profili lessicali/matematici e patrimoni A–H: `Evergreen/LEXICAL_MATHEMATICAL_PROFILES.md`.
20k. Profilazione integrale e scoperta matematica (no distribuzione a mano):
   `Evergreen/INTEGRAL_PROFILING_CONTRACT.md`.
20l. **LMP (Lexical Mathematical Profiling)** — specifica permanente in `Evergreen/LMP/`
   (`LMP_SPEC.md`, `LMP_FIELDS.json` 173 dimensioni, `LMP_SOURCES.md`, `README.md`).
   Non riassumere sostituendo gli originali; non ridurre il registro proprieta'.
   Approfondimento interno di R00; non nuova fase roadmap. Gate G1–G6 in LMP_SPEC.
   Non auto-approvare LMP; non saltare G2–G4 per inseguire 100 pagine.
20m. Roadmap interna simbolica sotto R00: `Evergreen/ROADMAP_SYMBOLIC_INTERNAL.md` (S00–S07).
   Non creare roadmap concorrenti a R00–R10.
   S01 (espansione lessicale) solo con mandato esplicito; non aprire S02 senza mandato.
   S01 non sovrascrive CURRENT; T-PAS Sketch Engine = sperimentale / LICENSE_UNKNOWN.

## Registro componenti
20e. All'inizio e alla fine di ogni mandato: verificare e aggiornare
   `Evergreen/COMPONENT_REGISTRY.md` e `Evergreen/COMPONENT_REGISTRY.json`.
   `DOCUMENTED_ONLY` non equivale a `IMPLEMENTED`.
20f. Strategia di prodotto attiva (Prompt 032): **percorso simbolico**
   (`SYMBOLIC_PATH_CONTRACT.md`). P3C misto e all-start = storici.
   P3 universale = sospeso.

## Protocollo permanente — confronto critico
23. Cursor e GPT devono confrontarsi criticamente: contestare premesse deboli,
   chiedere dati mancanti, dichiarare limiti e controesempi
   (TEOREMA / EVIDENZA / IPOTESI / PROPOSTA / LIMITE). Vietato assecondare
   automaticamente una direzione senza evidenza.

## Protocollo permanente — osservabilita' software
24. Ogni task deve lasciare una funzionalita', un esperimento o una diagnostica
   **realmente esplorabile dall'autore nella GUI** Tracegen.
   Un solo JSON/report non consultabile nel software **non** soddisfa il requisito.

## Consegna
21. Risultati reali, riproducibili, dual-run quando richiesto.
22. STOP obbligatorio quando il prompt lo impone; attendere supervisione GPT.
    Nessun avanzamento automatico di fase/LOCK.
