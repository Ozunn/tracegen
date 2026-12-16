# TRACEGEN | LO-01 — Specifica degli oggetti lessicali
Versione 1.0 · 10/12/2026 · specifica sperimentale, non implementazione certificata.

## 1. Principio
Una parola non è un'etichetta POS né una stringa isolata. È una superficie associata a un insieme di letture tipizzate, ciascuna con capacità, obblighi, restrizioni e composizione semantica. Il generatore sceglie oggetti/occorrenze; il parser conserva le letture coerenti; il solutore cerca configurazioni che rendano inevitabile la chiusura. Le regole linguistiche costituiscono il modello, non verità universali scoperte dalla matematica.

Separare **catalogo candidato** (tutte le forme conosciute) da **vocabolario attivo** (forme consentite nel particolare universo) e da **multinsieme fisico del libro** (occorrenze realmente stampate). Non stampare tutte le forme profilate.

## 2. Modello normalizzato (proposta)
Usare JSONL dichiarativo + schema versionato; tipi, riferimenti e obbligatorietà validati. Una tabella di feature non è un certificato. ID immutabili, versioni nuove per modifiche, provenance per campo. Nessun comportamento implicito o default permissivo.

| Entità | Campi essenziali |
|---|---|
| Lexeme | lexeme_id, lemma, language=it, pos candidate, senses, provenance, version |
| Form | form_id, lexeme_id, surface, normalized_lookup, morphological_reading_ids, orthographic_constraints, components candidates |
| Reading | reading_id, form_id, category, features, frame_id (se applicabile), sense_id (se noto), combinatory_type, constraints, evidence_ids, status |
| Frame | frame_id, lemma, required/optional args, roles, order/reggenza, preposition, agreement, realizations, semantic signature, evidence |
| Sense | sense_id, concept references, domain type, predicate or constant, licensing conditions, known scope, evidence |
| Rule | rule_id/version, typed input/output, direction, unification, preconditions, semantic composition, examples, evidence, status |
| Occurrence | occ_id, page_id, form_id, exact printed surface, position, punctuation profile |
| Evidence | evidence_id, source URL or internal path, edition/version/commit, locator, sha256 where applicable, license, method, reviewer/date |

Ogni forma omografa può collegarsi a più lemmi e letture. Non duplicare arbitrariamente la superficie stampata per rappresentare più analisi. Distinguere analisi interna e scelta fisica.

## 3. Feature e stati
Categorie e feature: POS/category, gender, number, person, tense, mood, verb_form, definiteness, polarity, onset, valency, syntactic slots, component spans, register. Separare: APPLICABLE_VALUE, NOT_APPLICABLE, UNKNOWN, AMBIGUOUS (insieme esplicito), CONFLICT. Una variabile logica da unificare è diversa da un dato sconosciuto; UNKNOWN obbligatorio non certifica compatibilità. Valori multi-lettura non vanno appiattiti in un unico profilo con feature indipendenti: si perderebbero correlazioni (es. persona/numero e lemma).

Stati di evidenza per lettura: IMPORTED, DERIVED_CANDIDATE, TESTED_IN_DOMAIN, VERIFIED_IN_DOMAIN, UNKNOWN, INVALIDATED, QUARANTINED. Distinguere fonte documentale, licenza, validità morfologica, prova sintattica, autorizzazione semantica e disponibilità produttiva. Un profilo sperimentale può avere campi non pertinenti non valorizzati; non può entrare in una chiusura certificata con requisiti obbligatori sconosciuti.

## 4. Esempio: cura (illustrativo, non dato acquisito)
```json
{
  "form_id": "it:surface:cura",
  "surface": "cura",
  "readings": [
    {"id":"cura:n:sg","lemma":"cura","pos":"N","features":{"gender":"F","number":"SG"},"type":"N[F,SG]","sense":"CARE_N","status":"DERIVED_CANDIDATE"},
    {"id":"curare:v:ind:3sg:trans","lemma":"curare","pos":"V","features":{"person":3,"number":"SG","mood":"IND","tense":"PRES"},"type":"(S\\NP[3,SG])/NP","frame":"CURARE_TRANS","sense":"CARE_V","status":"DERIVED_CANDIDATE"},
    {"id":"curare:v:imp:2sg","lemma":"curare","pos":"V","features":{"person":2,"number":"SG","mood":"IMP"},"type":null,"status":"UNKNOWN"}
  ]
}
```
Il profilo reale deve acquisire tutte le letture documentate, non soltanto queste. Tipo e senso sono associati alla singola lettura. Non attribuire automaticamente il senso di guarigione fisica a una metafora. La valenza può prevedere uso assoluto, transitivo, altro frame: ammettere solo quelli supportati.

Esempio determinante `il`: richiede un nome o costituente nominale a destra, con accordo M/SG, e allomorfia dipendente dalla forma immediatamente successiva; `il sogno` vs `lo strano sogno`. Non è corretto usare l'onset del nome principale a prescindere dai modificatori. Elisione femminile facoltativa nel registro documentato; varianti e prestiti non vanno rifiutati per analogia meccanica.

Esempio `nell'acqua`: un'unità fisica, componenti interni e span tracciati. Non aggiungere lettere/spazi al testo stampato; verifica della ricostruzione e dell'intero frammento lessicale. `nell'xyz` non deve diventare automaticamente un sostantivo. `l'andare` può richiedere nominalizzazione dell'infinito. `un'altro` non è l'ortografia maschile standard. Le analisi di clitici devono verificare il verbo base e la trasformazione, non soltanto il suffisso.

## 5. Composizione categoriale: spike prioritario
Notazione: `X/Y` richiede Y alla destra, produce X; `X\Y` richiede Y alla sinistra, produce X. Applicazione in avanti `(X/Y) Y → X`; all'indietro `Y (X\Y) → X`. Il calcolo è direzionale e non commutativo. Una grammatica CCG può aggiungere composizione, type raising e altre regole; introdurle solo con motivazione e limiti. Nessuna permutazione gratuita.

Esempio semplificato, privo delle feature complete:
```
la              memoria      custodisce       ricordi
NP/N            N            (S\NP)/NP        NP
       NP                         S\NP
                         S
```
Letture, accordi, valenza e semantica devono essere verificati sullo stesso albero. Un determinante non può essere considerato autonomo. Un tipo categorico non esaurisce tutte le proprietà della parola. Una categoria a più funzioni deve produrre più analisi, non la scelta arbitraria della prima.

### Spike eseguito da GPT (non da Cursor)
NLTK 3.9.2, `CCGChartParser`, `ApplicationRuleSet`, lessico artificiale dichiarato:
```
:- S, NP, N
la => NP/N
memoria => N
ricordi => NP
custodisce => (S\NP)/NP
```
Esiti effettivi: `la memoria custodisce ricordi` 1 albero; `memoria la custodisce ricordi` 0; `la memoria ricordi custodisce` 0. Dimostra direzionalità del piccolo lessico, non correttezza dell'italiano, semantica, accordi o proprietà P3. Repro: `lexicon.fromstring`, `chart.CCGChartParser(lex, chart.ApplicationRuleSet)`, `list(parser.parse(text.split()))`. Nessuna nuova libreria installata per questo test.

## 6. Vincoli non locali e architettura
`La memoria delle esperienze cambia`: l'accordo si applica al soggetto memoria, non all'ultimo nome plurale. Una matrice pairwise è al massimo filtro necessario: non basta per portata della negazione, reggenza, incassamento, accordo a distanza o letture alternative. Usare struttura globale, chart, unificazione e composizione tipizzata.

Riusare Morph-it! per morfologia; GF RGL per generazione/analisi di riferimento; NLTK Feature Grammar per accordi e struttura; sperimentare NLTK CCG con un adattatore di feature, oppure feature grammar lessicalizzata se più robusta. Non assumere che NLTK CCG includa una grammatica italiana o unificazione completa delle feature. Confrontare empiricamente, non migrare tutto. Il contratto degli oggetti deve essere indipendente dal parser scelto.

Flusso: sorgenti/fixture → normalizzazione dei profili → letture candidate → parsing con vincoli → alberi/derivazioni e formule → G1/G2/G3 → compilazione del linguaggio → verifica fisica. Cache, trie o automa derivati dalle regole sono ammessi come rappresentazioni compilate, non whitelist manuali.

## 7. Proprietà derivate, non annotate a mano
Calcolare FIRST(L), LAST(L), set di lunghezze, prefissi grammaticalmente estendibili, obblighi residui, coppie compatibili in contesto, famiglie di incompatibilità, copertura e risorse necessarie. Tutte sono relative a versione, dominio e profilo. Un prefisso che non è frase completa può essere utile. Una coppia adiacente non ammessa come frase isolata può comparire come sottostringa valida; non ricavare blacklist da mancato parsing di due parole. Per P3 un prefisso irrecuperabile è fatale; una sottostringa interna richiede prova diversa.

## 8. Scalabilità ed economia
Primo campione indicativo 20–50 lemmi (partire dai 35 record U01, evitare acquisizioni superflue); distinguere lemmi, letture e forme. Nessun numero minimo da gonfiare. Profilare automaticamente dove possibile, dichiarare UNKNOWN dove manca evidenza, integrare soltanto i frame necessari. 100–300, 500–1000 e oltre sono possibili scale future, non autorizzate ora. La profilazione non va ripetuta a ogni libro; le proprietà derivate e i certificati vanno invece ricalcolati dopo modifiche rilevanti. Nessuna promessa che non si dovrà più intervenire sulla grammatica.
