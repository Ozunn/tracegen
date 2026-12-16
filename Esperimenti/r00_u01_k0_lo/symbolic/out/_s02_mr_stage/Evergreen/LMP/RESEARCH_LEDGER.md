# RESEARCH_LEDGER — protocollo permanente (Prompt 031)

Ogni ricerca scientifica rilevante per Tracegen va registrata qui e in `RESEARCH_LEDGER.jsonl`.

## Voce 031-001 — Pacchetto LMP Evergreen
- Problema: specifica operativa permanente LMP
- Data: 2026-12-10
- Fonti: LMP_SPEC.md, LMP_FIELDS.json (173), LMP_SOURCES.md
- Decisione: importare integralmente in `Evergreen/LMP/`
- Implementazione: import + integrita' file SHA256
- Test: `LMP_IMPORT_INTEGRITY.json`

## Voce 031-002 — Inventario risorse LMP_SOURCES
- Problema: nessuna risorsa ignorata
- Fonti: tutte le righe di LMP_SOURCES + extra (FCA, HPSG, CCG, Pareto, CEGIS…)
- Decisione: registry con stati distinti STUDIED/ACQUIRED/ENGINE_CONNECTED/…
- T-PAS/CompL-it/ItalWordNet: STUDIED, non acquisiti (licenza/accesso)
- Morph-it/LexDB/GF/CP-SAT: collegati al motore dove indicato

## Voce 031-003 — Limite F >= D * b^(m-1)
- Problema: matematica preventiva libro
- Fonti: LMP_SPEC §7; arxiv/automi; OR-Tools
- Decisione: implementare `lmp/capacity_lmp.py` + fixture
- Test: esempio 100/60/25 → D=240, K1 F=3840, K2 F=15360

## Voce 031-004 — Unificazione letture (cura)
- Problema: polisemia operativa
- Fonti: Morph-it; HPSG/unificazione come riferimento
- Decisione: `lmp/unifier.py` considera tutte le letture; conflitto elimina solo la lettura
- Test: demo cura nome vs imperativo

## Voce 033-S01-REVB — Scoperta autonoma + valenza + cross_check
- Problema: seed_lookup venduto come autonomia; [:3] false compatible; morpho fake PASS; GUI S00-only; ID instabili
- Data: 2026-12-11
- Fonti: Morph-it 0.4.8; grammatica scolastica IT (transitivi/intransitivi); non T-PAS produttivo
- Metodi: mode guided|autonomous; ranking generale; matched_readings ROLE_SPECS; prodotto teorico pieno o BLOCKED; regole OD S01
- Software/dati: valence_rules.py; candidate_search; expansion_s01; fixture aggiornata
- Proprieta': PASS_FORMAL/PASS_SCHEMA ≠ linguistica integrale; FAIL valenza ≠ editoriale
- Decisione: gate = autonomous (B); A conservata; no S02/LOCK; Must review solo ultimo ZIP
- Implementazione: GUI corpus/worker/preview; stable tr_*; merge surface-safe
- Test: tests_s01 REV.B; GUI interattiva; 256 PASS_MACHINE sperimentale
- Risultati: auto dici/anzi/afre/albe (tag_scan_ordered); CURRENT invariato

## Voce 033-S01 — Laboratorio espansione lessicale (storico, seed)
- Problema: scoperta automatica parole compatibili per ruoli S00; prereq A–F
- Data: 2026-12-11
- Fonti: Morph-it 0.4.8 (CC BY-SA 2.0/LGPL); T-PAS FBK CC BY 3.0 vs UniPV BY-NC; LexIt L12-1356 (valutato, non integrato)
- Metodi: parse tag strutturato; query SQLite reale; cross-check prodotto; micro-gate 4×4
- Software/dati: morphit_048.sqlite; subset T-PAS sperimentale LICENSE_UNKNOWN
- Proprieta': UNKNOWN≠FAIL; OD≠G_sem; unifier escluso
- Decisione: S01 lab in GUI; CURRENT intatto; no S02/LOCK; T-PAS non produttivo
- Implementazione: morph_tags, candidate_search, expansion_s01, s01_actions, lab GUI
- Test: tests_s01 + regressioni; GUI_EVIDENCE_S01; 256/256 PASS
- Risultati storici seed: ascolti/lentamente/profonde/ferite — **non** autonomia dimostrata (REV.B)
- Limite: supervisore PARTIAL; superseduto da 033-S01-REVB

## Voce 032-REVC — Chiusura tecnica mirata S00
- Problema: laboratorio false PASS; morphosyntax fake PASS; T-PAS assente nel Must Review; fixture Morph-it delete preventivo; licenza T-PAS ambigua
- Data: 2026-12-11
- Fonti: Prompt 032 REV.C; tpas.fbk.eu/download (CC BY 3.0); tpas.unipv.it/download (CC BY-NC 4.0); Sketch Engine archive (licenza non in zip); Morph-it CC BY-SA 2.0
- Metodi: verify con famiglia esplicita; enum completa piccole; livelli LAYOUT/SCHEMA/MORFO/VALENZA/FORMALE/EDITORIALE; merge annotazioni sicuro
- Software/dati: subset `tpas_s00_frames.json`; fixture morph 8192 B / 52 rows; no ZIP 36 MB obbligatorio
- Proprieta': Accept==prodotto = formale ≠ linguistico; OD nominale ≠ G_sem PASS
- Decisione: `LICENSE_UNKNOWN` su archivio Sketch Engine; nessuna integrazione produttiva non autorizzata; no LOCK/S01
- Implementazione: symbolic_experiment, verify_trace, preflight, morph_fixture, lab GUI, tests_revc
- Test: 29 unit + GUI_EVIDENCE_REVC; CURRENT hash invariato
- Risultati: POS ok; NEG supervisore FAIL 81/81; R00 PARTIAL

## Voce 032-REVB — Consolidamento S00 (supervisor PARTIAL)
- Problema: FIX01–09 su verify/preflight/NEG/PDF/lab/Evergreen/riproducibilita'
- Data: 2026-12-11
- Fonti: MustReview S00; Morph-it CC BY-SA 2.0; Qt PDF; contratti simbolici
- Decisione: correggere radici; famiglia invariata; no LOCK/S01; R00 PARTIAL
- Implementazione: verify_trace path-faithful; preflight max_freq; NEG ERROR; PDF vettoriale; lab parametrico; CONTRATTO v0.5
- Test: tests_s00 + tests_revb (18) + GUI_EVIDENCE_REVB + 1296 CLOSED
- Limiti: non certificato; unifier/morph_map non patchati (aggirati da morph_lock)

## Voce 032-TPAS — Acquisizione sicura T-PAS + valenza S00
- Problema: download T-PAS senza form HTTP non sicuro (`hltdistributor.fbk.eu`)
- Data: 2026-12-11
- Fonti: Sketch Engine SkEma `https://tpas.sketchengine.eu/`; endpoint `tpas.cgi/download_archive?corpname=tpas` (HTTPS+HSTS); FBK page CC BY 3.0; UniPV page CC BY-NC 4.0; paper/user-guide T-PAS
- Metodi: reverse engineering UI tag `skema.tag` → `download_archive`; verifica magic ZIP; estrazione `datbase.json`
- Software/dati: archive SHA256 `030F2BD7B63968A9356E48699A4CD98E2636FC6DFC94EFB5F1730E062F8002F4` (~36.6 MB); subset `data/tpas/tpas_s00_frames.json`
- Proprieta': 1165 verbi in archive; S00 lemmi meritare/desiderare/cercare tutti con pattern OD nominale
- Vantaggi: nessun PII su HTTP; canale riproducibile; runtime snello
- Limiti: licenza archivio Sketch Engine **non dichiarata nel zip** → `LICENSE_UNKNOWN` (REV.C); subset non = ontologia intera; OD ≠ G_sem
- Decisione: subset ricerca in `verify_valence`; non integrazione produttiva non autorizzata; non usare «Invia comunque» su HTTP
- Implementazione: `fetch_tpas_https.py`, `tpas_valence.py`, hook in `verify_trace.py`; report `Evergreen/TPAS_LICENSE_REPORT_REVC.md`
- Test: `symbolic/tests_s00.py`, `symbolic/tests_revc.py`
- Risultati: ENGINE_CONNECTED (ricerca); LICENSE_UNKNOWN; no LOCK

## Voce 032-S00 — Implementazione micro-oracolo simbolico
- Problema: S00 navigabile + contratti simbolici
- Data: 2026-12-11
- Fonti: UD Italian; MDPI 2226-471X/7/4/255 (bare nouns); T-PAS FBK CC BY 3.0 + user-guide UniPV; LexIt L12-1356; GF synopsis (T-PAS acquisito dopo in 032-TPAS)
- Decisione: famiglia V.2s+ADV+ADJ.fp+NOUN.fp; Accept=prodotto; Book Studio SYMBOLIC_PATH
- Implementazione: `Esperimenti/r00_u01_k0_lo/symbolic/`, Evergreen SYMBOLIC_*, AGENTS 23-24
- Test: `symbolic/tests_s00.py`
- Limiti: CANDIDATE; no LOCK; no 100x60
- Risultati: vedi `symbolic/out/RUN_S00_SUMMARY.json`

## Voce 032-PRE — Oracolo simbolico (confronto preliminare, no implementazione)
- Problema: nuova direzione autoriale (simboli geometrici, inizio□ fine○, no all-start globale) vs P3C vigente
- Data: 2026-12-11
- Fonti primarie: Montessori AMI grammatical symbols; Ebbels SHAPE Coding; Bryan Colourful Semantics; Kuhn CNL J14-1005; T-PAS; GF RGL; McDougall et al. 2000 PMID 11218339; Vitale Libro Rosso; Kingdom of Fools; Queneau; Magnetic Poetry IT; Mozzi Oracolo; Wudz Libro risposte letterarie
- Metodi: audit repo (029, Evergreen, Morph-it, GF 3.12, unifier bug); formalizzazione G_nav/G_gram/G_sem
- Software/dati: `FORMULATIONS_EDITORIAL_029.jsonl` (100 candidate; **0** a 4 forme); `unifier.py` mood bypass
- Proprieta': percorso simbolico ≠ POS Montessori; cerchio Montessori=verbo ≠ chiusura proposta
- Vantaggi: sblocca all-start 0; rito chiaro; micro-esperimento Book Studio possibile
- Limiti: "liberta' massima + zero errori" non dimostrabile insieme; 029 non remap; conflitti Evergreen ALL_START/P3C/BOOK_STUDIO_UX
- Decisione: **nessun LOCK / nessun Prompt 032**; documento `Evergreen/SCIENTIFIC_DIALOGUE_SYMBOLIC_ORACLE_20261211.md`; attendere risposte accordo
- Implementazione: nessuna in questa fase
- Test: N/A (solo confronto)
- Risultati: preferenza analitica Alt-1 catalogo Accept chiuso per primo esperimento

Protocollo obbligatorio in AGENTS.md § ricerca scientifica permanente.

## Voce 033-S01-REVC — Completamento S01
- Problema: ranking alfabetico; valenza blacklist; morph matched incoerenti; GUI thread/cancel/preview; retry insufficiente
- Data: 2026-12-11
- Fonti: Morph-it; CoLFIS (LICENSE_GAP, non acquisito produttivo); PAROLE-SIMPLE-CLIPS CC BY-SA (studiato, non acquisito); T-PAS LICENSE_UNKNOWN
- Metodi: scan stratificato; confronto alpha_poly vs familiarity_proxy; evidenza OD positiva; retry budget 40; worker GUI
- Decisione: proxy Morph-it al posto di CoLFIS; PASS valenza solo con lista documentata; Must Review v2
- Risultati: mandi/certo/salutari/occasionali; 256 PASS_MACHINE; CURRENT invariato; R00 PARTIAL

## Voce 034-S02-G1 — Ranking e fonti frequenza IT
- Problema: ranking editoriale non dimostrato migliore; paradigm_breadth vendibile come frequenza corpus; scan a,c,e... incompleto
- Data: 2026-12-11
- Fonti: https://github.com/rspeer/wordfreq (+ NOTICE.md Apache-2.0 code / data CC BY-SA + attribuzioni); Crepaldi-2015 SUBTLEX-IT (NoRaRe/OSF); PAROLE-SIMPLE-CLIPS CC BY-SA 4.0 (CLARIN/CNR); CoLFIS LICENSE_GAP; T-PAS LICENSE_UNKNOWN
- Metodi: confronto alpha_poly vs paradigm_breadth vs editorial_filter sullo stesso pool Morph-it (40 candidati square); scan a-z
- Software/dati: freq_rank.py; ranking_compare_s02.py → S02_RANKING_COMPARE.json; wordfreq NON installato
- Proprieta': lemma_forms_n = ampiezza paradigma Morph-it, NON frequenza corpus; qualita' IA-assistita ≠ certificazione umana
- Vantaggi: ranking confrontabile; iniziale completa; no dipendenza pesante
- Limiti: senza SUBTLEX/wordfreq non c'e' familiarita' parlata reale; overlap strategie alto; esempi deboli tipo meriti davvero nuove occasionali restano possibili
- Decisione: mantenere paradigm_breadth come proxy dichiarato; acquisizione wordfreq/PAROLE differita a mandato dedicato; T-PAS escluso
- Implementazione: stratified_prefixes(26); DOC esplicito; S02_RANKING_COMPARE.json
- Test: tests_gate0_s02.test_stratified_all_letters; tests_s02_adversarial.test_ranking_doc_not_corpus_freq
- Risultati: pool_n=40; overlap_ab tipico ~10/15; only_paradigm diverge (es. racconti/saluti)

## Voce 034-S02 — Motore multifamiglia
- Problema: motore legato strutturalmente a fixture S00
- Data: 2026-12-11
- Fonti: family_contract; morph_tags; verify_trace/verify_morpho; coexistence
- Metodi: contratto family_id+schema+path+ruoli+locks+valence_frame; famiglie S0 path A e S02 ADV+VFUT+ADJ+N path B; libro misto
- Decisione: schema ignoto=UNKNOWN/BLOCKED; simbolo ≠ POS globale; valenza sul frame; no S03/LOCK
- Test: tests_gate0_s02; tests_s02_adversarial; tests_gui_cancel
- Risultati: 2 famiglie dimostrate; contaminazione rilevata; CURRENT invariato
