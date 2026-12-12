# 07 — Risorse: motivi, stato, come usarle

**Protocollo:** prima di ogni implementazione che tocchi lessico/schede/match, **rileggere** questo file +  
[`Evergreen/LMP/LMP_SOURCES.md`](../../Evergreen/LMP/LMP_SOURCES.md) +  
[`Evergreen/LMP/LMP_RESOURCE_REGISTRY.jsonl`](../../Evergreen/LMP/LMP_RESOURCE_REGISTRY.jsonl) +  
[`Evergreen/LMP/RESEARCH_LEDGER.md`](../../Evergreen/LMP/RESEARCH_LEDGER.md).

Priorità ufficiale SOURCES: (1) Morph/UD/GF in casa → (2) semantica IT con diritti → (3) statistiche → (4) NC solo autorizzate → (5) psico → (6) test fenomeni.  
**Misurare utilità per Tracegen, non prestigio.**

## Legenda stati

| Stato | Significato |
|---|---|
| ENGINE_CONNECTED | Collegato a codice/dati locali usabili |
| ACQUIRED | Presente in repo, non necessariamente nel motore Mix |
| STUDIED | Studiato documentato; **non** in cascata produttiva |
| METHOD_STUDIED | Metodo/formalismo; non dataset |
| ACCESS_BLOCKED / LICENSE_* | Non promuovere in commerciale |

Report: ~46 risorse; ENGINE_CONNECTED ≈ 3; molte STUDIED —  
[`LMP_COVERAGE_REPORT.json`](../../Evergreen/LMP/LMP_COVERAGE_REPORT.json).

---

## Tabella motivi (perché le volevamo)

| Risorsa | Perché (motivo preciso) | Stato tipico | Uso previsto Tracegen |
|---|---|---|---|
| **Morph-it** | Forme, lemmi, tratti; base porte morfologiche | ENGINE_CONNECTED | Schede morphology.*; Vocabolario |
| **LexDB Tracegen** | Modello FORM→READING→SENSE→FRAME interno | ENGINE_CONNECTED | Estendere, non motore parallelo (SPEC §2) |
| **CP-SAT / OR-Tools** | Sintesi libro a vincoli; capacity F | ENGINE_CONNECTED (lab) | G6 dopo nucleo; non riempire schede |
| **GF RGL** | Generazione/analisi simbolica candidati | ACQUIRED / probe | Adapter; non giudice letterario |
| **UniMorph** | Tagset morfologico universale / paradigmi | STUDIED | Mapping + completezza morfologica |
| **Wikizionario / Wiktextract** | Definizioni IT, sensi, relazioni (diritti CC) | STUDIED | G2 semantica lecita prioritaria |
| **wordfreq / CoLFIS** | Frequenze reali IT | STUDIED | Ranking soft; **mai** grammatica |
| **UD Italiano** | Dipendenze, accordo, slot statistici | STUDIED (licenze treebank!) | Preferenze/sintassi osservata; check NC |
| **LexIt** | Frame/slot/filler | STUDIED | Valenza/sintassi; diritti export |
| **T-PAS** | Pattern verbali, tipi semantici | STUDIED + LICENSE_UNKNOWN archivio | Solo ricerca autorizzata; non prod NC |
| **CompL-it / PAROLE-SIMPLE / ItalWordNet SQL** | Sensi/relazioni ricche | STUDIED / NC | Blocco commerciale finché non chiarito |
| **MultiWordNet** | Synset / allineamenti | STUDIED | Semantica se licenza OK |
| **Flex It** | Classi flessive N/ADJ | STUDIED | Morfologia / ranking |
| **Norme psico** (ItAoA, LEXVAR, CONcreTEXT, Sensorimotor, ELIta, IconicITA) | Familiarità, concretezza, affetto… | STUDIED | Soft / Qualità; **non** blacklist |
| **QFontMetricsF** | Larghezza reale token | Qt in GUI; adapter LMP no | Layout / densità tipografica |
| **KenLM** | Surprisal n-gram | STUDIED | Soft ranking; no hard constraint |
| **BLiMP-IT / AcCompl-it** | Benchmark fenomeni / accettabilità | STUDIED | Test; non runtime |
| **OntoLex / PROV / SHACL** | Modello dati + provenance + integrità | METHOD | Schema schede |
| **HPSG / DELPH-IN / CCG** | Unificazione tratti / MRS | METHOD | Motore porte; no grammatica IT completa acquisita |
| **Generative Lexicon** | Eventi, argomenti, qualia | METHOD | Modello semantico; non licenza metafore |
| **DFA (Daciuk) / matrici sparse / FCA / CEGIS / Pareto / ipergrafi** | Compressione stati, analisi, sintesi/verifica | METHOD | G5–G6; non day-1 GUI |
| **DICI-A / CombiNet** | Dispersione / combinazioni | STUDIED | Utilità da misurare; collocation ≠ frase autonoma |
| **AnIta** | Analizzatore morfologico storico | STUDIED | Alternativa se disponibile/diritti |

URL completi: [`10_Link_diretti.md`](10_Link_diretti.md) e `LMP_SOURCES.md`.

---

## Codice lab da non “perdere di vista”

| Modulo | Motivo |
|---|---|
| `lmp/unifier.py` | Motore transizioni multi-lettura |
| `lmp/profile_lmp.py` | Schede 173 con UNKNOWN onesto |
| `lmp/capacity_lmp.py` | Bound F≥D·b^(m−1) |
| `lmp/morph_map.py` | Tag Morph → campi |
| `lexmath/integral_profile.py` | Profilazione integrale candidati |
| `lexmath/discovery_cpsat.py` | Sintesi |
| `lexmath/context_matrix.py` | Matrice contesto |
| `symbolic/morph_lock.py` | Lock ruolo/simbolo (oggi in Mix path) |
| `symbolic/verify_trace.py` | Verifica multilivello |
| `symbolic/valence_rules*.py` | Valenza OD / intransitività |

## Anti-odissea (regola operativa)

Prima di scrivere codice nuovo:

1. Esiste già un modulo lab/SPEC per questo pezzo?
2. Quale **motivo** nella tabella sopra giustifica la risorsa?
3. Licenza OK per uso interno/editoriale?
4. La feature è **porta**, **soft** o **coda Qualità**?
5. Aggiornare RESEARCH_LEDGER se si studia qualcosa di nuovo.

Se la risposta a (1) è sì → **adattare/collegare**, non reinventare al buio.

## In parole semplici

Abbiamo già scritto *perché* volevamo Morph, GF, wordfreq, T-PAS, ecc. Questo foglio serve a non dimenticarlo: ogni strumento ha un ruolo; se lo ignori, ogni feature diventa un viaggio a caso.
