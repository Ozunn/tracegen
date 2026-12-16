# TRACEGEN — R00 | Addendum di ricerca e decisioni

Versione 0.2 · 10 dicembre 2026 · L’oracolo delle tracce / Custodi di tracce

File canonico: `Evergreen/R00_ADDENDUM_RICERCA.md` (radice Tracegen).
Stato: R00 PARTIAL ampliata; nessun GO produttivo; R01 non autorizzata. Repo migrata in radice. Aggiornato dopo il mandato di ampliamento sperimentale.

## 1. Requisiti e preferenze dell'autore

- Libro fisico, analogico, misterioso e contemplativo; nessuna promessa divinatoria. Una parola per pagina, nessuna sostituzione, riordinamento o aggiunta lessicale successiva. Qualunque parola stampata deve essere selezionabile.
- Qualsiasi pagina attiva come inizio; entrambe le direzioni obbligatorie. Non è richiesta la reversibilità letterale di ogni singola frase né l'identità di significato tra andata e ritorno. Salti limitati, cambio di direzione e apertura casuale assoluta sono candidati da sperimentare, non requisiti già dimostrati.
- Pagine dense in un rettangolo tipografico, parole apparentemente casuali, categorie mescolate quanto possibile. La funzione linguistica non deve essere leggibile nella grafica. Preferire ricchezza autentica a mera illusione di varietà; nessun obbligo che ogni pagina sia monofunzione.
- Le tracce devono essere frasi complete, non una o due parole. Nessun minimo editoriale ulteriore o lunghezza massima arbitraria: misurare quanto emerge dal corpus. Le frasi brevi sono accettabili come chiusure, ma non devono sostituire la missione principale: aforismi, proverbi originali, precetti, motivazione, introspezione, esistenza, ironia, pensieri poetici e incisivi, anche lunghi.
- Utilizzare quante più categorie possibili: congiunzioni, pronomi relativi, preposizioni, negazioni, verbi coniugati, sostantivi, aggettivi, avverbi, subordinazione e coordinazione. Non limitarsi a imperativi, infiniti, elenchi di precetti o frasi banali.
- Nessuna simbologia funzionale, istruzioni laboriose o filtri di scelta visibili. Arresto deciso dal lettore quando riconosce un pensiero completo. L'autore ha aperto alla sperimentazione di punti: nessun punto, punti selettivi, punto a tutte le parole. Nessuna di queste estetiche è ancora definitiva.
- **Requisito confermato (10/12/2026):** il lettore può rivisitare la stessa pagina, anche subito, anche più volte nella stessa traccia. **Vietato** riusare la medesima occorrenza fisica già scelta. Distinguere: page_id, occ_id, surface, lemma, senso, funzioni possibili. La stessa forma lessicale su altre occorrenze/pagine resta ammissibile (parallelismi). L'esclusione globale delle forme già usate è solo ipotesi sperimentale, non requisito. La navigazione senza rivisita di pagina resta baseline comparativa, non soluzione finale.
- Validazione operativa G0–G3 deterministica, senza IA giudice né revisione manuale di massa. Studio di fonti, licenze, benchmark e test indipendenti obbligatori. Software locale Windows portable, UI moderna, sorgenti proprietari <=399 righe, Evergreen e Must review differenziale, un prompt/fase alla volta.

## 2. Contratto matematico da chiarire attraverso esperimenti

Sia P il libro (insieme ordinato di pagine), W(p) l'insieme delle occorrenze stampate su p, H l'insieme dei percorsi fisicamente ammessi. Ogni prefisso conserva tutte le parole nell'ordine scelto. L è il linguaggio accettato dalle specifiche G0–G3, non l'intera lingua italiana.

- Raggiungibilità esistenziale: esiste una continuazione valida. Non basta alla promessa del libro.
- Raggiungibilità inevitabile: per ogni percorso massimale ammesso e ogni successione di scelte, esiste un prefisso intero accettato di lunghezza >2. Misurare il limite superiore B della prima chiusura. Definire cosa accade ai confini del libro e per percorsi finiti senza altre mosse; un dead end non accettato è FAIL. Non assumere equità del lettore, né confondere probabilità con universalità.
- Arresto arbitrario: richiedere che ogni prefisso a partire da una soglia sia valido è una proprietà più forte, da misurare separatamente. Non segue dalla raggiungibilità. Un lettore che si ferma prima della chiusura può produrre un frammento. Non dichiarare impossibile qualsiasi errore di arresto senza prova di questa proprietà.
- Recovery: se si supera una chiusura, studiare se ogni continuazione massimale ammessa incontra una nuova chiusura entro un limite. Un percorso finito esaurito può rendere il recupero impossibile. Mai concatenare automaticamente con punteggiatura o eliminare parole per salvare il caso.
- Sicurezza: ogni chiusura che il libro presenta come certa deve essere accettata; tracce che sembrano complete ma violano G2/G3 sono controesempi editoriali, anche se il verificatore non le considera stati finali. Misurare la distanza e frequenza di tali falsi atterraggi.
- Per qualsiasi parola stampata deve essere possibile partire e deve valere la garanzia universale del profilo scelto. La partenza da un'ancora non è eccezione.

## 3. Ancore e punteggiatura

Confrontare A) nessun punto, B) punto obbligatorio di chiusura, C) punto facoltativo contestuale, D) punto a tutte le parole come elemento tipografico non funzionale. In D il punto è un separatore grafico e non un carattere da concatenare dopo ogni parola; verificare se questa convenzione è intuitiva. La funzione di ancora diventa una proprietà di (prefisso, stato linguistico, occorrenza finale), non della sola parola. In assenza di una regola visibile, D e A hanno identico spazio linguistico. Non confondere indicazione invisibile al lettore con segnale operativo.

Controesempio generale: con ogni pagina come inizio, un'ancora raggiungibile da una pagina adiacente può essere seconda parola; se il primo punto impone lo stop, viola la politica che esclude tracce di due parole. Il punto iniziale ignorato non risolve questo problema. Anche 99 ancore su 100 non garantiscono l'incontro: basta scegliere sempre l'unica alternativa, se il percorso lo consente. Verificare chiusure premature, evitabilità, ripartenza e recupero; confrontare distribuzione congiunta di lessico, grammatica e ancore anziché aggiungere i punti dopo.

## 4. Grafi, matrice tridimensionale e proiezioni

Modello di base: grafo di pagine con adiacenze lineari, anello bidirezionale, salti di distanza limitata, griglia 2D/3D e grafo completo (apertura libera). Il grafo deve riflettere mosse concretamente eseguibili senza codice o istruzioni complesse. Una matrice non restringe fisicamente le scelte: se il lettore può aprire qualsiasi pagina, usare grafo completo, non imporre di nascosto le sue adiacenze.

Proposta dell'autore: matrice multidimensionale con proiezione virtuale che salvaguardi il lettore. Traduzione tecnica candidata: tensore sparso indicizzato per pagina, occorrenza lessicale e stato linguistico; stato composto da insieme delle analisi compatibili con il prefisso, vincoli semantici, storia delle pagine/occorrenze quando necessaria e stato di chiusura. Automi NFA/DFA, grammatica a feature o parser a più analisi, grafo prodotto navigazione × riconoscitore × memoria delle visite. La terza dimensione non modifica le parole già stampate. Per ogni storia raggiungibile, ogni pagina fisicamente accessibile e ogni parola stampata, verificare che la scelta preservi una via utile oppure abbia già raggiunto una conclusione conforme. La verifica universale deve poi escludere sequenze che evitano tutte le chiusure. Non basta che per ogni storia esista un'unica scelta buona; non basta che due parole risultino compatibili; non basta che l'unione dei lessici contestuali copra la pagina.

Formalizzazione: per tutti i percorsi e scelte ammessi, esiste un indice di chiusura e una interpretazione grammaticale/semantica ammessa dell'intero prefisso. L'esistenza di un'analisi non deve nascondere interpretazioni problematiche plausibili; registrare ambiguità e conflitti G2/G3. Con stato finito, cercare cicli raggiungibili non accettanti; per navigazione senza ripetizioni, controllare anche terminali non accettanti. Usare limiti espliciti se lo stato è illimitato. Misurare esplosione combinatoria, compressione/sparsità e tempo/memoria; nessun falso verde su timeout.

## 5. Espressività e biblioteca prima della restrizione delle grammatiche

Costruire una biblioteca pilota con fonti ammissibili prima di decidere limiti; l'acquisizione massiva resta R01 salvo approvazione. Patrimoni: lessico e morfologia, concetti, sintassi, retorica, strutture combinatorie. Estrarre relazioni, polarità, negazione, modalità, agenti, causalità, condizioni, contrasti, analogie e ambiguità. Tradurre concetti con lessico ammesso senza copiare la formulazione. Provenienza, licenze, deduplicazione, tracciabilità e controllo originalità obbligatori. Separare fonte storica dal testo destinato a stampa.

Famiglie da esplorare: grammatica rotante, pagine miste controllate (funzioni anziché una sola POS), omografi e parole multifunzione, grammatiche sovrapposte, distanze di chiusura per origine e direzione, condizioni, causali, concessive, comparative, relative, avversative, paradossi, metafore, parallelismi, negazioni. Non imporre simmetria letterale. Confrontare pensieri brevi e lunghi, copertura di concetti, naturalezza e ricchezza; la mera combinatoria non è valore editoriale.

Conformità filosofica hard: escludere consigli pericolosi, prescrizioni dannose, negazioni o ruoli che cambiano il senso in modo incompatibile con la policy. Non confondere riflessioni sulla sofferenza con prescrizioni problematiche. Non basta una blacklist o una similarità testuale. G2/G3 devono verificare relazioni e polarità; profondità e poesia non sono proprietà matematiche universali dimostrate da una rubrica. PASS nel modello, FAIL con controesempio, UNKNOWN se insufficiente. Separare proprietà hard da obiettivi soft senza ridurre l'obiettivo editoriale. Nessun verde globale se una proprietà obbligatoria è ignota.

## 6. Sintesi automatica — preservare il punto 8 del confronto

Tracegen come scopritore di grammatiche, non soltanto generatore. CEGIS (counterexample-guided inductive synthesis) e SyGuS (syntax-guided synthesis): definire spazio di soluzioni, generare candidato, verificatore indipendente cerca una violazione, apprendere vincoli dal controesempio, rigenerare, conservare le soluzioni dimostrate e ottimizzarle. La specifica non deve essere indebolita per far passare il candidato. Confrontare enumerazione esaustiva, Z3, cvc5/SyGuS, OR-Tools CP-SAT, automi, grafi e model checking. La sintesi non produce automaticamente una buona grammatica italiana: occorre codificare criteri e misurare la copertura con fonti indipendenti. Nessuna libreria prescelta senza studio API, licenza, download isolato e spike comparativo. Nessuna implementazione produttiva anticipata.

Ottimizzazione multiobiettivo: densità per pagina, numero pagine, diversità di funzioni grammaticali, concetti e figure retoriche, lunghezze e naturalezza, qualità misurata G3, distanza massima di chiusura, chiusure successive, libertà di navigazione, rischio di controesempi, costo computazionale. Usare frontiera di Pareto e comparazioni a parità di vincoli; non ottimizzare il numero delle combinazioni sacrificando la missione. Separare numero di percorsi da numero di stringhe e concetti distinti.

## 7. Programma di esperimenti R00 — preservare il punto 9 del confronto

| ID | Ricerca | Evidenza attesa |
|---|---|---|
| E01 | Pagine miste controllate vs omogenee vs miste indiscriminate | Densità, copertura, controesempi, medesimo lessico |
| E02 | Grammatiche rotanti, sovrapposte e parole multifunzione | Analisi alternative reali, chiusure e varietà |
| E03 | Ancore obbligatorie e premature | Prova o controesempio per primo punto |
| E04 | Ancore contestuali, nessun punto, tutti punti | Prima chiusura inevitabile e falsi atterraggi |
| E05 | Ripartenza dalle ancore e recovery | Copertura di ogni occorrenza e nuove chiusure |
| E06 | Grafi, matrici 2D/3D, stati e proiezioni | Universalità sul grafo prodotto, costo e limiti |
| E07 | Salti limitati, salti arbitrari, cambi di direzione | Profili fisicamente realizzabili; controesempi |
| E08 | Navigazione senza ripetizioni | Confrontare memoria delle occorrenze e pagine; terminali |
| E09 | Periodi complessi e diverse distanze | Funzioni, subordinate, negazioni e naturalezza |
| E10 | Biblioteca pilota lessicale/concettuale/retorica | Fonti, licenze, estrazione e capacità espressiva |
| E11 | Conformità filosofica G2/G3 | Test negativi di polarità, ambiguità, consigli dannosi |
| E12 | Sintesi automatica CEGIS/SyGuS | Verificatore indipendente, convergenza, casi impossibili |
| E13 | Ottimizzazione multiobiettivo | Frontiera di soluzioni, risultati riproducibili |

Non sono nuove fasi della roadmap. Ordinare e raggruppare gli spike in modo empiricamente efficiente; partire dalle prove più economiche che discriminano le ipotesi, poi ampliare solo quelle promettenti. Per ciascun esperimento dichiarare ipotesi, input, regole, criterio di successo, evidenze, controesempi, limiti, costi e decisione. Verificare i numeri sperimentali storici con script riproducibili prima di usarli come baseline: le simulazioni citate nelle chat precedenti non sono allegate qui come prove certificate. Correggere le carenze della prima review: diff reale, esito assertivo delle proprietà, DFA/SMT indipendenti dal generatore, accordo soggetto-verbo non esteso indebitamente all'oggetto, test negativi respinti per la ragione attesa.

## 8. Nuova prova riprodotta il 10 dicembre — apertura casuale

Quattro pagine, tre parole ciascuna, ogni pagina visitata al massimo una volta. Si usa una grammatica astratta che accetta da 3 parole in poi se sono presenti S (soggetto), V (verbo) e almeno uno fra T (tempo) e M (modo), nell'ordine scelto. Non è un parser italiano né una garanzia aforistica. Ogni percorso massimale visita quattro pagine; per questo modello tutte le 24 permutazioni contengono S e V alla fine. Enumerati 24 × 3^4 = 1.944 percorsi lessicali completi; prima chiusura a 3 parole: 972; a 4 parole: 972; senza chiusura: 0. Un esempio di prefisso non accettato: `talvolta lentamente tutto`. Non è consentito dichiararlo traccia completa. Questo mostra raggiungibilità strutturale con salto libero e senza rivisitazione, non validità di ogni arresto, di ogni ordine italiano o di un corpus grande. I punti su tutte le parole non cambiano questi conteggi.

Codice Python standard, riproducibile:

```python
from itertools import permutations, product
from collections import Counter
banks = {'S': ['tutto', 'qualcosa', 'qualcuno'],
         'V': ['cambia', 'ritorna', 'svanisce'],
         'T': ['talvolta', 'raramente', 'spesso'],
         'M': ['lentamente', 'gradualmente', 'impercettibilmente']}
counts = Counter()
for order in permutations(banks):
    for words in product(*(banks[r] for r in order)):
        hit = next((k for k in (3, 4)
                    if {'S', 'V'} <= set(order[:k])), None)
        counts[hit] += 1
assert counts == {3: 972, 4: 972}, counts
print(counts)
```

Il modello è volutamente semplice: non usa la matrice di stati completa né congiunzioni. La sua utilità è rendere verificabile la differenza tra scelta libera, arresto libero e chiusura inevitabile. Per l'apertura casuale, con N pagine distinte e v pagine costituite esclusivamente da predicati, almeno un predicato è inevitabile entro N-v+1 visite distinte; non ne segue la correttezza dell'intera frase. La presenza di sole alternative non predicative su molte pagine permette di ritardare la chiusura. Se il libro permette di rivisitare pagine, il limite cambia e possono esistere cicli improduttivi.

## 9. Fonti e strumenti candidati

- Automi a più interpretazioni: https://opendsa-server.cs.vt.edu/OpenDSA/Books/FLAnotes/html/NFA.html ; https://open-book-project.github.io/mathematics/discrete_mathematics/automata-and-languages.html
- NuSMV, CTL AF/EF: https://nusmv.fbk.eu/userman/v21/nusmv_2.html ; https://nusmv.fbk.eu/papers/sttt_j/html/node20.html (bounded CTL)
- NetworkX, SCC e percorsi massimi: https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.components.strongly_connected_components.html ; https://networkx.org/documentation/stable/reference/algorithms/generated/networkx.algorithms.dag.dag_longest_path.html
- cvc5/SyGuS: https://cvc5.github.io/docs/cvc5-1.0.1/examples/sygus-grammar.html ; https://cvc5.github.io/docs/latest/options.html
- Z3: https://microsoft.github.io/z3guide/ ; OR-Tools CP-SAT: https://developers.google.com/optimization/cp/cp_solver/ ; vincoli di tabella: https://developers.google.com/optimization/assignment/assignment_groups
- Grammatical Framework: https://www.grammaticalframework.org/ ; Universal Dependencies italiano: https://universaldependencies.org/it/ ; risorse su proverbi italiani: https://www.proverbi-italiani.org/ ; proverbIT: https://huggingface.co/datasets/emensa/proverbIT

Fonti di riferimento e candidati, non benchmark o licenze già approvate. Verificare nella fase pertinente, integrare solo strumenti realmente utili e compatibili con la distribuzione.

## 10. Evidenze spike lab `Esperimenti/r00_lab` (10/12/2026)

- Riprodotto assertivamente 972+972 del modello 1944 (senza rivisita di pagina).
- Con rivisita libera e bound 4: migliaia di percorsi senza chiusura astratta (6048 no_closure su len=4).
- Scelta avversaria su libro-trappola: prima chiusura a k=6 (ritardo rispetto al minimo 3).
- DFA costruito dalla regola (non dai percorsi) allineato; Z3 dimostra inevitabilità sul modello a permutazione; accordo oggetto confutato come regola indebita.
- Ancora obbligatoria a seconda parola: controesempio editoriale (traccia di 2).
- CEGIS/Z3 mini e CP-SAT densità: utili come motori di ricerca, non come prova di aforismi.
- Matrice E01–E13 in `Esperimenti/r00_lab/results/matrix_E01_E13.md`.

## 11. Ciclo R00-lingua (PROMPT 003) — 10/12/2026

Work package interni (non nuove fasi roadmap): C01 strumenti → C02 corpus → C03 estrazione/benchmark → C04 G1 → C05 prefissi/math → C06 G2 → C07 CEGIS → C08 micro-libro → C09 consegna.

### 11.1 Modello prefissi
OPEN = non ancora pensiero completo ma esiste continuazione legale; CLOSED = accettato dai controlli; DEAD = nessuna continuazione legale senza modifiche retroattive; UNKNOWN = evidenza insufficiente. Una CLOSED può restare estendibile.

### 11.2 Limiti matematici (supervisore, riprodotti)
Con rivisita, no reuse occ_id, chiusura strutturale astratta S/V/(T|M): k=4 → 11880 percorsi, 6048 senza chiusura; k=9 → 725760 senza chiusura; k=10 → 0 senza chiusura. Bound necessario B ≥ Q+1 se Q occorrenze non-predicato (qui Q=9 → B≥10). Non applicare a grammatiche di chiusura diverse senza ri-dimostrazione. Equivalenza stati: conteggi di ruolo (immagine di Parikh) con moltiplicatore delle occorrenze residue.

### 11.3 G1 nuovo
Il G1 lab storico resta riferimento. Il nuovo `g1_seq_v2` analizza l'intera sequenza (Morph-it), accordo DET-NOUN, DET incompatibili, trailing DET, verbi finiti 3s adiacenti, pattern licenziati. PASS/FAIL/UNKNOWN distinti. Percentuali del G1 astratto lab **non** sono evidenza linguistica.

### 11.4 Corpus e micro-libro (storico R00-lingua)
Il corpus OCR da 300 "proverbi" e stato **INVALIDATED** in D01 (non erano unita proverbiali). Non riusare quelle statistiche. Il micro-libro linguistico di quel ciclo resta esperimento grammaticale separato, non evidenza di biblioteca.

### 11.5 CEGIS
Ciclo reale a 2 iterazioni: disposizione con `il`+`ogni` invalidata da controesempi bigram → vincolo `forbid_il_ogni_same_book` → disposizione senza `ogni`. Non è scoperta di grammatica universale.

### 11.6 Minimo editoriale
Confermato: una o due parole non sono traccia conforme alla missione. **Nessun** minimo arbitrario di lunghezza editoriale oltre quanto emerge da ricerca linguistica/matematica. Rimossa ogni contraddizione documentale su un preteso minimo fisso di due parole come obiettivo positivo.

## 12. Work package interni R00 (PROMPT 004)

D01 Biblioteca autentica · D02 GF/G1 · D03 Semantica · D04 Prefissi · D05 Sintesi/micro-libro · D06 Conclusioni.
Non sono fasi roadmap. Oggi eseguito solo D01.

### 12.1 Invalidazione corpus R00-lingua
`Esperimenti/r00_lingua/corpus/` = **INVALIDATED**. Metodo OCR a riga; contaminazione da paratesti (P0001, P0005, P0010, P0015, P0020, P0023). Conservato come fixture negativa. Statistiche lunghezze/coordinazioni **non** riusabili.

### 12.2 Biblioteca D01
Pipeline in `Esperimenti/r00_d01_biblioteca/`. Fonte VERIFIED: Pensieri Leopardi (Wikisource, 111 unità). Giusti/Gotti incompleti su WS. Crusca non acquisita (diritti UNKNOWN).

## 13. D01-B (10/12/2026)

Correzioni: intestazioni romane fuori dal testo linguistico (18911/18800 token); provenienza forte; diritti fail-closed; licenza CC BY-SA 4.0 documentata; niente soglia di 5 parole.
Patrimonio A: 300 frasi Tatoeba tag `proverb` (CC BY 2.0 FR, autenticita storica non certificata).
Patrimonio C: 111 Pensieri Leopardi conservati.
TextGrid Proverbs (Italian) = libro biblico, non proverbi popolari. Crusca ancora UNKNOWN.
Segmentazione concettuale dei pensieri lunghi: pianificata, non implementata.

## 14. D01-E — Italian-only spike (10/12/2026)

TRACEGEN IS ITALIAN-ONLY. Traduzione locale: DISCONTINUED. Spike ingestione Morph-it!.

## 15. D01-F — consolidamento definitivo (10/12/2026)

ITALIAN-ONLY. NO TRANSLATION PIPELINE. NO LLM RUNTIME. SOURCE-INDEPENDENT GENERATOR.
Bonifica corpus EN/ZH e infrastruttura traduzione. Fonti IT: Bilara Zappa CC0; Tagore Taglialatela OCR; Castellani OCR; Heusos XXM quarantena diritti.
Correzioni ingestione: lingua, token coverage, morph PARTIAL, rights registry fail-closed, editorial REJECTED, dedupe, schema types, fixture separate.
Direzioni **preservate**: matrice; apertura casuale; bidirezionalità; rivisitazione; memoria occorrenze; grammatiche sovrapposte; parole multifunzione; ancore/punti; raggiungibilità inevitabile; CEGIS/SyGuS; Pareto; prefissi; E01–E13; G0–G3; GF RGL.

## 16. Decisioni editoriali autore (confermate in D02)

- Tagore Uccelli migranti Taglialatela: **APPROVED** (fonte/direzione; non ogni OCR).
- SuttaCentral Zappa: **APPROVED_WITH_EXCLUSIONS**.
- Laozi Castellani: **APPROVED_WITH_EXCLUSIONS**; record D01-F 44 **INVALIDATED**.
- Heusos Xin Xin Ming: **QUARANTINE**.

## 17. D02 — grammatica formale italiana (10/12/2026)

Laboratorio `Esperimenti/r00_d02_grammatica`.
- GF RGL reale (`mkCl`/`mkNP`/`mkVP`/`mkUtt`); PGF compilato; linearize/parse nel dominio lessicale.
- Distinzione printed_form vs syntactic_words; PARTIAL_COMPONENTS; ambiguita morfologiche conservate.
- GRAMMAR_LIBRARY sperimentale; generazione controllata; G1 indipendente da GF round-trip.
- Benchmark DEV/VAL/HELD_OUT; regressioni storiche a 0 FP held-out.
- Limite documentato: RGL `apriscono` vs italiano `aprono` → UNKNOWN di copertura.
- Matrice multidimensionale / CEGIS / SyGuS / Pareto: **preservate**, non implementate come tensore definitivo.
- **D02 NON auto-approvata.** STOP verso supervisione GPT. D03/R01 non avviati.

## 17b. D02-B — generalizzazione e G1 rigoroso (10/12/2026)

Supervisione: D02 PARTIAL; G1 precedente **FAIL/INVALIDATED** (blacklist regex sui controesempi).
- Divieto permanente: blacklist/whitelist frasi; regex su esempi; PASS senza analisi completa.
- Nuovo G1: Morph-it → feature → NLTK FeatureEarleyChartParser; FAIL vs OUT_OF_DOMAIN distinti.
- GF: `aprire` via BeschIta `aprire_102` → *aprono*.
- 960 frasi generate; 12 mutazioni; benchmark riorganizzato (HISTORICAL_REGRESSION; GPT_SUPERVISOR_HOLDOUT vuoto).
- Corpus letterario: parsing sintattico Level A non coperto (OOD) — limite esplicito.
- Architettura raccomandata: GF + Feature Grammar indipendente + Morph-it.
- **D02-B NON auto-approvata.** D03 non avviata.

## 17c. D02-C — CNL espressivo (10/12/2026)

Strategia: Controlled Natural Language (non parser universale; non frasi scolastiche uniche).
- Baseline git locale `baseline-pre-d02c` (`f3fc862…`); nessun remote.
- Riproducibilità REVIEW_FIXTURE: `portable/tokenize.py`, `morph_it.py`, fixture stesso formato Morph-it.
- Articoli: allomorfia su parola immediatamente successiva; elisione femminile facoltativa nel registro Tracegen.
- Copertura input integrale: token non WORD non ignorati → REJECTED.
- Valenze multiple dichiarative in `valency/frames.jsonl`.
- Costruzioni: C1 negazione, C2 copula, C3 PP, C4 modalità+inf, C5 coordinazione (composition).
- GF: 312 linearizzazioni reali (`GF_LINEARIZATION`); sample G1 77/80.
- Mutazioni sistematiche 16/16; composition 6/7 SUPPORTED; dual-run hash identico fp=0.
- Letterario: unità complete 0/35; estratto autentico verificato *Il cielo dura.*
- T-PAS: non scaricato indiscriminatamente; utile solo se licenza/permessi commerciali chiari.
- **D02-C PARTIAL, NON auto-approvata.** STOP supervisione GPT. D03/D04/R01 non avviati.

## 17d. U01 — Micro-universo 001 (10/12/2026)

Cambio metodologico: cicli verticali completi invece di D02→D03→D04 sequenziali isolate.
- 10 fonti documentate (Tagore/Zappa/estratto Castellani); CONCEPT_LIBRARY compositiva.
- Vocabolario CANDIDATE; 10 riformulazioni G1-PASS; L enumerato ~16920.
- Verificatore esatto M0–M4; controllo GPT 336=P(8,3); P0 M4 sì; P3 M4 no (controesempi SVO).
- MICRO_BOOK_U01.html autonomo; certificato PARTIAL; LOCK non proposto.
- **U01 NON auto-approvato.** U02 non avviato.

## 17e. K0 / LO — Lexical Objects (10/12/2026)

Documenti: `Evergreen/R00_U01_K0_LO/00–05`.
- Verificatore corretto: EXISTS=OR, ALL_PATHS=AND; fixture ABC M4=FALSE.
- Oggetti lessicali versionati; spike CCG; regola R_FLEX {INDEF,V1,ADV}.
- Nucleo P3 SAT: `tutto cambia oggi` (+5 permutazioni), B=3. Level A+B candidate storico; non C; non LOCK.
- Lab: `Esperimenti/r00_u01_k0_lo`. Ritorno a K0 senza aprire K1/U02.

## 17f. K0.2 consolidamento PROMPT 015 (10/12/2026)

- LO = ramo tecnico **CONCLUSO**; evidenze in K0; LO2 non aperto.
- K0.1 congelato (`results_k01_frozen/`); revisione K0.2.
- UNKNOWN a tre valori: M4_UNKNOWN ≠ controesempio; suite GPT 6/6.
- Profili Lexical Objects guidano il motore (ablation 8/8); G2 tipizzato; semantica AT(TIME,PRED(ENTITY)).
- Certificatore fail-closed su tampers reali.
- Fonte: candidato storico = MATHEMATICAL_KERNEL_ONLY; LEVEL C no.
- Claim: **KERNEL_PASS / SOURCE_PIPELINE_PARTIAL**. LOCK no. K1/U02/R01 no.

## 17g. K0.3 source-to-book PROMPT 016 (10/12/2026)

- Proprietà LexDB rese operative (ablation A–J); L_CLOSED ≡ CLOSED; certificatore schema chiuso.
- Nucleo autentico candidato: U01-S08 extract → `{dentro, nasce, quiete}` / `AT(INSIDE, ARISE(QUIET))`.
- Kind: SOURCE_CONCEPT_EXTRACT; LEVEL C non dichiarato; LOCK no.
- Pressione N=4 storica: M4_FALSE 12/12.
- Claim: LEVEL_B_TECHNICAL_PASS / SOURCE_PIPELINE_EXTRACT_CANDIDATE. Non pipeline integralmente verde.

## 17h. K0.4 gate finale PROMPT 017 (10/12/2026)

- Correzioni proprieta/regole/feature/certificatore; R_LOC licenze per famiglia d'ordine.
- Nucleo extract U01-S08: CERTIFICATE_PROPOSED tecnico; EDITORIAL PENDING.
- Teorema famiglie disgiunte; N>=4 M4_FALSE nel dominio dichiarato.
- K1_EXPANSION_REQUIREMENTS.md redatto senza aprire K1.
- LEVEL C ammissibile come extract autonomo documentato, non ancora approvato.

## 17i. Prompt 027 — verifica libro intero (10/12/2026)

- Errore composizione: blocchi SAT 025/026 ≠ `BOOK_M4_GLOBAL`.
- Controesempi GPT riprodotti sui bundle 026; metriche forme/eccesso corrette.
- Teorema IMP/ADV (dominio probe): N≤7.
- CEGIS reale su molteplicita; MDD/DFA ridotto con parita; bench OR-Tools/Z3 locali.
- Contratti: `BOOK_GLOBAL_SYNTHESIS_CONTRACT.md`, `SOLVER_BENCHMARKS.md`.
- Distanza target 100–200: non dimostrata sotto P3 globale.

## 18. Decisioni aperte e STOP

Confermati: Italian-only; universi incrementali; LO concluso; K0 CERTIFICATE_PROPOSED.
Aperti: Level B FULL; Level C editoriale; LOCK; freeze contratto; scelta strategia K1;
profilo navigazione non-P3; espansione LexDB oltre IMP/ADV; densita/doppioni editoriali.
Non congelare il contratto. Non chiudere R00. Non avviare R01/K1/U02 senza supervisione.
