# TRACEGEN | LO-02 — Ricerca matematica inversa e certificazione
Versione 1.0 · 10/12/2026 · specifica formale proposta per K0.

## 1. Oggetti e quantificatori
Fissare una versione di profili P, regole G, interpretazioni M, policy E, profilo di punteggiatura e limiti dichiarati. F = insieme delle forme; L = linguaggio delle chiusure che soddisfano G1, G2 e G3_FORMAL nel dominio. G0 è valutato sulla traccia fisica. Definire la lunghezza minima editoriale 3 occorrenze; un massimo H è ammesso solo come limite esplicito dello spike, non del prodotto. Se si compila un linguaggio finito, provare completezza nel dominio (non soltanto esempi generati) e fedeltà della compilazione. Assenza dal linguaggio controllato non equivale a errore universale di italiano.

Libro B = pagine attive, multinsieme di occorrenze identificabili, forma associata, regole di navigazione. P3 permette ogni occorrenza non usata come prossima scelta. Ogni traccia è append-only. Uno stato completo mantiene ordine degli ID selezionati, disponibilità residua, pagina e direzione se pertinenti, stato sintattico/semantico, storia delle chiusure se richiesta. Nessuna mossa può modificare o riutilizzare un ID.

Obiettivo di sintesi: esiste una configurazione B non vuota nello spazio dichiarato tale che, per **ogni** percorso massimale legale, esista un prefisso chiuso entro un limite b(B), e i concetti obiettivo siano raggiungibili. Quindi ∃ B ∀ percorsi ∃ prefisso. Il solutore non sceglie la prossima parola per conto del lettore. Non è un gioco nel quale il sistema può bloccare le mosse avverse.

## 2. Contratto delle proprietà
- M0: configurazione e transizioni integre (ID unici, pagine valide, profilo e forme, nessun riutilizzo, nessuna alterazione della traccia). Verifica reale, non True hardcoded.
- M1: rappresentabilità di ciascun concetto target in L; equivalenza formale rispetto alla sua interpretazione approvabile, non confronto stringhe.
- M2: raggiungibilità fisica di ciascun concetto; distinguere prima/alla prima chiusura e dopo una chiusura.
- M3: per ogni stato raggiungibile prima della prima chiusura esiste almeno una continuazione legale verso CLOSED; includere radice, prefissi non iniziali e terminali senza chiusura.
- M4: ogni percorso massimale legale raggiunge almeno una chiusura entro un limite B calcolato dall'inizio. Nessun obbligo che un arresto volontario dopo una parola sia valido.
- M5: continuazione dopo CLOSED sulla stessa traccia, non riavvio implicito; distinguere esistenza e inevitabilità di nuove chiusure, esaurimento legale, possibilità effettiva di proseguire. Riportare separatamente, non promettere una proprietà non concordata.

P0: percorso guidato esplicito solo controllo. P1: anello, scelta iniziale della direzione fissa, partenze da ogni pagina/occ. P2: adiacenza bidirezionale con cambio di direzione secondo regole esplicite; stabilire wrap e rivisite, senza spacciarle per decisioni finali. P3: apertura completamente libera, anche immediata rivisita di pagina, nessun riuso di occorrenza. P0/P1/P2 positivi non dimostrano P3. Testare profili distinti, specificare esattamente eventuali pagine esaurite e condizioni di terminalità.

## 3. Correzione del falso positivo U01
Nel vecchio `mcheck/verifier_exact.py`, `dfs` usa `any_ok` e restituisce il massimo dei soli figli riusciti; `None` confonde fallimento e limite. Inoltre `closed` usa solo G1. Tutti i risultati M3/M4 storici devono essere ricontrollati prima di usarli come prova.

Per stato s prima della chiusura, definire E(s)=esistenza di chiusura futura e A(s)=chiusura lungo ogni percorso massimale; W(s)=numero peggiore di ulteriori scelte prima della prima chiusura.

| Stato | E | A | W |
|---|---|---|---|
| CLOSED verificato | VERO | VERO | 0 |
| Non CLOSED, nessuna mossa | FALSO | FALSO | infinito |
| Non CLOSED con successori | OR dei figli | AND dei figli | 1 + max W dei figli se A vero |

Se chiusura o sottoalbero è UNKNOWN, propagare informazione a tre valori: OR vero se almeno un vero; falso solo se tutti falsi; AND falso se almeno un falso; vero solo se tutti veri. Altrimenti UNKNOWN. Per una chiusura corrente UNKNOWN, un ramo non chiuso non dimostra l'assenza di chiusura finché non è noto il suo status; si può comunque provare inevitabilità attraverso figli noti (esplicitare logica). Una traccia massimale con tutte le chiusure candidate dimostrate false è controesempio a M4. Un timeout non dimostra DEAD. Per B esatto servono completezza e conoscenza delle prime chiusure; se solo un upper bound è dimostrabile, etichettarlo come tale. Non restituire un B universale finito se M4 falso. Per P3 includere radice vuota; in altri profili includere tutte le scelte iniziali/direzioni.

M3 e M4 hanno quantificatori diversi localmente, ma nel nostro grafo finito senza riuso, se M3 è davvero verificata per tutti gli stati pre-prima-chiusura inclusi terminali, allora M3 globale implica M4 e viceversa. Prova: un percorso massimale senza chiusura terminerebbe in uno stato non chiuso privo di mosse, contraddicendo M3. Non confondere M3 con la sola recuperabilità delle partenze. Se si introducessero cicli, la relazione andrebbe riesaminata.

## 4. Teoremi e filtri necessari
### T1 — forme iniziali
Se una forma stampata f non è in FIRST(L), partire da f rende la traccia irrecuperabile. Per P3 e M4 è necessario Forms(B) ⊆ FIRST(L). Non è sufficiente; verificare anche la disponibilità fisica. Nel G1 U01 enumerato tutte le chiusure iniziano con il/la/lo/ogni/non, e richiedono un nome che non appartiene a FIRST. Dunque quel linguaggio non può soddisfare P3 per un libro non vuoto. La restrizione G2/G3 non può aggiungere inizi mancanti. Questa prova non vale per l'intera lingua italiana né per un diverso G.

### T2 — invarianza rispetto al layout in P3
A multinsieme fisico invariato e scelta libera di qualsiasi ID, ogni permutazione parziale degli ID è possibile indipendentemente dalla pagina. Il layout non può eliminare una traccia avversa; cercare prima il multinsieme. Pagine miste/dense restano obiettivo editoriale successivo. Non applicare T2 ad altri profili senza prova.

### T3 — prefissi impossibili
Se una sequenza p non contiene alcuna chiusura precedente e non è prefisso di nessuna parola (stringa di forme) del linguaggio L, ogni multinsieme che può realizzare p fallisce P3-M4. L e i limiti devono essere fissati e la prova esatta: un parser che restituisce UNKNOWN non basta. Se p è solo irrecuperabile per mancanza di risorse del libro corrente, il vincolo non si generalizza a tutti i supersets. Una sottostringa incompatibile come frase isolata non è un prefisso morto. Evitare pruning scorretto.

### T4 — proprietà necessaria e ritardo
Se ogni chiusura richiede almeno una forma dotata di proprietà R e Q occorrenze del libro ne sono prive, il lettore può scegliere prima tutte le Q. B ≥ Q+1, se una chiusura universale esiste. Non applicare ai verbi se sono ammessi aforismi nominali senza verbo. Caso astratto precedente: 12 occorrenze (3 S,3 V,3 T,3 M), chiusura astratta richiede S,V e T/M. B peggiore 10, non 4; non è una prova linguistica.

### T5 — tre occorrenze
P3, N=3, lunghezza minima 3: M4 equivale ad accettare tutte le permutazioni fisiche complete. Anche con forme duplicate sono 3! percorsi di ID; le superfici distinte possono essere meno. Non basta che ogni parola abbia un ordine valido. Se N<3 non esiste alcuna chiusura conforme. Per N>3 non è necessario che ogni permutazione completa sia una frase valida: basta un suo prefisso valido.

### T6 — frontiera delle prime chiusure
Per P3 N occorrenze distinte per ID, F_B = insieme delle tracce chiuse per la prima volta. Sono prefix-free. Una traccia di k ID copre esattamente (N-k)! permutazioni complete; gli insiemi coperti sono disgiunti. Quindi M4 ⇔ Σ_{p∈F_B}(N-|p|)! = N!, se F_B enumerata esattamente. B = max |p| quando la copertura è completa e non vi sono chiusure UNKNOWN. La prova è un conteggio di cilindri di prefissi, non un campionamento. Se le forme si ripetono, non contare una sola volta gli ID diversi. Per forme raggruppate occorre pesare correttamente le molteplicità. Per N grande usare interi esatti.

### T7 — bound di lunghezza e vincolo di sintesi
Se tutte le chiusure di un L finito hanno lunghezza ≤ H, qualunque sequenza di H forme realizzabile fisicamente che non contiene alcun prefisso chiuso è un controesempio valido per ogni multinsieme che la contiene. Per N<H occorre considerare terminali prima di H. Il taglio per il solutore può essere `OR_w count_B(w) < count_p(w)` su forme presenti in p; valido solo con prova di assenza di prefissi chiusi e impossibilità di chiudere oltre H (o prefisso morto in L). Se l'alfabeto/regole/H cambiano, rivalidare il taglio. Un no-good del candidato esatto rimane sicuro senza questa generalizzazione. Non confondere una configurazione fallita con l'impossibilità di una sua espansione.

## 5. Verifica esatta efficiente
Baseline: enumeratore indipendente di permutazioni e prefissi fisici per N piccoli; conserva primo match, traccia avversa, profondità e copertura. Verificatore ottimizzato: trie/DFA del linguaggio certificabile (o automa a stati di derivazione); prodotto con conteggio delle forme rimanenti. Per P3 e chiusure dipendenti solo dalla superficie, stato (q, vettore m) è sufficiente per M4 se si dimostra equivalenza delle transizioni e dei predicati. Per conteggi fisici, scelta della forma f ha peso m_f, non 1. Per G0 e testimoni mantenere ID realizzabili; per M2/M5 e proprietà sensibili a storia, includere stato aggiuntivo o verifiche distinte. Per P1/P2 anche pagina, direzione e disponibilità per pagina. Non collassare semplicemente le sequenze con uguale multinsieme.

Per uno stato non chiuso, il numero di completamenti fisici senza prima chiusura soddisfa F(q,m)=Σ_f m_f·F(δ(q,f),m-e_f); base F=0 se CLOSED, F=1 se non chiuso e tutte le quantità a zero. Se vi sono UNKNOWN, restituire intervallo/UNKNOWN, non forzare zero. M4 ⇔ F(radice,m)=0 con evidenza completa. Integrare testimoni e B. Questa DP può ridurre molto N! ma non garantisce efficienza polinomiale: dimensione dipende da automa e prodotto delle molteplicità. Confrontare con enumeratore indipendente per ogni piccolo candidato.

## 6. Sintesi inversa
Fissare profili e regole prima della ricerca. Definire variabili intere per conteggi di forme e numero totale, eventuali limiti di molteplicità; obiettivi M1/M2, P3-M4, B, varietà e naturalezza nel dominio. Separare vincoli hard da obiettivi soft. Esplorare tutte le combinazioni di multinsiemi nel piccolo spazio dichiarato oppure usare Z3/CP-SAT con verificatore esterno. Preferire enumerazione deterministica semplice se sufficiente; solutore non obbligatorio per moda. Non richiedere layout ottimizzato in P3. Dopo filtro FIRST/LAST ove pertinente e altri filtri dimostrati, verificare ogni candidato residuo.

CEGIS: candidato → controesempio esatto → taglio valido per lo spazio dichiarato → nuova soluzione. Testare che il taglio escluda il candidato fallito senza eliminare soluzioni ammissibili (confronto esaustivo su spazio piccolo). Non chiamare CEGIS una lista di configurazioni manuali. Non modificare la grammatica durante una ricerca per salvare un risultato: nuova versione, nuova ricerca, nuove evidenze. SyGuS è un riferimento per sintesi con grammar constraints; non dichiararne l'uso se si usa soltanto CP-SAT.

Stati: SAT solo per candidato verificato; UNSAT_BOUNDED solo con esaurimento/prova dello spazio esatto; UNKNOWN/TIMEOUT/RESOURCE_LIMIT separati. CP-SAT FEASIBLE o Z3 SAT sulla codifica di sintesi non sostituisce la ricertificazione indipendente. Misurare candidati, tagli, nodi, pruning, tempo, memoria, risorse, witness e bound. Nessuna percentuale universale calcolata sui soli casi verificati.

## 7. Fixture obbligatorie
1. A,B,C; accettate ABC,BCA,CAB: 3/6 permutazioni con chiusura, M4=FALSO, M3 globale=FALSO; tutte le partenze recuperabili. Prime chiusure: 3; B universale non finito.
2. A,B,C tutte le sei: M4=VERO, B=3. 3. Nessuna: M4=FALSO. 4. Mix successo/fallimento/UNKNOWN: logica a tre valori, nessun verde da ramo ignoto. 5. A1,A2,B: 6 percorsi fisici, 3 superfici distinte, test pesi. 6. ID duplicati/config vuota/ID inesistente: M0=FAIL. 7. Cap di stati o tempo: UNKNOWN salvo controesempio già provato. 8. Chiusura a tre e seconda a quattro: distinguere M2/M5. 9. P1 entrambe direzioni, P2 con cambi, P3 rivisita immediata: UI e motore concordano. 10. Certificato falsificato, ricalcolo proprietà e hash. 11. G1 PASS ma G2 o G3 FAIL/UNKNOWN: non CLOSED. 12. Controllo GPT otto occorrenze e 336 sequenze len3, verificare anche profondità maggiore; non ereditare come validi i conteggi linguistici storici (G1 cambiato).

## 8. Certificato
Manifest di versioni/hash per codice, dati, lessico, regole, modello semantico, policy, normalizzazione, automa, configurazione, navigazione, limiti, target e output canonico. Certificatore indipendente dal generatore: valida configurazione, ricalcola linguaggio o verifica la sua compilazione, ricalcola proprietà e confronta valori dichiarati; controlla alterazioni di dati e risultati. Hash è integrità, non prova. Un generatore non deve certificare se stesso. Per K0 consegnare tabella degli stati o dati sufficienti a ricostruirla e HTML derivato dallo stesso candidato. Nessun LOCK automatico.
