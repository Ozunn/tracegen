# Architettura proposta — motore verificabile e GUI portable

Python locale come orchestratore candidato; SQLite e JSON/JSONL come formati di lavoro, CSV per revisione e impaginatore. Non imporre framework pesanti. Separare motore deterministico da adattatori linguistici simbolici e UI. Nessun LLM/ML nella pipeline obbligatoria di estrazione, generazione o revisione. Conservare riproducibilità anche senza GPU e senza rete a runtime. R00 decide versioni, R01–R08 validano le dipendenze.

```
Evergreen/             contratti e stato
Piani/                 ricerca e gate
Assets/                logo e concept
src/tracegen/
  domain/              pagine, lessico, percorsi, contratti
  library/             ingestione fonti, concetti, provenienza, diritti
  lexicon/             import, normalizzazione, sensi
  grammar/             regole indipendenti, punteggiatura
  verification/        enumeratore, automi, SMT, certificati
  optimization/        CP-SAT, no-good, Pareto
  editorial/           regole, score, audit, controesempi deterministici
  layout/              impaginazione, PDF e round-trip
  storage/             SQLite, migrazioni, export
  cli/                 comandi e report
  adapters/            librerie simboliche e risorse approvate
  ui/                  shell Qt candidata e viste per fase (piano 15)
fixtures/              dati originali piccoli + golden
tests/                unità, integrazione, property, regressioni
Esperimenti/           spike e benchmark
data/                  raw immutabile / derived / approved
.cache/                download e risorse, ignorata da git
Must review/           delta e prove
```
Usare un solo nome per la cartella esperimenti nella repo reale (preferire `Esperimenti/` già presente). Non creare duplicati per seguire lo schema alla lettera.

## Contratti principali
- lexicon snapshot: ID, versione schema, sources/manifest, hash. grammar snapshot: profilo, regole, tipi, renderer e hash. Book snapshot: page_id ordinati, word_id + forme visibili, eventuali stop, layout_version, hash lessico/grammatica.
- Path: book_hash, start_page, direction, length, word_ids in ordine. La funzione render restituisce parole identiche e segni ammessi, più audit. Invariante reverse: inversione degli ID; il renderer inverso può cambiare punteggiatura solo per regole documentate.
- Counterexample: path, testo, gate, rule_id, severity, witness minimo, versione, stato. Certificate: dominio, assumptions, exact_method, tool versions, result PASS/FAIL/UNKNOWN, proof/log digest, counts, coverage, eventuale gap. Legare hash a layout stampato.
- Editorial record: sentence_id, path IDs, testo, punteggi, rule_ids, motivazioni e derivazioni, fonte, revision, validità, conflitti; audit append-only, nessun giudice umano/IA.
- Export: manifest JSON, CSV page_id,row,position,word_id,surface, PDF e file sorgente; estrazione round-trip dal PDF. Pubblicazione richiede snapshot bloccato.

## Interfacce da implementare solo nelle fasi relative
`tracegen library import/audit/compile`, `lexicon import/audit`, `grammar check`, `book generate`, `verify`, `optimize`, `review run/explain/export`, `layout export`, `release audit`. Nomi indicativi non ancora API pubbliche. Prototipi per singola fase prima di consolidare. Logging strutturato, seed, tempi, RAM, VRAM, exit code. Non scrivere report di successo prima del risultato. Transazioni SQLite e scrittura atomica, backup, nessuna perdita silenziosa.

## Contratti nuovi
Library source e Concept: source_id, rights, hash, topic, predicate, roles, polarity, modality, conditions, constraints, rhetorical pattern, traceability, eligibility, status; separazione raw/derived/approved. Un candidato di realizzazione ha concept_id, schema, word_ids, derivazione, percorso, stato. Distinguere copertura concettuale (esprimibile) da sicurezza di tutte le combinazioni (universale). Job deterministico con input hash, progress, cancel/resume atomico, export e risultati stabili; GUI chiama gli stessi servizi CLI. Build Windows onedir con runtime incluse, senza installazioni obbligatorie; non imporre framework prima dello spike. Vedi piano 15.
