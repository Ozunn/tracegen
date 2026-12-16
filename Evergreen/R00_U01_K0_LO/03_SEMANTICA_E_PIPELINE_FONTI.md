# TRACEGEN | LO-03 — Concetti, semantica e pipeline fonte-libro
Versione 1.0 · 10/12/2026 · integrazione di CONCEPT_REPRESENTATION_SPEC.

## Principio editoriale
La biblioteca non è una lista di citazioni da mescolare. È un patrimonio di interpretazioni esplicite, astratte e riutilizzabili. La "traduzione nostra" è riformulazione concettuale **in italiano**; nessuna traduzione interlinguistica. L'obiettivo è rappresentare le fonti con parole nostre senza deformarne il significato; non promettere universalità espressiva. Nessuna IA nel runtime, né giudice manuale di ogni combinazione.

Pipeline: fonte documentata → interpretazione proposta → formula tipizzata → profili lessicali e costruzioni → realizzazione italiana → parse completo e formula derivata → verifica equivalenza o derivazione ammessa → compilazione del linguaggio → sintesi del libro → certificazione → uso reale → eventuale LOCK.

## Fonti e provenienza
Preservare le dieci fonti U01, ma non trattarle come tutte già approvate per uso produttivo. Tagore (Uccelli migranti, Taglialatela) approvato come fonte; SuttaCentral/Zappa e Laozi/Castellani approvati con selezione; Heusos quarantena. Diritti e trascrizione verificati per singola unità. Non introdurre nuove acquisizioni nel ramo LO. Nessuna nuova traduzione. Testi originali, locator, edizione, hash del testo esatto, eventuale estratto e span, licenza, stato editoriale/documentale separati; non confondere hash di file e hash del testo. Correggere il mismatch U01-S09 indicato nella review, senza inventare la fonte. Se le fonti sono incomplete, segnare UNKNOWN/QUARANTINE.

## Modello concettuale minimo
Un concetto non è una stringa `THOUGHT_001`. Distinguere tipi, costanti, predicati con arità, ruoli, operatori, variabili e binding, scope, letture, regole di equivalenza, regole di derivazione con precondizioni. Separare i tipi semantici dai POS. Usare un AST simbolico finito, con serializzazione canonica e validazione rigorosa. Gli stessi ID concettuali possono essere realizzati da più forme e costruzioni. Non assegnare indiscriminatamente il tipo ENTITY a tutto il lessico. L'interpretazione semantica nasce dalla stessa derivazione che G1 verifica, non da una lookup della frase finale.

Esempio illustrativo (non fonte): `Lasciare andare non significa dimenticare` → `NOT(EQUIV(DETACHMENT, FORGETTING))`. Negazione e relazione sono essenziali. Sostituire il predicato con CAUSES, o invertire la polarità, non è una riformulazione equivalente. Anche la formula è solo una possibile interpretazione, da valutare.

Esempio fonte U01: il pensiero di Tagore sulle stelle che non si vergognano di parere lucciole. Un'interpretazione proposta può essere `NOT(REQUIRES(GREATNESS, APPEARING_GREAT))`. Una riformulazione candidata è «Essere grandi non richiede di sembrarlo». Non equivale necessariamente a ogni sfumatura della fonte; dichiarare la perdita del tema della vergogna se pertinente. Non è una frase già generata o certificata. La precedente riformulazione «Non lo sguardo nasconde la distanza» non conserva il rapporto dichiarato.

Altri gap documentati in U01: umiltà eliminata dalla riformulazione sulla grandezza; perfezione/imperfezione sostituite da quiete/ferita; frequenza e abitudine perse nel pensiero SuttaCentral sulla mente. Non adattare le fonti al lessico. Registrare le lacune e le estensioni future, senza risolvere tutti i dieci casi in K0.

## G1/G2/G3 e licensing
- G1: derivazione completa, tutte le forme/componenti e feature richieste, ordine intatto, accordi e frame; ogni input consumato o normalizzato con regola esplicita.
- G2 WELL_TYPED: AST valido rispetto a simboli, arità, tipi e binding. Non è ancora significato ammesso.
- G2 SEMANTICALLY_LICENSED: almeno una lettura G1 coerente possiede frame/senso e relazioni esplicitamente ammessi. Tipi generici compatibili non bastano. Negazione, quantificazione, modalità, argomenti e scope devono sopravvivere; distinguere ogni X da la X, salvo equivalenza motivata.
- G2 EQUIVALENT_INTERPRETATION: confronto delle formule canoniche o prova mediante regole dichiarate, non matching della superficie o etichette assegnate alle frasi. EQUIVALENT_PROPOSED editoriale non è prova formale. DERIVED_LICENSED per nuovi significati legittimamente derivati; PARTIAL, DIFFERENT_CONCEPT, UNKNOWN, NOT_REPRESENTABLE per gli altri casi.
- G3_FORMAL: controlli di completezza editoriale (minimo tre occorrenze), policy, degenerazioni, tautologie/contraddizioni dimostrabili nel modello, regole specificate di ripetizione, ambiguità problematiche. Non dichiarare qualità poetica universale. Non usare blacklist di frasi, sentiment o punteggi pseudo-spirituali. Un rischio semantico rilevante non risolto resta UNKNOWN, non viene nascosto selezionando arbitrariamente la lettura preferita.

CLOSED richiede G0 e una lettura unica nel senso di **coerente** (non necessariamente unica fra tutte le letture) che soddisfi insieme G1/G2/G3, con politica esplicita per alternative rilevanti e completezza dell'enumerazione. Se G3 impone l'assenza di letture incompatibili, serve prova dell'assenza, non solo un witness positivo. Non confondere esistenza di una lettura con validità di tutte. Non utilizzare letture sintattiche e semantiche reciprocamente incompatibili.

### Regressioni minime
`BOGUS(XYZ)` → non WELL_TYPED; `BE(XYZ,ABC)` → non WELL_TYPED se simboli ignoti; arità errata, operatori sconosciuti, variabili libere/argomenti incoerenti, negazione annidata malformata, tipi incompatibili, scope alterato → FAIL o UNKNOWN motivato. `Ogni distanza ...` e `La distanza ...` non devono produrre automaticamente identica formula. Una superficie assente dai target può essere un derivato ammesso; una superficie identica al target con formula incompatibile non è equivalente. G1 PASS e G2 FAIL/UNKNOWN non chiude. G3 FAIL/UNKNOWN non chiude. Una frase non compresa dal dominio non è necessariamente scorretta nella lingua italiana.

## K0: obiettivi e limiti
Cercare un nucleo minimo con almeno un pensiero. Ipotesi: indefiniti, intransitivi, avverbiali, soggetto sottinteso, inversioni o altre famiglie con libertà posizionale. «tutto cambia oggi» e le sei permutazioni sono candidati, non chiusure preapprovate. L'avverbio oggi modifica il contenuto temporale; gli ordini marcati o imperativi possono modificare la lettura. Non aggiungere punteggiatura o pause invisibili per salvare una permutazione. Preferire candidati che esprimano un concetto autentico; se non possibile, una fixture originale chiaramente separata è ammessa solo per MATHEMATICAL_KERNEL_ONLY.

Livelli: A MATH_TEST_PASS (verificatore astratto), B KERNEL_PASS (nucleo linguistico P3 con proprietà G0–G3_FORMAL dimostrate nel dominio, M0/M3/M4 e B, M1/M2 sul concetto dichiarato), C SOURCE_PIPELINE_PASS (almeno una fonte autentica verificata, interpretazione preservata, caso d'uso identico al certificato). La qualità editoriale e l'interpretazione umana restano oggetto di review. B non è C, C non è U01 completo, U01 non è R00 chiusa.

## Evoluzione
Dopo un eventuale LOCK approvato, versione immutabile. Aggiungere parole o sensi solo in nuova versione; ripetere tutte le prove rilevanti. La validità del vecchio universo rimane relativa alle sue versioni. Non eliminare un concetto difficile o abbassare una proprietà per ottenere verde. K1/K2/K3 dopo autorizzazione, fino a dieci concetti; eventuali espansioni ulteriori rimangono nel piano principale. La preparazione editoriale delle interpretazioni iniziali da GPT/Cursor è ammessa come costruzione di dati; un futuro core che ingesta autonomamente nuovi testi italiani non è ancora dimostrato e rimane nei gate pertinenti.
