# Proposta di contratto matematico e linguistico — R00 (bozza)

Stato: proposta da supervisione GPT e decisione autore. Non implementazione produttiva.

## 1. Dominio fisico (G0)

- N pagine attive ordinate; W_i forme ortografiche distinte stampate.
- Unita selezionabile = forma stampata (NFC); non coincide necessariamente col token NLP.
- Partenza: qualsiasi pagina attiva. Direzione: costante per traccia, d in {+1,-1}.
- Modello consigliato: **circolare** con k <= N e senza rivisite nella stessa traccia.
- Lunghezza minima logica: k >= 2. Una parola non chiude mai.
- K(s,d): insieme delle lunghezze di chiusura ammesse, **indipendente dalle parole** (profilo candidato).
- Chiusura cartacea: regola analogica esplicita (passi, parita, o segnale tipografico non invasivo). Stop «quando la frase sembra completa» senza segnale e fuori dominio dimostrabile.
- Punteggiatura: solo renderer deterministico post-scelta; non altera parole/ordine.
- Reversibilita strutturale: k in K(s,d) implica k in K(i_{k-1}, -d).

## 2. Linguaggio ammissibile B

B = unione dei prodotti cartesiani sulle pagine dei percorsi chiusi, filtrata da G1 ∩ G2 ∩ G3.

Il profilo **FULL** (ogni parola di ogni pagina in ogni percorso chiuso) e matematicamente compatibile solo con famiglie altamente simmetriche. Con linguaggio ricco (DET, genere, asimmetrie) FULL fallisce: dimostrato negli spike (12/48 e 8/128).

Profilo proposto per R00+ (da approvare): **SLOTTED**
- ogni pagina ha un ruolo tipizzato (es. N_subj, V, N_obj);
- tutte le forme della pagina rispettano il ruolo;
- il lettore sceglie liberamente qualsiasi parola della pagina (liberta locale piena);
- non tutte le sequenze di ruoli sono frasi: solo i pattern in K e GrammarSnapshot.

## 3. Livelli di garanzia

| Livello | Predicato | Metodo | Verde significa |
|---|---|---|---|
| G0 | Percorso legale, k>=2, chiusura in K, no dead-end, reverse strutturale, parole stampate | Enumerazione + DFA/Z3 indipendenti | Il percorso esiste sul libro |
| G1 | Pattern POS/ruoli, morfologia, accordo, completezza | Accettore tipato indipendente dal generatore | Frase grammaticale nel modello |
| G2 | Frame, ruoli, polarita, compatibilita tipata | Algebra di tipi / tabelle finite versionate | Compatibile col modello semantico |
| G3 | Regole editoriali deterministiche (cliche, registro, ridondanza, distanza fonti, ritmo) | Predicati versionati + metriche soft separate | Conforme alla rubrica congelata, NON «bello per tutti» |

Stati: PASS / FAIL / UNKNOWN / NOT TESTED. Nessun verde globale se un hard e FAIL o UNKNOWN.

## 4. Cosa e dimostrabile / assunzione / irrisolto

**Dimostrabile (spike):** conteggi; no-dead-end circolare vs fallimenti lineari; reverse strutturale; enum=DFA; Z3 allineato; locale≠globale; negativi riconosciuti; anti-tautologia; FULL ricco incompatibile.

**Assunzioni:** circolarita accettata; K indipendente dalle parole; segnale cartaceo di stop; profilo SLOTTED al posto di FULL puro.

**Irrisolto (richiede decisione):** segnale di stop su carta; minimo editoriale effettivo; se andata e ritorno devono preservare lo stesso significato o solo grammaticalita; soglie G3; clearance titolo.

## 5. Biblioteca concettuale (fondamenta, non R01)

Concept = predicato astratto + ruoli tipati + polarita + modalita + condizioni + forma retorica + provenienza.
Proprieta richieste:
1. Separazione significato / formulazione.
2. Derivazione spiegabile senza LLM/ML.
3. UNKNOWN se ambiguita non risolvibile.
4. Realizzazione solo in schemi ammessi; mai riparazione post-scelta del lettore.
5. Copertura misurata; non promessa di ogni concetto italiano.

## 6. Raccomandazione tecnica

Adottare **circolare + K strutturale simmetrizzabile + profilo SLOTTED + verificatori indipendenti (enum/DFA/Z3)**.
Esplorare famiglia N–V–N (e arricchimenti controllati) prima di DET-asimmetrici bidirezionali a k variabile.
Non usare LLM come giudice. GF e candidato R02, non gate R00.
