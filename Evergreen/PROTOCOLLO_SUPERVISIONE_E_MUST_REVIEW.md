# TRACEGEN — Protocollo permanente di supervisione e Must Review
Versione 1.1 | 14 dicembre 2026 | Destinatari: autore, GPT supervisori, Cursor e altri agenti
Percorso canonico: `Evergreen/PROTOCOLLO_SUPERVISIONE_E_MUST_REVIEW.md`
Addendum 2026-12-14: supervisione GPT + prove GUI/replay (vedi §10).

## 1. Scopo e gerarchia
Questo protocollo integra AGENTS.md e sostituisce le precedenti modalità di consegna Must Review incompatibili. Non cambia il contratto di prodotto, la roadmap o i criteri scientifici. Diventa operativo con l'adozione esplicita dell'autore. Le direttive autoriali più recenti, la sicurezza dei dati e i contratti attivi prevalgono. Le regole precedenti compatibili restano valide.

L'autore decide prodotto e passaggio di fase. GPT supervisiona criticamente, studia fonti, riproduce prove e formula mandati. Cursor ha la responsabilità dell'implementazione, del collaudo e della completezza della consegna. Nessun agente certifica automaticamente il proprio operato. Distinguere verificato da GPT, dichiarato da Cursor, ipotizzato e non verificato. Non inventare accesso al PC o alla repository.

## 2. Regola permanente: mandato di fase, non micro-task
Il mandato specifica perimetro autorizzato, risultati osservabili, criteri di accettazione misurabili, invarianti, limiti, evidenze e condizioni di arresto. Autorizza anche correzioni necessarie entro il medesimo perimetro; non autorizza la fase seguente, un LOCK, cambi di contratto, acquisti, comunicazioni esterne, uso produttivo di dati con licenza incerta o azioni distruttive.

Cursor deve leggere AGENTS.md, questo protocollo, CURRENT_STATUS, checklist e contratti pertinenti. Verificare lo stato reale, non assumere che il piano equivalga al codice. Prima di scrivere: baseline recuperabile, piano operativo con dipendenze, rischi, criteri e prove; verificare versione/strumenti disponibili. Non duplicare roadmap.

## 3. Ciclo autonomo obbligatorio (interno alla fase)
1. STUDIA: fonti primarie e codice effettivo; formulare ipotesi e alternative; verificare diritti e fattibilità.
2. PROVA: spike piccolo e ripetibile, con controllo positivo e negativo. Registrare risultati e limiti.
3. IMPLEMENTA: incrementi modulari, senza scorciatoie che alterino il significato dei criteri.
4. TESTA: test unitari, integrazione, regressioni, input avversariali, casi limite, prestazioni e integrità dei dati pertinenti.
5. CONTESTA: cercare falsi PASS, test vacui, hardcode del risultato, dipendenze nascoste, UNKNOWN trasformati in PASS; verificare il flusso reale dell'utente.
6. CORREGGI: riprodurre il difetto, localizzare la causa, aggiungere test che fallisce prima della correzione, correggere e ripetere i test. Se l'ipotesi scientifica fallisce, valutare alternative legittime anziché ripetere lo stesso tentativo.
7. RIVALUTA: ricontrollare tutti i criteri interessati. Se un criterio obbligatorio è ancora non soddisfatto ma risolvibile nel mandato, tornare al punto pertinente. Non consegnare subito un PARTIAL per un errore ordinario correggibile.
8. PRE-CONSEGNA: audit distinto (subagente/reviewer se disponibile, altrimenti passaggio critico separato), prova da staging pulito, confronto baseline e stato finale, aggiornamento Evergreen e checklist; generazione e verifica del Must Review.

Il supervisore può richiedere prove held-out non note durante sviluppo. L'agente non deve modificare test, soglie, dataset di valutazione o requisiti solo per ottenere PASS. Separare fixture di sviluppo e controlli indipendenti. Non dichiarare una prova esaustiva se campionata. Non contare test saltati, crash o assenza di dati come PASS.

## 4. Lavori lunghi, risorse e arresto
Utilizzare plan/todo persistente, terminale, ricerca nel codebase, subagenti e hook se effettivamente supportati dalla versione installata e consentiti. Un eventuale hook stop deve essere limitato alla fase e verificare risultati macchina aggiornati, non una parola DONE scritta dall'agente. Non riattivare conversazioni abortite, STOP manuali o errori di sistema. Non introdurre servizi cloud o runtime nuovi senza autorizzazione. Non richiedere nuove approvazioni per ogni operazione ordinaria già compresa nel mandato.

Persistenza: mantenere nella repo un checkpoint temporaneo della fase (piano, iterazione, criteri aperti, comandi/evidenze, ultimo esito, prossimo passo). Aggiornarlo prima della compattazione del contesto o del cambio agente. Conservare log sintetici di tentativi e risultati; non allegare trascrizioni integrali. Rileggere i riferimenti canonici al riavvio. La rotazione del contesto non è completamento della task.

Guardrail proposti: max 8 cicli di autocorrezione significativi per esecuzione, oppure budget inferiore stabilito dal mandato; dopo 2 tentativi senza progresso sullo stesso problema, cambiare approccio o isolare il blocker. Non sprecare cicli su problemi indipendenti non bloccanti. Adeguare tempi e limiti al lavoro autorizzato, al contesto e ai permessi reali; rispettare limiti di risorse della macchina (~85% secondo AGENTS.md), timeout, cancellazione e protezione dati. Nessun loop illimitato. Se il budget finisce, salvare checkpoint e consegnare PARTIAL con prossimi passi, non dichiarare completato.

STOP quando: tutti i criteri tecnici obbligatori sono dimostrati nel loro perimetro; oppure blocker esterno/non risolvibile, decisione autoriale necessaria, rischio sicurezza/licenza, limite risorse o budget esaurito. Non aprire la fase successiva. Le verifiche editoriali umane e le prove di scala future possono restare aperte solo se esplicitamente fuori gate. Nessun LOCK automatico. Non ritardare per debiti minori già accettati dal supervisore.

## 5. Evidenze e osservabilità software
Ogni fase deve lasciare una funzionalità, un esperimento o una diagnostica realmente esplorabile nella GUI esistente. Per le task di ricerca mostrare risultati, parametri, provenienza, limiti e controesempi, non soltanto un JSON. Fornire percorso di avvio, azioni utente e risultati attesi. Testare workflow tramite interazioni reali dei widget, non solo chiamate dirette a servizi; registrare ciò che è automatizzato, ciò che è manuale e ciò che resta non testato. Se Windows/GUI non è disponibile dichiararlo. Un'immagine prova uno stato visibile, non la correttezza dell'intero flusso. Testare esportazione e persistenza se pertinenti.

Per ogni criterio: ID stabile, definizione, soglia, metodo, input, output misurato, stato PASS/FAIL/PARTIAL/UNKNOWN/BLOCKED/NOT_TESTED, comando esatto (cwd, ambiente, versioni, seed), riferimento all'evidenza, limiti. Se un risultato è euristico o stimato, dichiararlo anche nella GUI. Proteggere CURRENT, annotazioni e progetti con hash e prove non distruttive; nessuna sovrascrittura silenziosa. File proprietari nuovi/modificati max 399 righe, portable Windows offline, nessun LLM nel runtime, rispetto AGENTS.md.

## 6. Struttura Must Review v2 — consegna selettiva
In `Must review/` resta solo lo ZIP ufficiale corrente, README.md e la cartella vuota `da smistare`, dove l'autore deposita il materiale arrivato da GPT. Dopo lo smistamento quella cartella torna vuota. Conservare la storia e le evidenze complete in percorsi di lavoro/archivio della repo, non cancellarle. Nome ZIP coerente con ID fase, data/ora e revisione. README esterno: nome, SHA256 esatto, numero file regolari (directory escluse), fase, baseline, stato e istruzioni di apertura. Nessun hash autoreferenziale dello ZIP interno allo ZIP.

Struttura logica (nomi fissi; percorsi originali dei sorgenti preservati):

```
MustReview_<fase>_<data>_<rev>.zip
  00_LEGGIMI.md
  01_HANDOVER_TEMP.md
  02_MAPPA_PROVE.md
  03_AUTORE_COLLAUDO.md
  checks.json
  manifest.json
  evidence/                 # prove minime pertinenti
  replay/                   # fixture e comandi di riproduzione
  sources/                  # sorgenti minimi/diff con path repo mappati
  evergreen/                # solo aggiornamenti canonici pertinenti
```

È ammesso mantenere i percorsi repo direttamente nello ZIP anziché `sources/`/`evergreen/` se la mappa è esplicita e lo staging riproducibile. Non duplicare file fra cartelle. Non includere database completi pesanti, runtime, cache, modelli, log integrali, repository completa, screenshot ridondanti, chiavi o credenziali.

### 00_LEGGIMI.md — ingresso (obiettivo 20–40 righe)
Identità fase e revisione; mandato; stato; baseline e ultimo checkpoint; risultato centrale; blocchi; ordine di lettura; riferimento ai file principali. Dire subito cosa non è stato fatto. Un GPT nuovo deve orientarsi senza vecchie chat.

### 01_HANDOVER_TEMP.md — trasferimento temporaneo della conoscenza (obiettivo 100–180 righe)
Documento inedito scritto alla fine della fase, non nuovo Evergreen permanente. Spiegare: stato iniziale vs finale; cosa è cambiato e perché; architettura e flusso dati in parole semplici; percorsi dei componenti modificati; decisioni, alternative scartate, ricerca e fonti; risultati per criterio; difetti trovati e corretti, controesempi residui; dipendenze e licenze; invarianti; ciò che il supervisore deve contestare prioritariamente. Separare fatti, ipotesi, proposte e limiti. Non nascondere fallimenti. Non copiare interi documenti esistenti. Indicare cosa leggere per approfondire e come ottenere gli altri file.

### 02_MAPPA_PROVE.md — navigazione delle evidenze (obiettivo 40–100 righe)
Tabella criterio → esito → prova (percorso e funzione/range o record ID) → comando riproduzione → limite. Collegare ogni dichiarazione importante a una prova. Elencare anche evidenze conservate in repo ma non allegate, con percorso, hash e motivo. Includere diff reale rispetto a baseline immutabile dichiarata, almeno delle parti critiche; se il diff completo è grande, archiviarlo e indicare come richiederlo. HEAD mobile non è baseline sufficiente. Una lista di hash o file modificati non è un diff.

### 03_AUTORE_COLLAUDO.md — prova pratica (obiettivo 20–60 righe)
Istruzioni Windows semplici: avvio, percorso UI, azioni, input, risultato atteso, come annullare, cosa non toccare. Una prova positiva, una negativa e una verifica di protezione dati quando pertinenti. Specificare le funzionalità ancora assenti. Evidenza visiva solo delle schermate significative; nessuna promessa di ergonomia se non collaudata.

### checks.json / manifest.json — dati macchina
`checks.json`: identificativi dei criteri, stati, misure, test totali/pass/fail/skip/error, comandi e prove; ambiente e risorse; esito autore/Windows separato. `manifest.json`: schema versione, mandato, baseline (commit + snapshot/hash del working tree se non committato), stato, percorsi relativi alla repo, dimensioni e SHA256 dei file allegati (manifest escluso dal proprio hash); dipendenze, file esclusi, istruzioni staging e licenze. Non copiare dati personali non necessari.

## 7. Politica del contesto e dei file
Obiettivo: i quattro documenti di ingresso, complessivamente circa 3.000–5.000 parole al massimo come budget orientativo (preferire molto meno); evitare duplicazioni. Limiti flessibili se motivati. Il supervisore li legge per primi, poi apre soltanto sorgenti, diff e prove necessari. Non confondere numero di file/byte con consumo di token: un report breve può essere insufficiente, un grande database può essere utile senza caricarlo in contesto.

Allegare sempre il nucleo necessario a controllare i criteri bloccanti: sorgenti critici modificati, test, dipendenze minime e fixture sufficienti. Non occultare evidenze negative. Per il resto, consegna su richiesta: GPT indica percorsi precisi e motivazione; Cursor produce un pacchetto integrativo mirato o estratti verificabili della stessa revisione, senza modificare il codice né aprire una nuova fase. Se un sorgente storico è necessario a riprodurre test, includerlo o fornire baseline realmente accessibile; evitare dipendenza da una catena indefinita di vecchi ZIP. I report non sostituiscono le prove. Se lo staging minimale non basta, dichiarare quali test richiedono DB completo/Windows e consegnare evidenza locale distinta.

## 8. Revisione indipendente GPT
Leggere ingresso, handover, mappa prove e stato canonico. Verificare integrità ZIP; ricostruire selettivamente flussi; riprodurre test e criteri critici; inventare almeno un controesempio indipendente pertinente. Distinguere test personalmente eseguiti da quelli dichiarati. Non chiedere tutto il repository se bastano pochi file. Richiedere elementi mancanti con un unico messaggio mirato quando possibile. Valutare severità: blocker che compromette il gate, miglioramento non bloccante, debito futuro. Non rinviare la fase per perfezionismo. Non confondere GO tecnico condizionato con certificazione del libro o LOCK.

Il giudizio conclusivo riporta criteri confermati, non confermati, difetti, rischi, evidenze mancanti, decisioni dell'autore e prossimo mandato. I prompt e le domande per Cursor vanno in blocchi di codice semplici. La risposta all'autore termina con “In parole semplici”.

## 9. Sincronizzazione permanente e adozione
Copiare questo documento nel percorso canonico e nelle fonti del progetto ChatGPT (specchio Evergreen). Inserire in AGENTS.md alla radice un riferimento obbligatorio, non una duplicazione integrale. Aggiornare l'ancora di onboarding specifica Tracegen e i riferimenti al precedente protocollo di consegna; non alterare l'ancora di progetti distinti. Cursor verifica coerenza dei contratti e registra versione/hash del documento adottato. GPT non presume di aver aggiornato l'archivio permanente: l'autore carica/sostituisce il file quando necessario.

Riferimenti tecnici ufficiali per implementare il metodo, da verificare sulla versione installata:
- https://cursor.com/blog/agent-best-practices (pianificazione, contesto, ciclo lungo via hook)
- https://cursor.com/docs/context/rules (regole persistenti)
- https://cursor.com/changelog/2-4 (subagenti)

Nota: struttura, budget e limiti del ciclo sono scelte operative proposte dal supervisore, non garanzie di Cursor né soglie di certificazione scientifica.

## 10. Addendum permanente — Supervisione GPT (2026-12-14)

### 10.1 Lettura e dimostrazione
Rileggere `AGENTS.md` all'inizio di ogni task e prima di ogni consegna. La consegna deve **dimostrare** il rispetto dei requisiti (prove, non affermazioni).

### 10.2 Autocorrezione e dialogo
Se i risultati sono insufficienti: non fermarsi alla prima implementazione; contestare l'approccio, cercare alternative, correggere e ripetere gli esperimenti. Se il problema persiste, aprire un dialogo tecnico con GPT supervisore fornendo: causa ipotizzata; codice pertinente; controesempi; tentativi effettuati; alternative; domande tecniche precise. GPT può fornire pseudocodice, algoritmi, riferimenti e correzioni.

### 10.3 PASS solo con prove
Vietato dichiarare PASS senza evidenza empirica (unittest, collaudo GUI reale, o entrambi). Uno screenshot prova uno stato visibile, non l'intero flusso. Studio, implementazione, collaudo e autocorrezione restano obbligatori.

### 10.4 GUI e prove non artificiali
I nuovi controlli GUI rispettano il Theme scuro esistente (`Theme.qml`). Vietate prove GUI artificiali: fixture `demo_*` inventate solo per foto, campi cosmetici (`set_panel`) usati come unica evidenza di un flusso, o stati simulati non raggiungibili dall'autore con i controlli reali.

### 10.5 Revisione Libreria e sanificazione (REV.3 permanente)
1. La misura/revisione opera sull'**intera** Libreria (`limit=0` = full), non solo sui primi 40/N record di campione cosmetico.
2. Distinguere sempre **sanita' meccanica** (`mechanical_ok` / screening) da **pertinenza del messaggio** (`message_pertinence`): una frase meccanicamente ok puo' restare non autonoma/tronca.
3. La sanificazione protegge punteggiatura e significato (es. non cancellare `?`/`!` utili; non alterare anni come `2026` via mappa cifra→lettera).
4. Lock e diritti vanno rivalutati **anche in apply**, non solo in misura/approva: un CORREGGI su frase diventata locked o con diritti bloccanti deve essere bloccato al momento dell'applicazione.

### 10.6 Replay autosufficiente
Il pacchetto Must Review deve consentire replay del nucleo critico senza dipendere dal solo tree di lavoro non allegato: includere sotto `replay/` (o `sources/` + lessico) script, dipendenze dichiarate e lessico/fixture minimi necessari ai test privati/hold-out dichiarati. Se un test richiede Morph completo o Windows GUI, dichiararlo esplicitamente e separare evidenza locale.

## 11. Git permanente (16 dicembre 2026)

L'autore ha autorizzato commit e push di codice e documentazione a ogni consegna. Non si usa il force push. Non si pubblicano dati privati, credenziali, manoscritti o risorse non redistribuibili. Il commit pubblico è la fonte del codice e dei documenti. Il Must Review contiene le prove locali, non una seconda copia del programma.

