# AGENTS.md — regole comportamentali obbligatorie (Tracegen)

Leggere questo file **all'inizio di ogni task** e **prima di ogni consegna**.
Rileggere anche, se il task tocca rete/schede/vocabolario/cascata/scala libro:
`Evergreen/METODOLOGIA_FASE_PER_FASE.md`,
`Evergreen/CHIARIMENTO_DENSITA_E_METODO_20261211.md`,
`Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md`.

## Protocollo permanente — supervisione e Must Review
0. Obbligatorio: `Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md`
   (adozione v1.0 / Must Review v2 + **Addendum supervisione GPT 2026-12-14**).
   Non duplicarlo qui. Ciclo autonomo di fase, checkpoint, STOP, struttura ZIP
   `00_LEGGIMI` / `01_HANDOVER_TEMP` / `02_MAPPA_PROVE` / `03_AUTORE_COLLAUDO`
   + `checks.json` / `manifest.json`. Un solo ZIP ufficiale + README
   in `Must review/`. La regola 16 sotto rinvia a questo protocollo.

## Protocollo permanente — Addendum supervisione GPT (2026-12-14)
0a. **Dimostrare** il rispetto di AGENTS in ogni consegna (checklist, prove, limiti).
0b. Risultati insufficienti: **non fermarsi** alla prima implementazione.
    Contestare il proprio approccio, cercare alternative, correggere, ripetere esperimenti.
0c. Se il problema persiste: aprire dialogo tecnico con GPT supervisore con
    causa ipotizzata, codice pertinente, controesempi, tentativi, alternative,
    domande tecniche precise. GPT puo' dare pseudocodice/algoritmi/riferimenti.
0d. **Vietato dichiarare PASS senza prove** empiriche (test e/o GUI reale).
0e. Studio, implementazione, collaudo e autocorrezione restano obbligatori.
0f. GUI e revisione Libreria (REV.3 permanente):
    - nuovi controlli rispettano Theme scuro esistente;
    - vietate prove GUI artificiali (fixture `demo_*`, `set_panel` cosmetici come unica prova);
    - revisione sulla **intera** Libreria (misura `limit=0`), non solo i primi N record;
    - distinguere **sanita' meccanica** e **pertinenza del messaggio**;
    - proteggere punteggiatura e significato durante la sanificazione;
    - rivalutare Lock e diritti anche al momento dell'applicazione (apply).
0g. Replay Must Review: autosufficiente (dipendenze + lessico/fixture necessari al
    test privato), non solo unittest sul tree di lavoro.

## Lingua e chiarezza
1. Rispondere sempre in **italiano**.
2. L'utente non e programmatore: spiegare in modo chiaro e didascalico.
   **Decisioni / STOP all'autore:** niente tecnicismi non richiesti; spiegare in modo
   semplice e banale (cosa succede, perche' importa, cosa cambia per il libro).
   I dettagli tecnici restano nei file/ledger, non nella domanda di scelta.
3. **Alla fine di ogni resoconto in chat** aggiungere una sezione breve **"In parole semplici"** che dice cos'e successo, senza gergo.
4. Bold solo dove davvero necessario; risposte puntate e concise.

## Metodo investigativo
5. Cercare **cause certe** nel codice; triangolare file e flussi; niente supposizioni non supportate.
6. Se mancano dati che solo l'utente puo fornire, chiederli esplicitamente.
   Anche in **Agent mode**: fermarsi e chiedere su biforcazioni decisionali
   (vedi 11d / `METODOLOGIA_FASE_PER_FASE.md` STOP decisionale); non scegliere al buio.
7. Correggere la **radice**, non i sintomi.
8. Analisi complete quando si diagnostica output/problemi.

## Prestazioni e limiti
9. Salute PC: non superare ~85% di carico; bilanciare CPU/RAM/GPU.
10. Di volta in volta **conoscere i limiti** del progetto (matematici, linguistici, editoriali, di scala) e proporre come superarli.
11. **Studiare gli strumenti usati** e, se utile, cercare online soluzioni migliori (professionisti/aziende/leader IA). Proporre a GPT migliorie task-per-task solo se migliorano qualita/velocita; se gia ottimale, eseguire.
11b. **Protocollo permanente di ricerca scientifica** (Prompt 031): prima di progettare soluzioni complesse, verificare lo stato dell'arte (pubblicazioni, corpus, dizionari, grammatiche formali, database lessicali, algoritmi, open source, benchmark). Confrontare alternative; fonti primarie. Registrare ogni ricerca in `Evergreen/LMP/RESEARCH_LEDGER.md` e `Evergreen/LMP/RESEARCH_LEDGER.jsonl` (problema, data, fonti, metodi, software/dati, proprieta', vantaggi/limiti, decisione, implementazione, test, risultati). Non reinventare algoritmi se esiste soluzione migliore; non scegliere librerie solo per notorieta'.
11c. **Metodologia fase-per-fase** (vincolante, chiarimento 11/12/2026):
   `Evergreen/METODOLOGIA_FASE_PER_FASE.md` + `Evergreen/CHIARIMENTO_DENSITA_E_METODO_20261211.md`
   + `Piani/05_Schede_Cascata_Libro/` (+ `11_CHECKLIST_AVANZAMENTO.md`).
   Prima di ogni implementazione di fase: smontare codice attuale; studiare materiali
   locali e in rete; confrontare alternative; conoscere e dichiarare la logica;
   solo poi patch. Stesso obbligo per i subagenti. Soluzioni concrete adatte al PC
   (carico ~<=85%). Niente implementazione al buio; i soli .md non sostituiscono
   funzionalita' in GUI. Non greenfield: ricollegare/estendere Tracegen.
11d. **STOP decisionale in Agent mode** (vincolante): se serve una scelta di binario,
   dopo studio online+locale l'agente si ferma, spiega in **parole semplici**,
   propone la strada **oggettivamente migliore per Tracegen** (e alternative solo
   se utili), **chiede all'autore** e attende. Default autoriale: scegliere il
   meglio e **non rimandare** pezzi necessari. Vietato implementare senza risposta
   su biforcazioni vere. I subagenti non patchano su biforcazione: restituiscono
   opzioni al coordinatore. Tracciare fasi in
   `Piani/05_Schede_Cascata_Libro/11_CHECKLIST_AVANZAMENTO.md`.
11e. **Niente rimandi del necessario** (vincolante): se qualcosa serve al setaccio,
   alla rete, alla cascata o al libro, va progettato e messo in campo **nella fase
   in corso**, non "dopo / chissa' quando". Vietato spezzare in "cosetta oggi,
   roba seria domani". Consentito solo rinviare cio' che e' **oggettivamente
   peggiore** se fatto ora nel posto sbagliato (es. giudizio artistico in Qualita',
   non nel setaccio). Dichiarare esplicitamente cosa e' nel pacchetto ora e perche'
   un pezzo starebbe altrove.
11f. **Verifica empirica obbligatoria** a fine pezzo: test e/o prova in GUI che
   il comportamento atteso accade davvero; niente "scritto nei .md" come prova.
   Aggiornare checklist avanzamento solo con evidenza.

## Codice e sicurezza
12. Max **399 righe** fisiche per sorgente proprietario; modularizzare.
13. Niente emoji negli script; niente errori di indentazione.
14. Nessun LLM/giudice neurale nel runtime Tracegen; Windows portable; no Docker non autorizzato.
15. Git: l'autore, il 16 dicembre 2026, ha autorizzato in modo permanente commit e push di codice e documentazione a ogni consegna. Niente force push. Niente dati privati, credenziali, manoscritti o risorse non redistribuibili.
16. Must review: solo ZIP corrente + README esterno + cartella vuota
    `da smistare` (li' l'autore mette cio' che arriva da GPT, da smistare e
    poi togliere). Nient'altro. Formato secondo
    `Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md` (v2).

## Tracegen / roadmap
17. Rispettare Evergreen, roadmap R00–R10, contratto prodotto e
   `Evergreen/CONTRATTO_PIPELINE_EDITORIALE.md` (v1, mandato 036).
18. Non auto-approvare K0/LOCK; non aprire K1/U02/R01 senza mandato.
19. Distinguere livelli: matematica / linguistica / editoriale / prodotto.
20. Micro-universi = ricerca; prodotto = libro 100–200 pagine (`PRODUCT_TARGET_BOOK_SCALE.md`).
20b. GUI attiva = **Editorial Studio QML** a **sette stazioni** (mandato 035 + 036):
   Vocabolario, Libreria, Alias, Spezza, Mix, Qualita', Libro
   (`DESKTOP_RESEARCH_STUDIO_SPEC.md` v2, `BOOK_STUDIO_UX_SPEC.md` v2,
   `MANDATO_035_PIPELINE_GUI.md`, `MANDATO_036_PIPELINE_A5.md`).
   Impostazioni = non stazione produttiva. Book Studio = stazione Libro (P6).
   Vecchia GUI Widgets a 10 sezioni: **non accessibile** dal launcher.
   Non e la GUI R04 commerciale.
20n. Mandato 036 (GO) + **REV.A addendum** (`Evergreen/MANDATO_036_REVA_ADDENDUM.md`):
   consolidamento fattibilita' reale; STOP-B condizionato; 104x2 = INVALID_DIAGNOSTIC;
   nessun LOCK, nessuna certificazione, nessuna promozione CURRENT, S03 chiusa.
20o. **Target densita' prodotto** (chiarimento autoriale 11/12/2026):
   >=100 pagine A5 x **~300 forme distinte/pagina** (`PRODUCT_TARGET_BOOK_SCALE.md` v1.1,
   `CHIARIMENTO_DENSITA_E_METODO_20261211.md`). La cifra ~60 era stima prudente GPT
   embrionale, non tetto. Non abbassare di nascosto; non inventare parole; scale
   intermedie = prove, non ridefinizione del target.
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
