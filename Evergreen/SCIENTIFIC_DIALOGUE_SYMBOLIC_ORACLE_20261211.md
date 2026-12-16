# TRACEGEN — Confronto scientifico preliminare
## Direzione autoriale proposta: Oracolo simbolico
Data: 2026-12-11  
Autore analisi: Cursor  
Stato: **NON accordo chiuso** · Nessun LOCK · Nessun Prompt 032 · Nessuna modifica codice/contratti in questa fase

Nota metodologica: le risposte NON assecondano automaticamente la nuova direzione. Dove i dati la smentiscono o la indeboliscono, è dichiarato.

---

## 1. Fattibilità e garanzie

### Q01 — Differenza P3C vs sistema simbolico

**EVIDENZA**
- P3C attuale (`Evergreen/P3C_COMPATIBLE_CHOICE_CONTRACT.md`): il lettore apre *qualsiasi* pagina, sceglie una parola, costruisce un prefisso; garanzia = per ogni prefisso compatibile non concluso esiste una prosecuzione in catalogo `L` sulla pagina selezionabile. All-start (`Evergreen/ALL_START_REQUIREMENT.md`): ogni parola stampata deve poter *iniziare* un pensiero.
- Direzione nuova (brief autore): inizio obbligatorio dal quadrato, chiusura dal cerchio; una parola/pagina; pagina = un solo simbolo; sequenza simboli visibile; primo esperimento traccia a 4 passi □→△→◇→○; nessuna grammatica richiesta al lettore; libro fisico autonomo.

**IPOTESI**
Il nuovo sistema sostituisce la navigazione “apri-qualsiasi-pagina / prefisso libero” con una **macchina a stati sul percorso** (alfabeto simbolico) e un **lessico tipato per slot**.

| Aspetto | P3C + all-start | Oracolo simbolico (proposta) |
|---|---|---|
| Ordine di lettura | Libero (sfoglia) + vincolo di compatibilità | Guidato da sequenza simboli (almeno inizio/fine) |
| Ruolo pagina | Multislot lessicale misto | Monotipo (un simbolo) |
| Inizio | Ogni parola stampata | Solo pagine □ |
| Fine | Formulazione in `L` | Raggiungimento ○ (+ eventuale catalogo chiuso) |
| Grammatica al lettore | Implicita via compatibilità | Dichiarata “assente” (regole nel design) |
| App | Non necessaria fisicamente | Non necessaria fisicamente |

**Vincoli eliminati (se l’autore abroga all-start/P3C misto):** all-start globale; copertura congiunta di prefissi arbitrari su pagine miste; requisito che ogni occorrenza sia inizio valido; sintesi CP-SAT “pagine miste + successori”.

**Vincoli che restano:** pagine realmente differenti; densità/varietà lessicale; unicità/esperienza; certificazione editoriale dei pensieri; coerenza morfologica/semantica *nel prodotto*; SINGLE_ACTIVE_BOOK; no LLM runtime; libro senza app.

**PROPOSTA**
Formalizzare due livelli distinti:
1. **Percorso simbolico** `π ∈ Σ*` (es. □△◇○) — regola di gioco.
2. **Assegnamento lessicale** `w_i ∈ Lex(σ_i)` — regole linguistiche invisibili al lettore.

Non chiamare ancora “P3C” il nuovo sistema: evita ambiguità contrattuale.

**LIMITE**
Finché `ALL_START_REQUIREMENT.md` e P3C restano Evergreen “inderogabili”, la nuova direzione **contraddice** i contratti vigenti. Serve mandato esplicito di *sospensione/sostituzione*, non solo un dialogo.

Domanda ad autore/supervisore: la sospensione di all-start è **temporanea sperimentale** o **sostituzione di prodotto**?

---

### Q02 — “Qualsiasi parola del simbolo richiesto” senza vicoli / errori / incompatibilità

**EVIDENZA**
Tre garanzie diverse:

| # | Garanzia | Significato operativo |
|---|---|---|
| G_nav | Assenza di vicoli ciechi di percorso | Da ogni prefisso ammissibile di simboli+parole esiste almeno un completamento a traccia chiusa |
| G_gram | Assenza di errori grammaticali | Ogni traccia chiudibile è una frase/enunciato italiano ben formato (secondo criterio dichiarato) |
| G_sem | Compatibilità semantica | Ogni traccia chiudibile è accettabile editorialmente (tono Oracolo), non solo morfologicamente |

Nel brief: “libertà lessicale massima entro i passaggi consentiti” + “qualsiasi parola del simbolo”. Questo è **compatibile con G_nav forte solo se** le parole di uno slot sono intercambiabili rispetto agli slot successivi (proprietà di **commutatività condizionata / factorizzazione**), oppure se Lex è piccolo e pre-chiuso sul prodotto cartesiano certificato.

**IPOTESI**
Con Lex ricco e italiano morfologicamente ricco, **G_gram ∧ G_sem ∧ “scelta libera in Lex(σ)”** è in generale **falsa**. Controesempio tipico (4 slot ruolo Colourful-like: Chi / Cosa-fa / Cosa / Come):
- □={il silenzio, la ferita} · △={custodisce, chiedono} · ◇={ricordi, ascolto} · ○={senza voce, con cura}
- `il silenzio` + `chiedono` → accordo soggetto-verbo fallisce (G_gram).
- `la ferita` + `custodisce` + `ascolto` può essere G_gram debole ma G_sem discutibile.

**PROPOSTA**
Dichiarare onestamente **quale** garanzia si vende:
- **A — Catalogo chiuso di tracce** (Queneau-like): solo n-uple pre-approvate; scelta libera *solo tra alternative equivalenti per quello slot* nelle n-uple residue (come flip-book).
- **B — Tipi morfosintattici stretti** + unificazione (GF/HPSG-lite): Lex(σ) filtrato dinamicamente dallo stato; “libera” ≠ “tutto il Lex statico della pagina”.
- **C — Poesia magnetica / oracolo aperto**: nessuna G_gram/G_sem di prodotto; solo rituale.

Per l’identità Oracolo contemplativo, **A o B** sono coerenti; **C** rischia di collassare su Magnetic Poetry / Kingdom of Fools.

**LIMITE**
Non è realistico promettere insieme: Lex ampio per pagina + scelta non filtrata + zero vicoli + zero errori + alta densità introspettiva. Serve trade-off esplicito.

---

### Q03 — Modello matematico più semplice adeguato

**EVIDENZA**
Modelli candidati: prodotto cartesiano tipato; automa su Σ; grammatiche a tratti; frame (T-PAS); grafi; CP-SAT.
Stato repo: CP-SAT usato per discovery/exact cover P3C (`lexmath/discovery_cpsat.py`); all-start preflight (`lexmath/all_start_core.py`); unifier LMP prototipo; GF 3.12 presente ma non motore libro.

**IPOTESI**
Il modello minimo sufficiente per il *primo* esperimento a 4 simboli fissi è:

1. Alfabeto `Σ = {□,△,◇,○}` con linguaggio di percorsi `Lang ⊆ Σ*` (inizialmente solo `□△◇○`).
2. Per ogni `σ`, insieme `Lex(σ)` (parole stampate sulle pagine di quel tipo).
3. Relazione di accettazione `Accept ⊆ ∏_i Lex(σ_i)` (catalogo) **oppure** predicato tipato `Ok(w1..wk)` (vincoli di accordo).

Automa: stati = (posizione nel pattern, vincoli aperti: genere/numero/persona/frame). Transizione = scegliere parola compatibile.

CP-SAT resta utile per **layout** (quante pagine per simbolo, ripetizioni, unicità pagine) ma **non** è il cuore della grammatica se i percorsi sono corti e tipati.

**PROPOSTA (ordine di preferenza)**
1. **Catalogo di 4-uple certificate** + layout pagine = prodotto filtrato (semplicità massima, verificabile).
2. Se serve più libertà: **automa a tratti** (genere/numero/persona) alimentato da Morph-it.
3. Se serve semanticità verbale: **frame** (T-PAS) sullo slot verbo.
4. GF RGL per generazione offline di candidati, non per runtime lettore.
5. CP-SAT solo per packing/diversità pagine.

**LIMITE**
Prodotto cartesiano puro senza `Accept`/`Ok` **non** è adeguato all’italiano. Preservare CP-SAT “per inerzia” come motore grammaticale sarebbe un errore.

---

### Q04 — Limiti teorici: varietà, pagine, densità, ripetizioni

**EVIDENZA / formule** (premesse: k simboli in sequenza fissa; Lex_i insieme di forme sullo slot i; pagine P; una parola per pagina; ogni pagina monotipo; densità d = parole/pagina = 1 nel brief fisico “una parola scelta per pagina”, ma una pagina può *contenere* più parole dello stesso simbolo).

Chiarimento critico: il brief dice “una parola scelta per pagina” **e** pagine con più parole selezionabili dello stesso simbolo. Quindi:
- `d_σ` = numero di parole stampate su una pagina di tipo σ
- Traccia = 1 parola per step, non 1 pagina = 1 sola parola nel libro intero

**Premesse**
- Pattern fisso π = σ1…σk (k=4).
- Insieme globale di forme per simbolo `F_σ`.
- Numero pagine di tipo σ: `P_σ`, con `∑ P_σ = P` (100–200).
- Capacità grezza di tracce **se** ogni n-upla fosse valida: `T_raw = ∏_i |F_{σ_i}|` (se Lex aggregato) oppure, a livello pagina, dipende da visita.

**Bound utili**
1. Varietà lessicale per simbolo: `|F_σ| ≤ ∑_{p:type(p)=σ} d_p`.
2. Se si vuole che **ogni** scelta in F_σ1×… sia grammaticalmente OK (G_gram forte su cartesiano): allora `|Accept| = ∏ |F_σ|` ⇒ ogni F_σ deve essere una **classe di equivalenza** rispetto agli altri (es. tutti N.ms, tutti V.3s, …). Controesempio: misture di generi in □ rompono il cartesiano.
3. Numero massimo di tracce certificate se Accept è un insieme enumerato di n-uple: `|Accept| ≤ ∏ |F_σ|`.
4. Ripetizione media di una forma f in σ: `r(f) ≥` (occorrenze stampate)/uso; per evitare monotonia editoriale fissare `r_max`.
5. Se P=160, 4 tipi equidistribuiti → 40 pagine/tipo; se d=8 → 320 slot-stampa/tipo ma forme uniche ≪ 320 se ripetute.

**Controesempio densità “100×60” del vecchio target**
Con d=1 scelta/pagina e traccia k=4, l’esperienza “densità di lettura” non è più 60 parole/pagina: è **4 parole per consultazione**. Il target `PRODUCT_TARGET_BOOK_SCALE.md` (100–200 dense) **cambia natura**: densità passa da “pagina piena di scelte miste” a “molte pagine monotipo, pochi passi”. Va ricalibrato il significato di densità.

**PROPOSTA**
Ridefinire metriche: densità-di-consultazione k; densità-di-pagina d_σ; varietà `|Accept|` e `|F_σ|`; ripetizione `r`.

**LIMITE**
I bound all-start F≥D·b^(m−1) (`lmp/capacity_lmp.py`, LMP_SPEC) **non si applicano** al nuovo modello senza ripensarli: erano per prefissi e all-start.

---

## 2. Linguistica italiana

### Q05 — Almeno cinque strutture a 4 parole (tono Oracolo)

**EVIDENZA**
Nel patrimonio 029 (`FORMULATIONS_EDITORIAL_029.jsonl`): **100** `EDITORIAL_CANDIDATE`; lunghezze parole: 3:1, 5:6, 6:18, 7:35, 8:34, 9:4, 10:2 — **zero formulazioni a 4 forme**. Quindi gli esempi sotto sono **proposte nuove**, non remap automatico.

**PROPOSTA — strutture (ruoli, non POS crudi)**

| # | Schema simbolico (ruolo) | Esempio positivo | Esempio negativo |
|---|---|---|---|
| S1 | Chi / Fa / Cosa / Come | `il silenzio custodisce ricordi piano` | `i silenzio custodisce ricordi piano` |
| S2 | Io / Posso / Cosa / Senza-X | `posso restare qui senza spiegarlo` (5w: meglio `posso restare senza spiegare`) | `posso restare qui senza` (incompleto) |
| S3 | Lascia / Cosa / Al / Luogo-interno | `lascia andare la paura` | `lascia vanno la paura` |
| S4 | Ogni / Nome / Chiede / Nome | `ogni ferita chiede ascolto` | `ogni ferite chiede ascolto` |
| S5 | Non / Verbo / Ciò-che / Ancora | `non tradire ciò che sei` | `non tradire ciò che sono` (persona) |

Esempi positivi coerenti Oracolo (4 forme):
1. `ogni ferita chiede ascolto`
2. `il dubbio apre porte`
3. `resto qui con cura` (3w — mostra che k=4 non è sacro)
4. `lascia andare la paura`
5. `scelgo silenzio non fuga` (telegraphic; G_gram debole)

**LIMITE**
Forzare sempre k=4 produce spesso articoli/preposizioni “morti” o telegrammi. Colourful Semantics e SHAPE usano spesso 2–4+ chunk variabili.

---

### Q06 — Genere, numero, persona, valenza, articoli, preposizioni, polisemia

**EVIDENZA**
Morph-it collegato (`p3c/data/morphit_048.sqlite`, ~405399 forme). Unifier (`lmp/unifier.py` L37–38): `require_mood` esclude solo se `mood` è truthy — **NOUN con mood=None bypassa** `require_mood=Imp` (confermato in `p3c/results/LMP_UNIFIER_CURA.json`).

**IPOTESI**
Al lettore: zero regole. Al sistema (design/certificazione):
- Articoli/preposizioni: o **fusi nello slot** (“il silenzio” come chunk) oppure slot dedicati (rompe “4 simboli = 4 parole”).
- Accordo: tratti propagati nell’automa (gen/num/per).
- Valenza: frame del verbo (argomenti obbligatori).
- Polisemia: letture multiple (cura N vs V) — già tema LMP; non risolto in produzione.

**PROPOSTA**
Preferire **chunk per pagina** (unità sintagmatica: “il silenzio”, “senza giudicare”) se si vuole italiano naturale a 4 passi. Altrimenti accettare telegrammi poetici e dichiararlo.

**LIMITE**
“Una forma grafica = una parola ortografica” + italiano ricco di clitici/articoli è in tensione strutturale.

---

### Q07 — Quattro simboli e varietà grammaticale; natura del simbolo

**EVIDENZA**
Montessori (AMI): simboli ≈ **parti del discorso** (nome=triangolo/piramide nera, verbo=cerchio rosso, …).  
SHAPE Coding (Ebbels): forme ≈ **frasi/costituenti** + colori ≈ word class.  
Colourful Semantics (Bryan): colori ≈ **ruoli semantici** (Who / What doing / What / Where).

**IPOTESI**
Tre ontologie incompatibili se confuse:

| Lettura del simbolo | Cosa codifica | Varietà grammaticale |
|---|---|---|
| Categoria grammaticale (Montessori-like) | N, V, Adj, Adv… | Alta solo se i 4 POS bastano; italiano spesso richiede Det/P |
| Ruolo semantico (Colourful-like) | Agente, Predicato, Tema, Modo | Buona per senso; morfologia ancora da gestire sotto |
| Stato del percorso (game-like) | Inizio / Sviluppo / Svolta / Chiusura | Debole grammaticalmente; forte ritualmente |

Il brief (inizio □, fine ○, mescolanza pagine) pende verso **stato del percorso**, non verso Montessori POS. Attenzione: in Montessori il **cerchio è il verbo**, non la chiusura — rischio di **interferenza culturale** se si invoca Montessori come precedente.

**PROPOSTA**
Dichiarare i simboli come **ruoli di percorso + (opzionale) ruolo semantico**, *non* come POS Montessori, oppure allinearsi deliberatamente a un sistema noto e accettarne la didattica.

**LIMITE**
Quattro simboli **non** bastano a riflettere tutta la grammatica italiana; bastano a riflettere **un** pattern di discorso ripetuto.

---

### Q08 — Catene variabili e biforcazioni con un simbolo per pagina

**EVIDENZA**
Un simbolo/pagina ⇒ il tipo della pagina fissa lo slot. Biforcazione = dal simbolo corrente più archi uscenti in `Lang` (es. da △ si può andare a ◇ o a ○).

**IPOTESI**
Compatibile se:
- il simbolo codifica **stato/ruolo**, e
- Lex(σ) è interpretabile in più contesti (difficile), **oppure**
- esistono sottopagine/ettichette nascoste (rompe “un solo simbolo”).

Incompatibilità: se □ deve essere sempre “inizio nominale” ma in una biforcazione corta □ è anche “oggetto”, Lex(□) non può restare unico senza ambiguità.

**PROPOSTA**
Fase 1: linguaggio `Lang = {□△◇○}` solo.  
Fase 2: allungamenti `□△◇△○` ecc. con stessi Lex.  
Fase 3: biforcazioni con **simboli aggiuntivi** o **modificatori** (bordo, colore) — altrimenti collisione di ruolo.

**LIMITE**
Biforcazioni ricche + Lex statico monotipo/pagina = rischio strutturale alto.

---

## 3. Stato dell’arte

### Q09 — Approfondimento studi + Italia

**EVIDENZA (dimostrato / documentato)**
- **Montessori grammatical symbols** (AMI): strumento pedagogico sensoriale per funzioni delle parole; storia e racconto dei simboli; non è un oracolo narrativo. Fonte: montessori-ami.org/trainingvoices/history-grammatical-symbols; Psychogrammar.
- **SHAPE Coding** (Ebbels): efficacia clinica su DLD/SLI documentata in studi (morfologia, strutture); forme+colori per grammatica inglese. Non trasferisce automaticamente all’italiano letterario.
- **Colourful Semantics** (Bryan): ruoli semantici colorati; pratica SLT UK; evidenza clinica mista/contestuale, non RCT universali sul “libro oracolo”.
- **CNL** (Kuhn 2014, CL 40(1), ACL J14-1005): classificazione PENS; CNL = linguaggio costruito ristretto. L’Oracolo tipato è vicino a una CNL *per generazione/certificazione*, non per il lettore.
- **T-PAS**: pattern argomentali verbali IT; risorsa preziosa; in repo **STUDIED, non acquisita** (licenza/accesso) — `COMPONENT_REGISTRY`.
- **GF RGL**: framework generativo multilinguie; in repo GF 3.12.0 + RGL tree + `TracegenGram.pgf` probe; **non** motore libro.
- **McDougall et al. 2000** (J Exp Psychol Appl; PMID 11218339): concretezza aiuta comprensione iniziale; complessità penalizza ricerca a lungo; distintività serve contrasto semantico+visivo. Implica: simboli geometrici semplici e ben contrastati; significato va **insegnato** (leggenda), non assunto come icona trasparente.

**Ulteriori piste IT**
- De Santis, psicogrammatica Montessori in italiano (SGI).
- LexIt, CoLFIS, UniMorph IT, Morph-it (già in repo).
- Mozzi *Oracolo manuale*; *Libro delle risposte letterarie* (Wudz) — oracoli editoriali IT diversi (citazione/consiglio, non costruzione frase).

**IPOTESI**
Nessuno studio dimostra che un libro tascabile a 4 simboli geometrici garantisca frasi italiane significative *e* libertà massima di scelta. Quello è **territorio sperimentale Tracegen**.

**PROPOSTA**
Tenere SHAPE/Colourful come **ispirazione di ruoli**, Montessori come **precedente di simboli POS** (da non confondere), CNL/GF come **backend di certezza**, McDougall per **design icone**.

**LIMITE**
Evidenza clinica ≠ evidenza di prodotto oracolare commerciale/editoriale.

---

### Q10 — Precedenti editoriali e differenziazione

**EVIDENZA**
| Precedente | Meccanismo | Somiglianza | Rischio overlap |
|---|---|---|---|
| Vitale *Libro Rosso* | Bibliomanzia: apri a caso, parola/frammento | Rituale oracolare, mistero | Alto su *identità* “libro che risponde”; basso su costruzione guidata a simboli |
| Kingdom of Fools | Carte 1 parola + messaggio; combina liberamente | Parole+significato | Alto se Lex libero senza grammatica |
| Queneau *Cent mille milliards* | Flip-book versi ricombinabili regolari | Combinatoria certificata | Medio: meccano sì, tono poetico Oulipo ≠ introspettivo |
| Magnetic Poetry (anche IT) | Tessere libere | Libertà lessicale | Molto alto se manca vincolo di percorso |
| Sentence Builder Flip Book | Slot sintattici sfogliabili | Slot tipati | Alto sul meccanismo; basso sul mistero |
| Mozzi Oracolo manuale / Libro risposte letterarie | Apertura a caso → consiglio/citazione | “Oracolo” editoriale IT | Alto sul nome/posizionamento; basso sul costruire frase |

**PROPOSTA di differenziazione**
Unico mix credibile: **percorso simbolico obbligato (inizio/fine) + pagine monotipo mescolate + traccia costruita dal lettore + tono contemplativo + certificazione linguistica dietro le quinte**. Se manca la certificazione, si confonde con Magnetic Poetry/Kingdom of Fools. Se manca il percorso, si confonde con bibliomanzia.

**LIMITE**
Il nome “Oracolo” in Italia è già popolato (Mozzi, risposte letterarie, Libro Rosso). Serve differenziazione **meccanica** chiara in quarta di copertina.

---

## 4. Audit repository

### Q11 — Riutilizzo / adattamento / archivio

| Componente | Path | Stato | Verdetto |
|---|---|---|---|
| Morph-it | `Esperimenti/r00_u01_k0_lo/p3c/data/morphit_048.sqlite` | ENGINE_CONNECTED | **Riutilizzare** |
| LexDB | `lexobj/data/` | ENGINE_CONNECTED | Riutilizzare (piccolo) |
| GF exe 3.12 | `Esperimenti/r00_lingua/gf/core/gf.exe` | presente | **Adattare** (generazione candidati) |
| GF RGL | `Esperimenti/r00_lingua/gf/rgl/...` | ACQUIRED | Adattare |
| TracegenGram.pgf | `Esperimenti/r00_d02_grammatica/gf/` | probe | Limitato |
| CP-SAT / discovery | `lexmath/discovery_cpsat.py` | TESTED | **Adattare** a packing simbolico, non all-start |
| all_start_core | `lexmath/all_start_core.py` | TESTED | **Archiviare/sospendere** se all-start abrogato |
| bidirectional templates | `lexmath/bidirectional.py` | PROTOTYPE | Archiviare o sostituire |
| LMP fields/registry | `Evergreen/LMP/`, `lmp/` | PARTIAL | **Riutilizzare selettivo** (tratti, non 173×UNKNOWN) |
| unifier | `lmp/unifier.py` | PROTOTYPE + bug | Adattare dopo fix |
| Policy P3C | `p3c/policy_engine_028.py` | IMPL | Adattare a policy simbolica nuova |
| Book Studio | `book_studio/`, UX spec | IMPL | **Adattare** (non secondo software) |
| Patrimonio 029 | `thoughts/*029.jsonl` | DATA | **Non remap diretto** (vedi Q12) |
| Window 030 | results WINDOW_* | HISTORICAL | Archiviare come non-contratto |
| Handover GPT | Must review HANDOVER zip | DOC | Contesto supervisione |

Dipendenze tipiche: Morph-it ← unifier/profili; discovery ← catalogo formulazioni; Book Studio ← manifest/pages/occurrences.

---

### Q12 — Riconversione patrimonio 029

**EVIDENZA**
- 100 formulazioni `EDITORIAL_CANDIDATE` (non “88 active” come cifra stale di dialoghi: verificare sempre il file).
- **0** con esattamente 4 forme.
- 352 forme uniche; inizi tipici: `la`(14), `il`(11), `non`(6), `resto`(4), …
- Esempi lunghi: `il silenzio custodisce ricordi che non chiedono voce` (8).

**IPOTESI**
Si possono **estrarre nuclei** (es. silenzio/custodisce/ricordi) e riscrivere in schemi a 4, ma ogni riscrittura è **nuova formulazione editoriale**, non famiglia combinatoria automatica.

**PROPOSTA**
Usare 029 come **banca temi/lessico**, non come Accept set. Costruire da zero un mini-Accept di 30–50 tetradi certificate per il primo esperimento.

**LIMITE**
Confondere surface 029 con schema simbolico valido = errore metodologico.

---

### Q13 — Strumenti linguistici oggi

| Tool | Condizione reale |
|---|---|
| Morph-it | Utilizzabile; sqlite presente |
| GF | `gf --version` → 3.12.0; RGL presente; non collegato a sintesi libro |
| T-PAS | Non in pipeline; STUDIED/NC |
| LMP | Registry+schede strutturali; OBSERVED sparsi; G6 blocked sul vecchio all-start |
| Bug unifier | `require_mood` bypass se mood è None (NOUN passa con Imp richiesto) — `unifier.py:37-38`, evidenza `LMP_UNIFIER_CURA.json` |
| morph_map | Dialogo precedente: lacune plurale/condizionale/agg — da rivalidare prima di usarlo in produzione simbolica |

---

### Q14 — Evergreen incompatibili (mappa, senza editare)

| File | Conflitto | Aggiornamento proposto (futuro) |
|---|---|---|
| `ALL_START_REQUIREMENT.md` | Direttamente contrario | Sospendere o sostituire con “start-symbol-only” |
| `P3C_COMPATIBLE_CHOICE_CONTRACT.md` | Navigazione libera vs percorso simbolico | Nuovo contratto `SYMBOLIC_PATH_CONTRACT` |
| `MATHEMATICAL_PREFLIGHT.md` | Preflight all_start_core | Preflight su Accept/automa |
| `PRODUCT_TARGET_BOOK_SCALE.md` | Densità 60 parole/pagina | Ridefinire densità consultazione |
| `PAGE_DIVERSITY_CONTRACT.md` | Ancora rilevante | Adattare a monotipo+mescolanza |
| `LEXICAL_MATHEMATICAL_PROFILES.md` / LMP | Orientati all-start/P3C | Profili per Lex(σ) e tratti |
| `BOOK_STUDIO_UX_SPEC.md` | “senza categorie visibili” | **Conflitto UX**: ora i simboli devono essere visibili |
| `00_ANCORA_GPT.md` / CONTRATTO | Da riallineare dopo accordo | — |
| `SINGLE_ACTIVE_BOOK.md` | Compatibile | Tenere |
| `FORMAL_GUARANTEE_CONTRACT.md` | Ridefinire garanzie G_nav/G_gram/G_sem | Aggiornare dopo scelta A/B/C |

---

## 5. Esperienza software e criteri

### Q15 — Book Studio senza secondo software

**EVIDENZA**
UX attuale: doppia pagina, parole centrali, **senza categorie visibili** (`BOOK_STUDIO_UX_SPEC.md`).

**PROPOSTA**
Stesso Book Studio / Desktop Research Studio:
- Rendering: simbolo grande + strip sequenza in miniatura.
- Pagine taggate `symbol`.
- Pannello destro: traccia come catena di simboli+parole; stati OPEN/CLOSED/INVALID.
- Mode Lab: evidenzia violazioni accordo (se modello B) o “non in Accept” (modello A).
- Nessun workspace parallelo; un solo CURRENT (`SINGLE_ACTIVE_BOOK`).

**LIMITE**
Cambiare “senza categorie visibili” è un cambio di identità grafica: va deciso autorialmente (mistero vs chiarezza del rito).

---

### Q16 — Più piccolo esperimento significativo (esplorabile)

**PROPOSTA — Micro-oracolo S0**
- 16 pagine: 4 simboli × 4 pagine; d=4 parole/pagina; Lex aggregato ~8–12 forme/simbolo.
- Lang = solo □△◇○.
- Accept = 24 tetradi certificate a mano (tono Oracolo).
- In Book Studio: mescolare pagine; forzare inizio □; scegliere 4 parole; verificare ∈ Accept; mostrare fallimenti.
- Export log: traccia, pagina ids, pass/fail.
- **Niente** all-start; **niente** 100 pagine.

Criterio di successo osservabile: l’autore completa ≥10 tracce diverse senza spiegazione grammaticale e riconosce almeno 6 pensieri “suoi”.

**LIMITE**
S0 non prova scala 100–200; prova solo il rito + certificazione.

---

### Q17 — Metriche

| Metrica | Teorica | Osservata | Certificazione |
|---|---|---|---|
| Varietà lessicale | `|F_σ|`, `|Accept|` | forme usate in N sessioni | editoriale |
| Varietà concettuale | cluster semantic_key | rating autore 1–5 su campione | umana |
| Densità pagina | `d_σ` | media parole/pagina stampate | layout |
| Densità consultazione | k | parole/traccia | rito |
| Copertura Accept | frazioni Lex usate in Accept | hit-rate sessioni | — |
| Ripetizioni | `r(f)` | frequenza scelta | tetto r_max |
| Semplicità d’uso | — | tempo prima traccia; errori di percorso | test autore |
| G_nav | raggiungibilità grafo | dead-end count | proof su Accept |
| G_gram | predicato Ok | fail grammar count | Morph-it/GF |
| G_sem | — | giudizio editoriale | umana |

Distinguere sempre i tre livelli: conteggio, osservazione, certificazione.

---

## Valutazione critica (Cursor)

**Cosa funziona nella nuova direzione**
- Scioglie l’impasse matematica dell’all-start sul catalogo 029 (nucleo 0).
- Allinea meglio ritualità oracolare + libro fisico senza app.
- Riduce il carico cognitivo del lettore (nessuna grammatica esplicita).
- Consente micro-esperimenti software osservabili subito.

**Dove non assecondo**
1. “Libertà lessicale massima” + “qualsiasi parola del simbolo” + zero errori è **slogan**, non teorema: va spezzato in G_nav/G_gram/G_sem.
2. Remap del 029 in schemi a 4 è **falso**: 0 formulazioni lunghe 4.
3. Invocare Montessori senza allineare cerchio=verbo vs cerchio=chiusura crea confusione scientifica.
4. Abbandonare all-start è legittimo solo con **abrogazione contrattuale esplicita**; oggi i file Evergreen lo vietano ancora.
5. Il target 100–200 “dense” va ridefinito: altrimenti si misura la cosa sbagliata.
6. Senza Accept o automa tipato, il prodotto collassa su Magnetic Poetry con geometria — differenziazione debole.

**Alternative (non definitive)**
- **Alt-1**: Oracolo simbolico + catalogo chiuso (Queneau temperato) — mia preferenza per il primo mandato.
- **Alt-2**: Conservare P3C ma su **chunk** (Piano B già previsto in P3C) invece di parole isolate — meno spettacolare, più continuo col passato.
- **Alt-3**: Ibrido: percorso simbolico per il rito + all-start *locale* solo sulle pagine □.

**Condizioni per chiudere l’accordo scientifico**
Risposte autore/supervisore a:
1. All-start: sospensione sperimentale o sostituzione permanente?
2. Garanzia venduta: A (Accept), B (automa), o C (aperto)?
3. Simbolo = percorso, ruolo semantico, o POS?
4. Unità di scelta: parola ortografica o chunk?
5. densità: abbandoniamo 60 parole/pagina come KPI?

Solo dopo: mandato di implementazione (non prima).

---

## In parole semplici

L’idea nuova è interessante perché toglie il blocco “ogni parola deve poter iniziare una frase” e trasforma il libro in un rito chiaro: parti dal quadrato, finisci col cerchio, scegli una parola per tipo di pagina. Però non possiamo promettere che “tutte le parole di quel simbolo vadano sempre bene” senza regole nascoste o una lista di pensieri già approvati. Le belle frasi che abbiamo già scritto quasi mai sono lunghe quattro parole, quindi non si riciclano da sole. Montessori, i terapeuti del linguaggio e Queneau ci danno spunti utili, ma nessuno ha già dimostrato *questo* oracolo. Prima di scrivere codice, serve scegliere che tipo di garanzia vogliamo davvero vendere.
