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

## Voce 035-PIPELINE-GUI — Studio UX e mandato (pre-GO)
- Problema: GUI Research Studio caotica; pipeline frasi→alias→spezza→mix→qualita'→libro; tema verde scuro+beige
- Data: 2026-12-11
- Fonti: Jacarenda forest/cream; Zuse Desktop DESIGN.md; Noust motion; ResearchHQ/Runs View; Piani/15_GUI_portable.md; Evergreen SYMBOLIC_PATH + S02
- Metodi: sintesi esigenze autore + omissis tecnici; 6 stazioni; token colore; criteri U1–U12
- Software/dati: nessuno nuovo; QFluentWidgets non adottato
- Decisione: bozza mandato 035 per GO GPT; implementazione vietata finche' GO; poi Piani/03_Tecnica/16_PIPELINE_GUI.md
- Implementazione: nessuna UI in questo ciclo
- Test: N/A (documentale)
- Risultati: `Evergreen/MANDATO_035_PIPELINE_GUI.md`

## Voce 035-GUI-ICONS-BL — Lucide + Morph-it italiano + blacklist-only
- Problema: emoji in UI; Morph-it e' tutto italiano?; whitelist confusa; rumore in Mix
- Data: 2026-12-11
- Fonti: Lucide ISC (lucide-static 0.469.0); Morph-it 0.4.8 sqlite; KDP N/A
- Metodi: audit distinct forms (405399): NPR 2848, punct/emoticon, digits, prestiti EN; seed blacklist categorie; Spezza skip + Mix conflict gate
- Decisione: solo blacklist; icone Lucide monochrome; sidebar gruppi; Morph-it = morfologia IT non dizionario libro-puro
- Implementazione: studio/qml/icons/*; vocab_blacklist.py; VocabularyPage sidebar; IconButton ColorOverlay
- Test: test_vocab_blacklist_ui; grab_gui_ux_followup; completion_gate_035 20/20
- Risultati: BL seed 204 rumore; conflitto Mix se forma BL passa

## Voce 035-GUI-UX-KDP — Formato tipografico Amazon KDP
- Problema: sezione tipografo Mix senza controlli ridondanti; solo dimensioni/margini che KDP pretende
- Data: 2026-12-11
- Fonti: https://kdp.amazon.com/help/topic/GVBQ3CMEQW3W2VL6 ; https://kdp.amazon.com/help/topic/G201857950
- Metodi: preset trim paperback (5x8 … 8.5x11); gutter per page-count; outside 0.25" no-bleed; menu a tendina unico
- Software/dati: `studio/services/kdp_layout.py`; MixPage ComboBox; no editor margini libero
- Proprieta': min 24 pagine paperback (warning soft sotto 24 in studio); gutter 0.375–0.875"
- Decisione: un solo dropdown KDP + hint margini/budget; slider/spin rimanenti = densita'/pagine/lessico
- Implementazione: `kdp_layout` + bridge `kdpPresets`/`setKdpPreset`; UI Mix semplificata
- Test: `test_gui_ux_followup.TestGuiUxFollowup.test_kdp_presets_and_budget`
- Risultati: preset e gutter allineati a tabella KDP ufficiale

## Voce 035-MIX-SLIDER-LATENCY — Cursori Mix istantanei
- Problema: scorrimento cursori Mix lento/a scatti
- Data: 2026-12-11
- Fonti: Qt Slider `live`/debounce (doc.qt.io); pattern preview-commit PixelForge/editori
- Cause certe (codice): ogni `onMoved` → `update_mix` + `save_project` (~1MB) + doppia `preview_feasibility` + `_emit_json`/`dataChanged` → refresh Vocab/Alias/Lib/Spezza/Libro
- Metodi: `persist=False` overlay RAM; `previewMix` senza notify; commit su `onReleased` + Timer 120ms
- Software/dati: `mix_service.update_mix(persist=)`; bridge `previewMix`; CompactMixControl `userCommitted`
- Decisione: anteprima live senza disco; salvataggio solo al rilascio/debounce
- Test: `studio.tests.test_mix_slider_latency` (4/4); e2e split/mix OK
- Risultati: project reale 1MB preview avg 9.08ms vs commit 49.09ms (~5.4x); burst synth speedup 6.7x

## Voce 036-MIX-CAPACITY — Audit subagente matematica
- Problema: fattibilita' 100x60 A5
- Data: 2026-12-11
- Fonti: mix_engine/mix_service; contratto pipeline sez. Mix; audit subagente
- EVIDENZA: DENSITY_MAX=8; max_occ era hardcoded 1; pool ~33 forme; bound cap1=6000, cap5=1200
- Decisione: separare words_per_page tipografico da density motore; max_occ configurabile; non fingere 100x60
- Implementazione: mix_service/mix_engine/MixPage; test_036_mix_density_align
- Risultati: typo_forms_min_cap esposto; typo_feasible_pool=false con patrimonio attuale

## Voce 036-G1-CLASSIFY — Inventario + classificazione strutturale
- Problema: stati AMMESSA/CONTESTUALE/DA_VALUTARE/ESCLUSA
- Fonti: Morph-it 048 (405399 forme); vocab_blacklist; audit subagente linguistica
- Decisione: regole strutturali solo; italian_word -> DA_VALUTARE (mai AMMESSA auto)
- Implementazione: editorial_classify.py; campione 5000: ESCLUSA 195, CONTESTUALE 2808, DA_VALUTARE 1997, AMMESSA 0

## Voce 036-REVA-FASTTEXT-LID — Identificazione lingua (studio)
- Problema: screening IT v1 con pochi hint; falsi `language_uncertain` su italiano senza accenti
- Data: 2026-12-11
- Fonti: [fastText language identification](https://fasttext.cc/docs/en/language-identification.html); HuggingFace mirror ~938 kB
- Metodi: confronto euristica leggera (REV.A) vs lid.176.ftz vs lid.176.bin (126 MB)
- Software/dati: **nessun modello in repo**; path opzionale futuro `studio/models/langdetect/lid.176.ftz`
- Proprieta': lid.176.ftz ~917 kB, 176 lingue, UTF-8, CC BY-SA 3.0; richiede binding Python fasttext wheel portable
- Vantaggi fastText: alta precisione su brevi stringhe multilingua
- Limiti: CC BY-SA su modello redistribuito; binario non neurale nel runtime attuale 036
- Decisione: **non scaricare** in REV.A; migliorare euristica + registrar requisiti; LID opzionale fase successiva con mandato
- Implementazione: `phrase_screening_reva_v2`; voce collegata `RIGHTS_SCREENING_REVA.md`
- Test: `test_036_reva_screening` controesempi GPT

## Voce 036-REVA-RIGHTS — Quarantena diritti + identity freeze
- Problema: ADMISSIBLE importato senza verifica edizione/traduttore su Tagore/Castellani
- Data: 2026-12-11
- Fonti: `rights_gate.py` D01; `MANDATO_036_REVA_ADDENDUM.md` punti 4–5
- Metodi: `rights_screening.evaluate_phrase_rights`; fail-closed su fonti sensibili
- Decisione: `RIGHTS_UNVERIFIED` + quarantena meccanica; identity `IDENTITY_UNREVIEWED` esclusa da Spezza senza purge
- Implementazione: rights_screening.py, identity_pool.py, split_service skip contatore
- Test: test_036_reva_screening

## Voce 036-REVA-ALLOCATOR — Layout bilanciato con cap globale
- Problema: distinct_combos (itertools) violava max_occ; DENSITY_MAX=8 artificiale
- Data: 2026-12-11
- Fonti: fixture GPT 100x60; BIBD / sliding blocks (Springer SMA 2026; OR-Tools CP docs autorizzati condizionatamente)
- Metodo: sliding window groups + greedy min-count; verificatore indipendente layout_verifier
- Software: puro Python (OR-Tools non necessario al ciclo 1)
- Decisione: FEASIBLE matematico 100x60 astratto; linguistico ancora UNKNOWN
- Test: test_036_reva_allocator.py PASS; scale_ladder_reva.json

## Voce 037-CHIARIMENTO-DENSITA-METODO — Target 100x300 + metodo fase-per-fase
- Problema: Evergreen ancora ancorati a ~60 (stima prudente GPT embrionale); rischio implementazione al buio
- Data: 2026-12-11
- Fonti: decisione autoriale in chat; `Piani/05_Schede_Cascata_Libro/`; LMP_SOURCES; AGENTS
- Metodi: chiarimento vincolante densità; protocollo studio→decisione→codice; obbligo subagenti
- Software/dati: aggiornati PRODUCT_TARGET_BOOK_SCALE v1.1, METODOLOGIA_FASE_PER_FASE, CHIARIMENTO_*, contratti, CURRENT_STATUS, AGENTS 11c/20o
- Proprieta': d~300 forme distinte/pagina; non greenfield; GUI osservabile
- Decisione: target attivo >=100 x ~300; 60 = storico/intermedio; metodologia obbligatoria
- Implementazione: solo documentazione Evergreen/Piani/AGENTS in questo passo (nessun LOCK)
- Test: N/A (documentale); prossimo: fase setaccio con checklist metodologia
- Limiti: 100x300 non ancora dimostrato linguisticamente; bound D>=1200 a r=25

## Voce 037b-STOP-DECISIONALE-CHECKLIST — Agent mode + avanzamento fasi
- Problema: rischio decisioni unilaterali in Agent mode; mancanza checklist fasi vive
- Data: 2026-12-11
- Fonti: richiesta autoriale; METODOLOGIA; AGENTS
- Metodi: STOP decisionale obbligatorio (opzioni A/B + studio online + attesa); checklist avanzamento 0–8
- Decisione: AGENTS 11d; `11_CHECKLIST_AVANZAMENTO.md`; fase 0 FATTO, fase 1 TODO
- Implementazione: doc only; nessun LOCK
- Limiti: efficacia dipende dal rispetto in ogni task

## Voce 038-SETACCIO-FASE1 — Pacchetto completo setaccio
- Problema: setaccio blacklist sottile; frequenza e registro non agganciati; no rimandi
- Data: 2026-12-12
- Fonti: Morph-it docs; filtri tag NPR/ABL/PON/SYM/SENT/SMI; wordfreq 3.1.1; decisione autore GO
- Metodi: classify v2; bulk exclusion_registry; zipf soft preference; GUI stato+comune
- Software: editorial_classify.py; vocab_frequency.py; exclusion_registry.add_exclusions_bulk; wordfreq installato
- Proprieta': ESCLUSA/CONTESTUALE/DA_VALUTARE; hard_exclude frequenza=false; temi rimangono fase Qualita'
- Decisione: pacchetto completo ora; test 6 PASS
- Test: studio/tests/test_setaccio_fase1.py; campione 800 counts
- Limiti: Mix non ancora consuma zipf come ranking (fase 4); AMMESSA ancora solo manuale/policy

## Voce 039-PORTE-FASE2 — Nucleo porte LMP
- Problema: 173 campi senza mappa domanda→uso→stazione; rischio UI schede al buio
- Data: 2026-12-12
- Fonti: LMP_FIELDS.json; morph_map.py; dialogo selettivo 2026-12-11; HPSG/PNG agreement; OntoLex-Morph
- Metodi: classificazione porte (OBSERVABLE/PARTIAL/WHEN_VALIDATED/SOFT/POLICY/BOOK_MATH); JSON core; GUI tab
- Software: LMP_DOORS_CORE.json; lmp_doors.py; VocabDoorsPanel.qml; bridge listLmpDoors
- Proprieta': 173 porte mappate; ~38 Mix day-1; soft ≠ esclusione; temi=Qualita'
- Decisione: mappa obbligatoria prima delle schede-per-forma (fase 3)
- Test: test_lmp_doors_fase2.py 5 PASS
- Limiti: mappa ≠ profili VALIDATED; sintassi/semantica dure richiedono fonti G2

## Voce 040-PROFILO-FASE3-LITE — Schede Morph OBSERVED
- Problema: porte mappate ma non ancora sulle schede forma in GUI
- Data: 2026-12-12
- Fonti: morph_map (lab + studio); LMP_DOORS_CORE OBSERVABLE
- Metodi: profile_from_tags; attach lmp_doors su vocab card; GUI dettaglio
- Software: studio/services/morph_map.py; lmp_profile_card.py; VocabListPanel
- Decisione: lite day-1 senza inventare sintassi; 173 completi = lavoro residuo fase 3
- Test: test_lmp_profile_fase3.py 3 PASS (suite 14 PASS con 038/039)
- Limiti: non copre alias né tutti i field_id UNKNOWN

## Voce 041-SETACCIO-BOTTONE-ORACOLO — Bottone regole INT+trattini
- Problema: setaccio strutturale senza azione GUI utile; trattini/INT restavano DA_VALUTARE
- Data: 2026-12-12
- Fonti: decisione autore libro-oracolo; Morph INT; CoLFIS/Crusca ideofoni (riferimento); piano bottone
- Metodi: run_sieve_pack = seed + INT + hyphen; classify v3; PrimaryButton + report
- Software: vocab_sieve.py; editorial_classify v3; bridge.runVocabSieve; VocabularyPage
- Proprieta': policy vocab_sieve_oracolo_v1; no auto-AMMESSA; Zipf soft; reversibile
- Decisione: trattini esclusi (buonsenso prodotto); INT esclusi
- Test: test_vocab_sieve.py 6 PASS (+ setaccio fase1)
- Limiti: non giudica temi; whitelist stampabile ancora 0

## Voce 042-RASTRELLO-MANIFESTO — Manifesto + checkbox filtri
- Problema: rastrello doveva obbedire alla filosofia; filtri spuntabili solo con motore reale
- Data: 2026-12-12
- Fonti: EDITORIAL_POLICY; CONTRATTO_PIPELINE §01; feature-flag/rule-registry pattern (flagd/realm)
- Metodi: RASTRELLO_FILTERS.json; run_rastrello(enabled_ids); GUI tab Rastrello; documented_only grigi
- Software: rastrello_service.py; VocabRastrelloPanel.qml; bridge list/save/run
- Decisione: invarianti locked; day-1 Morph/categorie; temi/slogan = documented_only
- Test: test_rastrello.py 5 PASS (suite 17 con sieve/setaccio)
- Limiti: niente motore semantico slogan ancora

## Voce 043-RASTRELLO-CASCADE — Black comanda viste e uso
- Problema: blacklist solo parziale (Spezza/Mix); Libreria/viste default non allineate
- Data: 2026-12-12
- Fonti locali: decisione autore; CONTRATTO_PIPELINE §3; RASTRELLO_CASCADE_CONTRACT
- Fonti rete (confronto): Open edX soft-delete/hide reversibile (wiki OEP discussions);
  Watchers.io hide/unhide + audit; Tawasol hide/show/block queue; ModeratorFactory
  allow/review/hide/quarantine + revertLatest (tornevall). Sintesi: soft-hide + restore,
  non hard-delete; eccezioni puntuali (passport) = allowlist sulla frase.
- Alternative confrontate: (A) delete fisico — scartata; (B) solo flag Spezza — insufficiente;
  (C) hide default tutte stazioni + registro — scelta autore / allineata a soft-moderation
- Metodi: contratto; white=non-black; hide; passport; Alias DERIVATA; resume su restore forma
- Decisione: fase 3 dopo chiusura cascata; no delete fisico
- Implementazione: rastrello_cascade.py; preview+conferma; Libreria/Alias; Vocab restanti
- Test: test_rastrello_cascade (incl. resume) + test_rastrello
- Limiti: collaudo GUI autore ancora dovuto (§24); UI registro di massa da arricchire

## Voce 044-RASTRELLO-ALBERO-V2 — Albero filtri + ricerca + lettere
- Problema: lista piatta insufficiente; lettore oracolo serve setaccio morfologico/registro folto e trovabile
- Data: 2026-12-12
- Fonti locali: decisione autore (default oscenità/imperfetto/imperativo/vezz-disp; tempi P/P/F);
  RASTRELLO_FILTERS.json v2; Morph-it tag; LDNOOBW IT CC-BY-4.0
- Fonti rete (confronto): faceted filter trees (e-commerce/cataloghi); typeahead suggest
  (Elasticsearch completion / Select2); A–Z index (dizionari/enciclopedie online);
  soft-moderation hide (già voce 043). Sintesi: albero + ricerca + lettera, non flat checkbox.
- Alternative: (A) lista piatta — scartata; (B) solo categorie POS ban totali — rifiutata autore;
  (C) albero foglie Morph + documented_only temi — scelta
- Metodi: tree_path; rastrello_tree; search/suggestions/letters; motori obscenity/evaluative/impr≠impf
- Software: RASTRELLO_FILTERS.json; rastrello_tree.py; rastrello_morph; VocabRastrelloPanel;
  RastrelloTreeNode; bridge.listRastrelloFilters(query, letter)
- Proprieta': default ON oscenità+vezz/disp+imperativo+imperfetto; gerundio/cong/cond OFF;
  presente/passato/futuro solo informativi (non esclusione)
- Decisione: manifesto v2; niente ban “tutti i verbi/aggettivi”
- Test: test_rastrello_tree_v2 + test_rastrello (9 PASS insieme)
- Limiti: collaudo GUI autore (§24); filtri documentati senza motore restano grigi

## Voce 045-SCHEDE-LMP-FASE3 — Scheda full + tab GUI
- Problema: porte mappate (fase 2) ma scheda-per-forma incompleta / senza tab dedicata
- Data: 2026-12-12
- Fonti locali: LMP_DOORS_CORE; morph_map; piano 03_Schede; collaudo GUI cascata OK autore
- Fonti rete (confronto): LexO (CNR) lexical entry + senses/forms; VocBench concept/term sheets;
  OntoLex-Lemon / OntoLex-Morph trait attachment. Sintesi: una scheda, porte leggibili,
  OBSERVED vs UNKNOWN espliciti (no LLM).
- Alternative: (A) solo hover lite Morph — insufficiente §24; (B) inventare sintassi day-1 — vietato;
  (C) scheda full doors core + UNKNOWN onesto + tab Schede LMP — scelta
- Metodi: profile_from_tags su classi ANAGRAFE/DOOR_*; profile_form da Morph-it; VocabProfilesPanel
- Software: lmp_profile_card.py; VocabProfilesPanel.qml; VocabularyPage tab; bridge.profileLmpForm
- Proprieta': Morph OBSERVED; syntax.argument_slots UNKNOWN; alias stessa grafia via form lookup
- Decisione: fase 3 chiusa codice+test; Mix porte = fase 4; VALIDATED 173 = G2–G4
- Test: test_lmp_profile_fase3 4 PASS
- Limiti: non giudica temi; non ancora rete Spezza/Mix

## Voce 060-QUALITA-CODA-E-LADDER-DENSITA
- Problema: fase 5+6 roadmap — coda Qualità (temi/senso meccanici) + prova densità verso 100×~300
- Data: 2026-12-12
- Fonti: scheda 06 testa/coda; CONTRATTO_PIPELINE §06; PRODUCT_TARGET_BOOK_SCALE v1.1; soft zipf (wordfreq); HPSG-lite compose_path già in Studio
- Alternative: (A) LLM giudice — vietato AGENTS; (B) solo macchina morph già in quality_service — insufficiente (anti-pattern 06); (C) coda meccanica BL+path+densità+soft + umano S0–S3 — scelta
- Impl: `quality_coda_audit` → `run_quality`; GUI Qualità; `product_density_ladder` in report coda
- Empirico: snap 20261211 path 2/2; leak `custodisci` (snapshot stale); densità max/set=8 gap=292; ladder max FEASIBLE **8×2**; pool Spezza V11/A5/J10/N7; `demonstrated_100x300=false`
- Test: test_quality_coda_fase5 6 PASS; test_density_ladder_fase6 3 PASS
- Decisione: fase 5–6 **FATTO***; ostacolo certo = patrimonio Spezza; fase 7 = ampliare pool usabile (non inventare)

## Voce 059-PATH-UNIFY-FASE4
- Problema: ripresa checklist — chiudere B-lite fase 4 (match percorso ≠ solo etichetta ruolo)
- Data: 2026-12-12
- Fonti: addendum 13 strati 0–3; cascata 05; HPSG-lite unification (Carpenter/Pollard; obblighi residui)
- Alternative: (A) GF PGF ora — opzionale/costoso; (B) solo verify_trace lab — già parallelo; (C) compose_path Studio + gate campione — scelta
- Impl: `lmp_unifier.compose_path`; `mix_feasibility.path_unification_gate`; FeasibilityPanel «Percorso LMP»
- Test: test_lmp_path_fase4 3 PASS (+ valence/unifier)
- Decisione: fase 4 **FATTO***; GF rimandato; prossimo = fase 5 Qualità o 6 prova densità (chiedere autore se biforca)

## Voce 058-LETTERE-NPR-STRUCTURAL
- Problema: consonanti/lettere singole ancora in elenco; esclusione strutturale «a mano»
- Data: 2026-12-12
- EVIDENZA: `forms_for_category("proper_names")` = **0** (classify senza tag → NPR mai riconosciuti; 2711/2845 NPR fuori BL); scan Morph con `LIMIT` tagliava categorie; lettere NPR `B/C/F/G/S/V/X` visibili in allowed
- Fonti confronto: filtri Morph-it wordlists (drop NPR; forme len≥2); contratto pipeline (rumore strutturale)
- Fix: classify con tag; NPR da SQL+tag; scan Morph completo; lettere isolate non in {a,e,i,o,è,é} → symbols
- Apply: +2704 proper_names, +7 symbols lettere; allowed singles solo funzionali; Mario nascosto
- Test: test_vocab_structural_categories
- Decisione: bug di radice nel setaccio strutturale, non «mancava un click manuale»

## Voce 057-TRONCHI-ESCO-VALENZA
- Problema: tronchi ancora in lista; tipologie -esco/-issima; valenza T-PAS sul pool
- Data: 2026-12-12
- Fonti: Treccani troncamento/apocope; Morph-it VER consonant≈apocopi; T-PAS UniPV/FBK typed argument structures
- EVIDENZA: motore vecchio missava orfani (*consumeron* senza *consumerono*); falsi *film*↔*films*; id filtro = `morph_truncated`
- Fix trunc: VER tutte le forme a consonante; NOUN/ADJ estensione solo vocali/no|ne; DET/ADV/ADJ lemma=forma + sonorante se completa in Morph
- Tipologia -esco: aggettivi di relazione (da nome/cognome/luogo: andreottesco); gradi -eschissima via esco+sup
- Valenza: `lmp_valence` apre `needs_object` se T-PAS object_mode=required; NOUN chiude; gate Mix + chip Spezza + FeasibilityPanel
- Misura: trunc≈46069; consumeron/presenton BL; andreottesch* n=0 allowed; film allowed; test 20 PASS correlati
- Decisione: schema RASTRELLO 2.5.3; fase 4 strato 3 chiuso codice+test; GUI Elenco ok su mangiare/consumeron

## Voce 056-RASTRELLO-MIRROR-E-FASE4
- Problema: Schede mostravano *cercar*/*cercan* nonostante morph_truncate; fase 4 dopo collaudo OK
- Data: 2026-12-12
- EVIDENZA: 30660 ACTIVE morph_truncate non in vocabulary.blacklist; list_cards leggeva solo blacklist; reload project.clear() nei filtri strutturali poteva cancellare mirror in RAM
- Fix: `sync_blacklist_from_registry`; list/stats/Spezza/Mix usano `active_form_keys`; apply_category(project, persist=False)
- Misura: sync +30660; query cercare allowed senza cercar/cercan; cercare sì
- Fase 4 (KEEP attach, studio locale+addendum 13): `lmp_doors_morph` + `lmp_unifier` Studio; pool Mix con token_fits_role
- Autore: collaudo Schede OK; tronchi = sbavatura; Procedi
- Test: test_exclusion_mirror + test_lmp_attach_fase4 + test_lmp_unifier_fase4

## Voce 055-AGENTS-STOP-FASE4
- Problema: fase 4 aperta/patchata senza rispettare AGENTS 11c–11d–11f
- Data: 2026-12-12
- EVIDENZA: `lmp_attach` + filtro Mix + chip Spezza in git; collaudo Schede autore ancora aperto; nessun ledger pre-patch unifier
- Decisione: **STOP_DECISIONALE** (poi sbloccato da autore 056: KEEP + Procedi + collaudo OK)
- Limiti: codice provvisorio resta nel tree finche' l'autore non dice tenere/ritoccare/ritirare

## Voce 054-UD-AUX-NOUN-ALLO-EXHAUST
- Problema: goal — tappare buchi restanti con fonti degne o dichiarare esausti
- Data: 2026-12-12
- Fonti cablate: UD ISDT aux (508 lemmi→avere/essere); UD noun frames (4610); Morph varianti allomorfi; AUX: morph_map
- Onesta negativa: infinitive_complement False se T-PAS senza "inf"; allomorph False se Morph senza varianti; agreement N/A se underspec
- EXHAUSTED (voce 048): order_constraints; modifier_slots ADJ (LexIt web-only)
- Misura: cane/cercare/andare/essere/mangiare UNKNOWN=1 (solo order+nota exhausted); blu UNKNOWN=2 (order+modifier, note exhausted)
- Test: 15 PASS (ud_aux_noun + flex + fase3 + enrich)
- Decisione: goal chiuso per criterio B sui residui + A su porte cablate; fase 4 ancora dopo collaudo GUI

## Voce 053-FLEX-MORPHUD-SEVERI
- Problema: AGENTS — niente soluzioni superficiali; tappo concreto
- Data: 2026-12-12
- Autocritica: ritirato proxy `unimorph_forms_n` su inflection_class
- Fonti: Flex It MIT (71954); morph-it-ud CC-BY-SA TSV only (482324); NO ISDT NC
- Impl: lmp_load_flex_ud.py; lmp_enrich_lexextra.py; test_lmp_flex_morphud
- Misura: cane UNKNOWN≤3; inflection_class=e_i; blu invariance morphud
- Test: 11 PASS (flex+fase3+enrich)

## Voce 052-VETRINA-FONTI-PRIMA
- Problema: ordine corretto = riempire caselle con fonti reali prima del cablaggio Mix
- Data: 2026-12-12
- Decisione autore: enrich/fonti → poi fase 4
- Fix: semantic_traits; UniMorph lemma+NFIN; paradigma proxy; T-PAS prep/ruoli; DEFERRED promuovibile; riflessivo Morph
- Misura: cercare UNKNOWN ~21→~8 (poi ~6 con riflessivo/clitici)
- Artefatto: 15_ADDENDUM_FONTI_PER_OGNI_BUCO.md
- Next: morph-it-ud, Flex It (STOP conferma coda)

## Voce 051-AUDIT-UNKNOWN-WIRING-MIX
- Problema: UNKNOWN inaccettabili; dubbio se porte = oggetti di match
- Data: 2026-12-12
- Metodi: subagenti explore + grep Mix/Spezza + profile_form cane/cercare/mangiare
- EVIDENZA: G2 riempie scheda in parte; Mix/Spezza **zero** import LMP; unifier lab non cablato
- UNKNOWN cane = 9 onesti (+ semantic_traits gate); T-PAS VALIDATED in scheda ma inutilizzato da Mix
- Decisione: addendum 14; STOP autore fase 4 vs fix enrich
- Artefatto: Piani/05…/14_ADDENDUM_AUDIT_UNKNOWN_E_WIRING.md

## Voce 050-FORME-TRONCHE-RASTRELLO
- Problema: forme «non finite» tipo *abbondan* nel lessico; non usarle nel libro
- Data: 2026-12-12
- Fonti: Treccani (troncamento/apocope); Morph-it PDF (truncated verbs *portar*); evidenza locale `abbondan` = VER:ind+pres+3+p stesso tag di *abbondano*
- Metodo: candidato se forma finisce senza vocale (≥4 lettere) ed esiste forma+vocale a/e/i/o/u con **stesso lemma**
- Decisione: filtro `morph_truncated` default ON (Rumore → Troncamenti); schema 2.5.1; auto-ON default nuovi
- Implementazione: `rastrello_morph.forms_truncated`; RASTRELLO_FILTERS; prefs seen_filters
- Test: test_rastrello_tree_v2 (+ suite) 12 PASS; ~40k candidati; film/sport esclusi
- Limiti: non cattura tronchi multi-lettera senza +vocale (es. gran↔grande); apostrofi già fuori

## Voce 049-UNKNOWN-POLISH + OPZIONE B
- Problema: moltitudine UNKNOWN spurii in schede; priorità autore prima del cablaggio Mix
- Data: 2026-12-12
- Fonti: audit `cane`; Morph-it; UniMorph; T-PAS; addendum B (GF/ACE/OpenCCG)
- EVIDENZA: UNKNOWN = anagrafe vuota + porte verbali su nomi + DEFERRED contati male + enrich incompleto
- Decisione: `lmp_sheet_polish` (N/A, DEFERRED, anagrafe) + `lmp_enrich_derive`; B-lite documentata in addendum 13; fase 4 dopo 3c
- Implementazione: polish/enrich/morph_map ADJ; GUI contatori; checklist cita 13
- Test: test_lmp_profile_fase3 + test_lmp_enrich_g2 **8 PASS**; cane UNKNOWN ~53→9
- Limiti: 9 gap cane restano onesti (paradigma, agreement, …) senza inventare

## Voce 047-G2-ACQUIRE-INTEGRATE — Acquisizione + indice + scheda
- Problema: autore vuole tutte le fonti per rete libro (uso interno, non rivendita lessici)
- Data: 2026-12-12
- Mandato: AUTHOR_USE_MANDATE_20261212.md
- Fonti acquisite: OMW MWN+IWN; UniMorph ita; Kaikki it-extract; T-PAS zip locale (1165 verbi)
- Metodi: SQLite `lmp_sources.sqlite`; enrich_snapshot → VALIDATED_SOURCE + provenance
- Software: lmp_build_index.py; lmp_enrich.py; VocabProfilesPanel contatori fonti
- Decisione: integrare dump scaricabili subito; FBK form / CompL-it / LexIt = gap documentati
- Test: test_lmp_enrich_g2 3 PASS (+ fase3)
- Limiti: LexIt no dump; CompL-it 404; T-PAS archivio LICENSE_UNKNOWN etichettato; UD non ancora

## Voce 046-FONTI-OLTRE-MORPH — Cosa può riempire gli UNKNOWN
- Problema: Morph-it non sa sintassi/semantica/valenza; si può prendere altrove?
- Data: 2026-12-12 (studio online + LMP_SOURCES + ledger TPAS/S01)
- Fonti rete: UniMorph schema; morph-it-ud (GitHub); UD IT feats; T-PAS (tpas.unipv.it / FBK);
  LexIt (lexit.fileli.unipi.it, solo web); MultiWordNet CC BY 3.0 (OMW); ItalWordNet RDF ODC-BY
  + IWN-OMW CC BY-SA 4.0; CompL-it CC BY-NC-SA; Wiktextract/Wikizionario; wordfreq già soft
- EVIDENZA: sì, esistono risorse professionali per quasi ogni porta dura; LIMITE = licenza + export
- Mappa utile:
  - morfologia fine / allineamento UD → UniMorph + morph-it-ud (oltre Morph grezzo)
  - slot/valenza verbi → T-PAS (oro linguistico) ma NC o LICENSE_UNKNOWN finché non acquisito FBK BY
  - slot distribuzionali → LexIt (affidabile scientificamente; niente dump pipeline chiaro)
  - sensi/relazioni → MultiWordNet / ItalWordNet RDF / IWN-OMW (candidati prodotto se licenza OK)
  - definizioni/forme → Wikizionario (CC BY-SA; qualità variabile)
  - preferenze corpus → UD (spesso NC-SA) / LexIt; non inventare
- Alternative: (A) inventare UNKNOWN — vietato; (B) T-PAS subito in produttivo — bloccato licenza;
  (C) prima strato CC-compatibile (WordNet IT + Wikizionario + UniMorph), T-PAS in lab — proposta
- Decisione: **STOP autore** su quale pacchetto acquisire per G2 (vedi chat)
- Implementazione: nessuna in questa voce (solo ricerca)
- Limiti: LexIt non è dump; CompL-it/T-PAS NC non in libro commerciale senza autorizzazione

## Voce 048-ORDER-MODSLOTS-EXHAUST — Porte dure order + modifier_slots ADJ
- Problema: dopo wiring, restano UNKNOWN `syntax.order_constraints` e `syntax.modifier_slots` su ADJ (es. blu)
- Data: 2026-12-12
- Ambito ricerca: academic + GitHub + CLARIN/ILC + HuggingFace + Zenodo + ACL + UD licenses
- Gia' esausti (premesse task): Flex It, Morph-it-UD, UD ISDT aux+noun frames, T-PAS Sketch, Morph-it tags, Vallex-style, UD ISDT
- EVIDENZA chiave: LexIt (Lenci et al. LREC 2012 / L12-1356) ha profili SCF anche per **aggettivi**, con slot `pred` e posizione testa nominale pre/post rispetto all'ADJ — scientificamente adatto a **entrambe** le porte; accesso solo **web interface**, zero dump bulk (paper: "freely available through a web interface"; endpoint storico/attuale senza export scaricabile)
- Near-miss GF RGL `prefA` in `LexiconIta.gf` (LGPL/BSD): lemma→anteposto per ~10 lemmi campione RGL; **non** blu; non lessico di copertura
- Near-miss UD free-license (MarkIT CC BY 4.0; PUD/TWITTIRO/Valico BY-SA): si possono contare amod ante/post, ma **non** e' un lessico lemma→vincoli; estrazione fai-da-te = proxy; blu quasi assente (MarkIT n=1)
- FAIL CombiNet (amsacta 6506): CC BY-NC 4.0 + MWE validate, non order/slots ADJ
- FAIL DICI-A (dici-a.it / dictionary.dici-a.it): collocazioni L2, solo sito, nessun dump
- FAIL CompL-it (GitHub klab-ilc-cnr): morph+sense OntoLex; README dichiara assenza layer sintattico; NC
- FAIL BLiMP-IT (HF NeTSlab, CC BY-SA 4.0): minimal pairs, nessun fenomeno adjective order
- FAIL Wiktionary/Kaikki: nessuna categoria `Italian prenominal adjectives`; blu senza note di posizione strutturate
- FAIL ItalianFrameNet Tonelli (dhfbk): frasi gold FrameNet, non indice lemma→ordine
- FAIL deriving-italian-adjectives: cluster semantici, non posizione
- FAIL PAROLE-SIMPLE-CLIPS: sintassi teoricamente pertinente; accesso/licenza non dump libero pipeline
- FAIL T-PAS: solo verbi
- Verdetto: **EXHAUSTED** — nessuna nuova fonte FREE + lemma-indicizzata + scaricabile a qualita' VALIDATED_SOURCE per le due porte
- Decisione: non inventare regole; tenere UNKNOWN / note `sources_exhausted_*`; LexIt resta gap documentato (contatto autori / autorizzazione export)

## Voce 061-LIBRARY-CURATED — Wipe Bilara + corpus ispirativo
- Problema: Libreria piena di frammenti Bilara inutili per Alias; serve tono vita/rapporti/psiche/esistenze
- Data: 2026-12-12
- Fonti: Tagore Taglialatela 1918 (ITALIAN_LIBRARY); Castellani Tao capitoli OCR; Leonardo Wikisource Aforismi PD; Oracolo author_owned
- Metodo: clear phrases/aliases/tokens (vocab intatto); extract+screen curated; catalogo senza Bilara/fixture; vista nasconde non-AMMESSA_MECCANICA
- Decisione autore: (1) svuota tutto (2) tutti i pilastri (3) togli Bilara (4) mostra principalmente ammesse; aforismi/psicologia si
- GAP: Gibran IT PD non acquisito — non inventare traduzione; tono coperto da oracolo_riflessioni
- Implementazione: `library_curation.py`, `studio/data/sources/curated/`, `catalog.json`, screening np/bilara, `list_phrases_view`, `LibraryPage.qml`
- Test: `test_library_curation_fase7` 5 PASS; progetto 877 frasi tutte AMMESSA_MECCANICA; Bilara=0
- Limite: Spezza/Mix da rifare (token azzerati); molte frasi ancora nascoste da blacklist rastrello (corretto)

## Voce 062-LIBRARY-SEAL-STUDY — Ingest, vista, alias, avverbi
- Problema: frasi spezzate/OCR in Libreria; vista non sigillata; ADV/lock insufficienti per 100x300; alias non auto-scrivibili dall'autore
- Data: 2026-12-12
- EVIDENZA locale: 877 frasi (Tagore313+Laozi393+Leonardo131+Oracolo40). NON scaricate migliaia di frasi psicologiche. OCR in sorgente ITALIAN_LIBRARY gia' rotto (`ri spose`, `1' albero`, `so spiro`). 64 coppie spezzate rilevate. Hide: 679 blacklist + 0 screen. Lock famiglia B VERB=3, A VERB=11, ADV unique=44.
- Fonti rete: CLiC-it 2024 sentence splitting IT romanzi XIX (spaCy Sentencizer, Stanza, UDPipe, sentencesplit); Tint FBK tok/sent; Morph-it ADV; CompL-it ADV 3222 ma CC BY-NC-SA; NooJ paraphrase SVC IT; TextHumaniser rule-based offline (EN-centric); Wikisource Pepoli Sampieri sentenze; Leopardi Zibaldone PD ma POLICY REJECTED Pensieri di Leopardi
- Alternative ingest: (A) regex OCR+merge incompleti — veloce, sufficiente Tagore OCR; (B) spaCy Sentencizer IT — standard, debole su aforismi senza punto; (C) Stanza neural — migliore letterario, piu' pesante PC
- Alternative alias (no LLM runtime): (A) preparazione offline esterna poi import JSONL; (B) NooJ trasformazionale IT; (C) template/sinonimi WordNet IT — qualita' bassa per Oracolo
- Alternative ADV/densita': (A) corpus piu' ricco di ADV negli alias; (B) allargare forme che passano morph lock famiglie; (C) CompL-it ADV — bloccato NC commerciale
- Decisione: STOP autore (alias tech + corpora ammessi); raccomandazione sotto in chat
- Limiti: 100x300 richiede ordini di grandezza piu' forme lock-pass, non solo 44 ADV

## Voce 063-CORPUS-SEAL-B000 — Tubo acquisizione + Alias A
- Problema: OCR/spezzate in Libreria; bisogno di acquisizione scalabile senza scaricare la cosa sbagliata; alias offline
- Data: 2026-12-12
- Fonti metodo: Open LLM Eng. curation pipeline (zone immutabili); HF Data Cards/provenance; CLiC-it 2024 sentence split; pd3f/Polifonia post-OCR; EDITORIAL_POLICY REJECTED list
- Decisione autore: (1) Alias A offline (2) batch fonti controllate (3) certificare ogni fase
- Implementazione: corpus_registry/ocr/units/pipeline/certify + alias_offline; B000 Tagore sealed; screening ocr_artifact
- Test: test_corpus_seal_b000 5 PASS; audit ocr_defect_n=0 split_pair_n=0; library 792 AMMESSA_MECCANICA
- Limiti: volume enorme ancora da batch successivi; 100x300 non sbloccato da B000 solo
- AGENTS: no LLM runtime; fail-closed hash pin; Leopardi/Florio non acquisiti

## Voce 064-CORPUS-ADAPTERS — Lista 100 + ingest multi-formato
- Problema: fonti diverse (XML/EPUB/TXT/JSONL); spezzatura professionale; non scaricare REJECTED
- Data: 2026-12-12
- Fonti: CLiC-it/IJCoL sentence split IT XIX; PySBD IT; Wikiquote dump + heyseth/wikiquote-parser (MIT, ispirazione); Liber Liber EPUB; Open LLM curation zones; EDITORIAL_POLICY
- Triage: SOURCE_TRIAGE_LISTA100.md (Epitteto/Leopardi/proverbi/motivazionali/scrape portali = REJECT o CONSULT)
- Implementazione: corpus_adapters/* + corpus_ingest + corpus_units v2 genre profiles
- Test: test_corpus_adapters 6 PASS; ingest Tagore B001 adapter jsonl_rows kept 306 CERTIFIED
- Decisione: Alias dopo; ora Libreria dogana multi-formato; Wikiquote pin READY ma batch_eligible=false finche' download+hash
- Limiti: niente copia massiva siti 26-40; diritti Wikimedia CC-BY-SA da gestire in alias/export libro

## Voce 065-UNITIZE-SPLIT-STACK — Follow-up studio split IT
- Problema: quale SBD per prosa riflessiva senza rompere aforismi
- Data: 2026-12-12
- Fonte primaria: Redaelli & Sprugnoli IJCoL 12-1/2026 (DOI 10.17454/ijcol121.03): SentenceSplitter IT F1 0.94 Manzoni; spaCy Sentencizer 0.61; Stanza default 0.69; LLM fuori runtime
- Decisione: default Tracegen = router genere + merge; split solo prosa_riflessiva; catena SentenceSplitter -> PySBD -> regex (lazy, dep opzionali)
- Implementazione: corpus_units.split_long_prose aggiornato
- Limiti: SentenceSplitter/PySBD non installati di default (desktop leggero); Pinocchio F1 bassa per SentenceSplitter nel paper = non usarlo alla cieca su tutti i generi

## Voce 066-TRIAGE-LISTA100 — Follow-up subagente triage
- Problema: classificare 100 fonti autore vs policy
- Data: 2026-12-12
- Esito: ALLOW_NOW = Laozi/Tagore/Leonardo(+Oracolo); ALLOW_WITH_PIN = Wikiquote/LL/WS/Aurelio/Seneca/Montaigne/Emerson; REJECT_POLICY = Epitteto 58, Leopardi 59-61, motivazionali, proverbi 81-89; CONSULT_ONLY portali 26-40; REJECT_RIGHTS community/blog psy
- Doc: SOURCE_TRIAGE_LISTA100.md aggiornato Top8
- Prossimo: GO autore su Wikiquote dump pinmato (batch_eligible oggi false)

## Voce 067-LIBRARY-LOCK-QA — Dogana residui + lock a livelli
- Problema: residui OCR/garbage tra frasi “buone”; rastrello opaco (es. *son* vs *fiore*); serve salvataggio manuale a cascata
- Data: 2026-12-12
- EVIDENZA (cause certe):
  - `son` **non** e' in blacklist → «I rami son radici nell'aria» resta visibile (corretto)
  - frase fiore nascosta per `sei`,`fiore`,`cuor` (non per `son`)
  - token solo-punteggiatura (`'`) in blacklist non devono colpire → filtro alpha in `text_hits`
  - `esu beranza` / `mu sica` / `ri cordanza` sfuggivano a `still_broken` → esteso `corpus_ocr`
- Fonti metodo: ELRC data validation (auto+sample umano); post-OCR split-word (CEUR OCR newspapers); Taxonomy of Weeds
- Implementazione: `library_lock.py` (passport = Lock Libreria); `library_qa_scan.py` + GUI; Alias lock non sospeso da rastrello + eligible Mix
- Test: `test_library_lock_qa` **8 PASS** + regressione cascade OK
- Empirico live: scansione 792 frasi → **8 residui** (tutti gia' nascosti; 0 visibili)
- Decisione: lock a due livelli come chiesto dall'autore; niente LLM runtime

## Voce 068 — PREP.2 sanificazione empirica (111 calib)
- Problema: sanificazione pre-Libreria; confronto B0 corpus_ocr vs ftfy/Morph/RapidFuzz/pySBD; OCR-D come metodo CER/WER
- Data: 2026-12-12
- Fonti: OCR-D eval CER/WER; two-step OCR post-correction (detector→corrector, LaTeCH-CLfL 2020); contratto sanificazione v2; SANIFY_CALIBRAZIONE.jsonl (111)
- Software/dati: ftfy 6.3.1; Morph-it 048 (404710 forme); vendor spike rapidfuzz 3.14.7, pysbd 0.3.4, symspellpy; script studio/spikes/sanify_prep2/run_spike_calib.py
- Proprieta: offline; Windows; vendor isolato (non runtime Tracegen)
- Vantaggi: B2 exact_ref 63/85 (74%), repairable 48/69 (70%), CER 0.0044, false_abstain_repair 0
- Limiti: SPLIT_WORD 6/24 (astensione se entrambi i frammenti in Morph-it); digit ambigui; Lingua/fastText/LT/Tesseract NOT_TESTED; nessun hold-out
- Decisione: sanify pre-Libreria a regole+Morph; RapidFuzz non obbligatorio su questo set; nessun GO live
- Implementazione: solo spike isolato + specifica; Libreria/B000/blacklist/Lock intatti
- Test: python studio/spikes/sanify_prep2/run_spike_calib.py → out/spike_calib_report.json
- Risultati: report + Piani/.../prep2/SPIKE_SANIFY_EMPIRICO.md

## Voce 069 — Alias style risorse + pilastri
- Problema: preparazione Alias 80/20 e canale PILASTRO_ORIGINALE / ORIGINAL_READY
- Data: 2026-12-12
- Fonti: IMPaCTS (IT simplification corpus); READ-IT (ACL); metafore letterarie IT (PLOS One 2014); contratto v2
- Decisione: specifica Evergreen/PILASTRO_ORIGINALE_E_ORIGINAL_READY_SPEC.md; nessun Alias runtime; 80% riflessioni / 20% consigli sul libro riempito
- Limiti: risorse stilistiche esterne non sono gold Alias; licenze da verificare prima di batch

## Voce 070 — Matrice tool sanify (ricerca) vs spike empirico 068
- Problema: allineare classificazione CORE/OPZIONALE/NO_RUNTIME del subagente ricerca OCR con misure sui 111 casi
- Data: 2026-12-12
- Fonti: report subagente ricerca PREP.2; spike 068; OCR-D metodo CER; contratto v2
- Decisione (consolidata):
  - CORE empirico: ftfy + Morph-it + regole corpus_ocr estese (B2); RapidFuzz utile per QA/dedup, non per riparazione OCR su questo set (B3=B2)
  - OPZIONALE: SymSpellPy / pySBD (solo prosa) / Lingua / LT / Tesseract — solo spike, mai AUTO_SAFE di default
  - NO_RUNTIME produttivo: fastText, OCR-D stack, LT come default portable
- Evidenza: B2 exact_ref 63/85; false_abstain_repair 0; RapidFuzz OCR-repair delta 0
- Limite: licenze SymSpell dizionario IT e LT JVM da misurare prima di eventuale GO; calib sintetica

## Voce 071 — Rastrello vs QA vs Revisione (triangolazione codice)
- Problema: evitare rastrello²; progettare Revisione funzionale
- Data: 2026-12-12
- Fonti: rastrello_run/cascade/morph; phrase_screening; library_qa_scan; library_lock; contratto v2 §4; report subagente B
- Evidenza: QA non scrive BL; Lock solo black_hide; screen_hide indipendente; residual ≠ setaccio forme
- Decisione: supersedere QA con misura→approva→applica; doc Evergreen/RICALIBRAZIONE_RASTRELLO_REVISIONE_PREP2.md v0.2
- Implementazione: nessuna in PREP.2

## Voce 073 — Canali ORIGINAL_READY + baseline Alias + IMPaCTS/READ-IT
- Problema: specifica pilastri e confronto Alias esterno; chiarire acronimi
- Data: 2026-12-12
- Fonti: contratto v2; subagente C; IMPaCTS (IT simplification corpus LREC); READ-IT (ACL W11-2308); identity_pool IDENTITY_UNREVIEWED
- Decisione: spec v0.2; IMPaCTS=semplificazione parallelizzata IT (non metaphor gold); READ-IT=leggibilita'; MUSST da ancorare; 4 baseline esterne senza fine-tuning
- Implementazione: nessuna GUI/Alias runtime

## Voce 079 — Hang/lentezza schede Libreria (cause certe + patch)
- Problema: app si blocca / schede lente dopo UX a tab
- Data: 2026-12-14
- Evidenza: list_phrases_view cold 851–861ms UI-thread; warm ripetuto 61ms poi cache 0ms; Timer f7_ui_poll 400ms sempre on; refresh() caricava frasi+sorgenti insieme; cerca senza debounce
- Cause certe: (1) black_keys copiava set(165k); (2) vista senza cache; (3) poll Pulizia anche nascosta; (4) refresh full su ogni tab/dataChanged/tasto
- Fix: frozenset; library_phrase_view cache mtime; Timer solo visible; refresh per-scheda; debounce 280ms; warm thread include list_phrases_view
- Test: phrase_blacklist + fase7 gates OK

## Voce 078 — UX Libreria: anteprima, Sorgenti operative, Pulizia, Theme tab
- Problema: anteprima vuota; Sorgenti non usabili; «Fase 7» confuso; tab bianchi / liste bianche
- Data: 2026-12-14
- Fonti: Pangur library workspace (list+detail); Zotero item pane sections; Interface Lab cards+actions; AGENTS 0f Theme
- Causa certa anteprima: ScrollView availableWidth=0 → Text height 0; fix Flickable + page.current
- Decisione: ordine Sorgenti→Frasi→Pulizia→Blacklist; carte sorgente con azioni; Pulizia a 3 blocchi
- Implementazione: LibraryPreviewPane/SourcesPane/Fase7Panel/Page TabBar Theme; source_catalog.in_library + remove
- Limite: conferma UI autore dopo riavvio

## Voce 077 — Blacklist frasi vs rastrello + UX schede Libreria
- Problema: spazzatura tipo «V ì tao» restava in Libreria; UI confusa; rischio di mescolare BL parole e frasi
- Data: 2026-12-14
- Fonti: CometChat lists (keyword vs sentence); Walls.io moderation tabs; rastrello_cascade; exclusion_registry
- Decisione: lista sentence-level separata (reason_code phrase_blacklist); rastrello resta su forme; GUI a 4 schede
- Implementazione: phrase_blacklist.py; hide in list_phrases_view; purge hard-remove + jsonl; LibraryPage tabs
- Test: test_phrase_blacklist 4 PASS; purge live removed=7; KEEP_FIX OCR non cancellato
- Limite: euristiche deterministiche (no LLM); pezzi borderline restano a revisione umana

## Voce 080 — Anteprima Frasi + Pulizia anomaly scan
- Problema: click frase non aggiorna anteprima/icone; Pulizia poco usabile; serve scan anomale intera libreria
- Data: 2026-12-14
- Fonti: Qt docs `var` change notification; SO property-var bindings; library_qa_scan; library_review
- Evidenza: binding su `page.current` (var annidato) non aggiornava UI; fix con `selected`+`rows` + Object.assign; scan live 11 anomale/951 (~0.9s)
- Decisione: anteprima da indice; salto Frasi→Pulizia; scan OCR/screen/dialogo (no rastrello-only); multi-select bulk
- Implementazione: LibraryPreviewPane; LibraryPulizia*; library_anomaly_scan.py; bridge slots
- Test: test_library_anomaly_scan 3 PASS; lock_qa 9 PASS
- Limite: collaudo GUI autore dopo riavvio; bridge.py ancora >399 (preesistente)

## Voce 081 — Pagine Frasi e anteprima al clic
- Problema: all'apertura le frasi ammesse non sono a pagine; il clic non riempie l'anteprima
- Data: 2026-12-14
- Fonti: voce 080 (binding `var` inaffidabile); Alias `syncPreview` (stringa scritta al clic); VocabListPanel (numero pagina); Qt Repeater reparent al genitore
- Evidenza: prefs `selected_id` salvato ma anteprima resta il testo vuoto; i tasti 1–7 sono le stazioni, non le pagine; `list_phrases` copia tutte le ammesse in un solo elenco
- Causa: dopo il fix anti-blocco la scheda iniziale era Sorgenti e non esisteva un paginatore frasi; l'anteprima rileggeva `rows[indice]` attraverso `property var`
- Decisione: scheda Frasi di default; 20 frasi ammesse per pagina; frecce, numero digitato, lettere A–Z; anteprima = copia del testo al momento della scelta
- Implementazione: LibraryPage/Browse/Preview/PageNav
- Test: `test_library_phrase_pager` PASS (ripristino frase, pagina, lettera accentata, lettera assente, tastiera A); foto senza fascia vuota
- Limite: l'ordine resta quello della libreria, non l'alfabeto; la lettera porta alla prima frase che inizia così

## Voce 082 — P001 corpus chiuso, schede, Spezza, Mix
- Problema: ogni frase componibile deve stare nel corpus e ogni frase del corpus deve essere raggiungibile
- Data: 2026-12-14
- Fonti: Ngo et al. worst-case optimal joins, arXiv:1803.09930; Mathiesen, The Programming of Algebra (trie, cardinalita' senza espandere il prodotto); contratto P001; LMP_DOORS_CORE; mix_feasibility
- Evidenza: 1000 frasi, 40 blocchi chiusi da soli, fusione con intrusi (es. 11840 combinazioni contro 200 frasi da 3 parole); copertura senza intrusi = 25; porte upos alterata ribalta Mix; 291 forme, 4000 occorrenze; test_closed_corpus_p001 2 OK
- Decisione: non nascondere gli intrusi con un filtro invisibile; non materializzare i prodotti; non promuovere
- Implementazione: closed_corpus_*.py, poi pack_console.py nella libreria canonica. L'avvio separato e' stato tolto.
- Test: studio.tests.test_closed_corpus_p001
- Limite: REPORT.json originale assente nel pacchetto; target 100x300 non dimostrato; dopo i filtri la pagina piu' piena ha 54 forme

## Voce 083 — Pack nella libreria unica
- Problema: i pack non devono vivere in un secondo programma; devono entrare nell'elenco, con origine distinta e filtri gia' attivi
- Data: 2026-12-14
- Fonti: catalogo sorgenti gia' in studio/services/source_catalog.py; phrase_screening; exclusion_registry; split_service. Confronto interno: sandbox separata contro la stessa libreria. La sandbox e' stata scartata perche' l'autore la rifiuta.
- Decisione: riusare il catalogo, kind symbol_pack, diritti author_owned senza approvazione editoriale; pagine dai simboli del pack dopo i filtri; non svuotare la lista nera
- Implementazione: pack_console.py, pack_pages.py, pulsante Pack
- Test: test_pack_console; ingest vivo 1000 aggiunte, 951 precedenti intatte, 12 pagine, CURRENT invariato
- Limite: la lista nera nasconde 516 frasi; la grammatica non cancella le combinazioni nuove; 54 forme non sono 300

## Voce 084 — Zoom del libro come pagina stampata
- Problema: lo zoom arrivava solo al 180% e, crescendo, rimpiccioliva il riquadro prima di riscalarlo, quindi le parole si ridisponevano
- Data: 2026-12-14
- Fonti: BookPage.qml (leafH diviso per zoom e scale insieme); BookLeaf.qml (il corpo si ricalcola se cambia la larghezza); comportamento di un lettore PDF (scala della pagina già composta)
- Decisione: il foglio si impagina una volta, a misura della finestra; lo zoom è solo una scala, dal 50% al 400%, con trascinamento
- Implementazione: BookPage.qml
- Test: stesse coordinate delle 54 parole a 100%, 300% e 400%; scala visiva 1.0 e 3.0; il testo resta dentro il foglio
- Limite: il corpo piccolo si legge bene solo zoomando; 54 non è 300; la prova a finestra nascosta non mostra il tema scuro dell'app aperta

## Voce 085 — Chiusura fisica sperimentale di P001
- Problema: un lettore che mescola le parole di una firma può comporre frasi fuori dal corpus; il supervisore indica un massimo di 25
- Data: 2026-12-14
- Fonti: audit_rectangles.py e PROVA_INDIPENDENTE.json del supervisore; colorazione di un grafo di compatibilità (un rettangolo chiuso è una clique; una colorazione propria ne limita la taglia); confronto con i modelli a percorso visibile e a chiave di gruppo
- Decisione: riprodurre la prova; misurare A, B e C; disegnare C solo come esperimento con un numero di gruppo già nel pack; non imporlo; non usare le porte della scheda per cancellare combinazioni ancora visibili; non segnare un csv come dell'autore senza controllo
- Implementazione: closure_models.py, closure_report.py, closure_pipeline.py, ClosureLabPanel.qml, preflight in closed_corpus_parse e pack_console
- Test: JSON di riproduzione identico; unittest 6 OK; catena su copia 4000 token, 0 forme tolte; libreria viva invariata; 516 frasi nascoste con origine; pagina di 300 forme nel foglio; scelta «ascoltare richiede attenzione» nel corpus, su finestra Windows
- Limite: il gruppo chiuso più ricco ha 13 forme, non 300; C non è una regola approvata; la scelta A/B/C resta all'autore

## Voce 086 — Recinti visivi e scala 100×300
- Problema: il numero del gruppo chiude il corpus ma non è semplice; il traguardo resta 100 pagine per circa 300 forme, con al massimo 5 simboli e circa 80/20
- Data: 2026-12-14
- Fonti: prova di colorazione già riprodotta; gestalt di prossimità (la fascia e la riga sono il recinto, non un codice); controesempio del bifoglio
- Decisione: tenere A, B e C come prove; disegnare foglio, fascia e riga; misurare 100×300 con etichette non italiane e senza riuso; non adottare una regola
- Implementazione: closure_scale.py, pulsanti nel pannello Chiusura
- Test: test_closure_scale 1 OK; 30000 forme distinte, 0 ripetute, 4 simboli; riga 80/20; fascia 28 per pagina, non semplice; finestra Windows con righe e fasce leggibili
- Limite: P001 ha 291 forme vere; il bordo del foglio non regge sul bifoglio; 297 frasi non danno 80/20 esatti; il dialogo è un documento, non una risposta del supervisore

## Voce 087 — Modello numerico D (codebook, non combinadic)
- Problema: il lettore sceglie numeri alla cieca e deve arrivare solo a pensieri già autorizzati, con al massimo una consultazione semplice
- Data: 2026-12-14
- Fonti: pacchetto supervisore (verify.py, due PDF A5); Knuth, sistema numerico combinatorio (combinadic) per sottoinsiemi, non per frasi già scritte; codebook a una parte (indirizzo → testo); prodotto cartesiano chiuso come base mista sulle due colonne libere
- Decisione: non usare il combinadic (il lettore dovrebbe calcolare binomiali). D1 è un indice congelato a due banche. D3 è la base mista sul prodotto 5×5 già dimostrato. D2 è il dizionario deduplicato, contato e non adottato. Nessuna regola
- Implementazione: oracle_edition.py, oracle_scale.py, oracle_audit.py, oracle_print.py, OracleLabPanel.qml
- Test: verify.py solo con UTF-8; unittest 5 OK; PDF riletti 1000/0/0 e 800/200; finestra Windows, chiave 742 prima della frase, scheda 11 aperta dopo
- Limite: pagina D1 più piena 79 forme, scheda D3 13, non 300; 5000/10000/15000 sono etichette e pagine proiettate, non libri stampati; 10007 non è biunivoco in due aree; il dialogo non è una risposta del supervisore

## Voce 088 — Oracolo D4, tre numeri e lettura diretta
- Problema: cento pagine, circa 300 parole, tre scelte indipendenti, nessun calcolo, numeri mescolati e dizionario crescente, 80/20, e la domanda se i frammenti stiano bene insieme
- Data: 2026-12-14
- Fonti: pacchetto supervisore D4 (verify_print.py, dictionary.json, PDF diagnostico); pilota 20×25×30; OuLiPo come analogia letteraria, non come prova; guida KDP come minimo di stampa, non come prova di leggibilità
- Decisione: non enumerare 2,7 miliardi di frasi. Dimostrare il prodotto con i prefissi liberi. Stampare un PDF proprio e rileggerlo. Non adottare la regola. Non confondere il recupero matematico con il senso
- Implementazione: oracle_d4.py, oracle_d4_print.py, oracle_d4_audit.py, oracle_d4_lang.py, OracleD4Panel.qml
- Test: pytest 5 OK; PDF proprio 4200/4200; finestra Windows, numeri prima delle parole; 5 eco su 1 800 000 coppie; lotto curato 80 con 64/16; alternativa 150 numeri a pagina entra a 9,75 punti ma esce dalla fascia di parole
- Limite: forme diverse per pagina 94–132, non 300; corpo 10,25 perché Times New Roman è più largo del modello del supervisore; Georgia nel PDF di Qt spezza le parole; 7500 frasi raggiungibili si ripetono; il dialogo non è una risposta del supervisore

## Voce 089 — D4 Rev.B, lettera e tre simboli
- Problema: i numeri lunghi sono scomodi da tenere a mente; i frammenti sono lunghi e troppo simili; si vuole una consultazione da oracolo, con densità e diversità
- Data: 2026-12-15
- Fonti: addendum Rev.B e verify_pilot.py; MATTR di Covington e McFall 2010 (finestra 50, dipende dall'ordine); schede LMP già nel programma (Morph e valenza T-PAS, UNKNOWN se manca la fonte)
- Decisione: non adottare la famiglia. Tenere D4. Stampare la mappa di 100 pagine solo dove le frasi esistono. Correggere «non presuppone» in «non obbliga a» senza riscrivere il file del supervisore. Non generare sinonimi per fingere 2000 forme
- Implementazione: oracle_d4_revb.py, layout, print, cards, OracleD4RevBPanel.qml
- Test: pytest 3 OK; PDF 100 pagine; finestra Windows, numeri prima delle parole; geometria 300 etichette non entra a 10,5 / 10 / 9,5
- Limite: 129 forme e 5 gusci; 19 lettere vuote; MATTR più alto del D4 non significa un lessico più ricco; il dialogo non è una risposta del supervisore

## Voce 090 — PDF 24 porte, cosa si può correggere
- Problema: il prototipo a 24 porte è pieno ma le frasi sono sorelle; si chiede se il programma possa farne una versione corretta
- Data: 2026-12-15
- Fonti: PDF Oracolo delle tracce 24 porte, 100 pagine, 6700 pezzi, 1792 forme in tutto, 37–135 forme diverse per pagina di testo (media circa 75), parole per pagina 285–328; Carol Bolt, Book of Answers (aprire e leggere, senza calcolo); Carolyn Lamb, A Taxonomy of Generative Poetry Techniques, Bridges 2016 (lo stampo a caselle si vede; la grammatica non dà il senso); progetto Oupoco (incollare pezzi a caso rompe la frase, e più vincoli riducono le combinazioni)
- Decisione: non scrivere codice prima della scelta dell'autore. Non si possono chiudere insieme liste da cento, trecento forme diverse e frasi non intercambiabili. La via proposta è il dito sulla parola, liste corte uguali, stampi diversi, prova accanto a D4, senza adottarla
- Implementazione: nessuna
- Test: lettura del PDF, non una prova in finestra
- Limite: il senso profondo di ogni incrocio non si certifica; 300 etichette su una pagina A5 non entrano (già misurato in voce 089)

## Voce 091 — Porte, frasi chiuse e prodotto 8×8×8
- Problema: più frasi, pezzi diversi e funzionanti, con un vincolo matematico; numeri corti; senso; policy
- Data: 2026-12-15
- Fonti: voce 090; Queneau, Cent mille milliards de poèmes (ogni verso è già un verso, la posizione ha un contratto); Lamb, Taxonomy of Generative Poetry, Bridges 2016 (lo stampo a caselle si vede); Oupoco (il pronome che punta fuori rompe la frase)
- Decisione: non allungare le liste. Ogni pezzo è una frase finita. Niente pronomi che rimandano a un altro pezzo. Dentro la porta una parola piena una volta sola. Liste uguali da 8. 24×512 = 12288 letture. Non adottare. Non dichiarare 300 forme a pagina
- Implementazione: oracle_porte.py, oracle_porte_print.py, OraclePortePanel.qml, frammenti.jsonl
- Test: pytest 2 OK; PDF 98 pagine riletto; finestra Windows, numeri prima delle frasi, tema Ascolto, 1-1-1 coincide
- Limite: tre frasi dello stesso tema non sono un sillogismo; il profondo non è certificato; i numeri da 1 a 8 vanno ancora tenuti a mente, come chiesto

## Voce 092 — REV.C, una frase e tre porte piccole
- Problema: i tre simboli devono comporre una sola frase; tutte le combinazioni della porta devono reggere; il tema resta nascosto; 80/20; niente modello nel programma
- Data: 2026-12-15
- Fonti: risposte del supervisore sul PDF 24 porte; T-PAS già in archivio locale (CC BY-NC, permesso autore 2026-12-12, uso in sola lettura); valenza in lmp_valence.py. Non è stato scaricato un T-PAS nuovo
- Decisione: non moltiplicare stampi e non arrivare a 100 numeri. Tre contratti (N, T, D) sulle lettere A, B, C. Le altre porte restano non scritte. Il programma unisce con uno spazio e non corregge dopo. Il controllo formale non diventa un PASS semantico. UNKNOWN resta UNKNOWN
- Implementazione: oracle_porte.py, oracle_porte_check.py, oracle_porte_print.py, OraclePortePanel.qml, frammenti.jsonl
- Test: pytest 2 OK; 8 fixture positive e 8 negative; PDF 100 pagine; finestra Windows, frase unica «La pazienza rivela un limite.», tema assente dalla scelta
- Limite: 160 letture, non il milione; pagina di testo più piena 13 parole e 13 forme, non 300; la compatibilità semantica è una revisione d'autore, non un esito automatico; le frasi più deboli sono «richiede una distanza» e «cerca il silenzio»


## Voce 076 — REV.3b addendum supervisione + prove Libreria
- Problema: prove GUI artificiali; misura solo primi N; Theme; lock solo in misura; replay non autosufficiente
- Data: 2026-12-14
- Fonti: AGENTS 0a–0g; PROTOCOLLO §10; library_review; sanify punct_guard; Theme.qml; package/replay Must Review
- Evidenza: unittest 21 OK; GUI misura n=792/lib=792 demo=False; 14 PNG hash-distinte; replay ZIP OK con morphit_min + project_min
- Decisione: no demo_*; limit=0=full; mechanical≠pertinence; Lock/diritti in apply; TRACEGEN_DATA_DIR + TRACEGEN_SANIFY_MORPH
- Implementazione: patch servizi/GUI/protocollo; ZIP `MustReview_FASE7_REV3_LibSanify_20261214_114813_HANDOVER.zip`
- Limite: hold-out privato resta SUPERVISOR_ONLY; no CURRENT/LOCK

## Voce 075 — Hang avvio Editorial Studio (Morph a boot nascosto)
- Problema: finestra Non risponde all'avvio nonostante cache blacklist
- Data: 2026-12-13
- Fonti: VocabularyPage/VocabProfilesPanel/VocabRastrelloPanel/VocabDoorsPanel; vocab_pool.pool_counts; rastrello_cascade.cascade_counters; StackLayout boot
- Evidenza empirica: vocab_stats/listVocabFiltered ~1.5-2s su UI thread; VocabProfilesPanel.onCompleted → listVocabFiltered anche con tab Schede nascosta; listRastrelloFilters → cascade_counters → VS.stats()
- Metodi: profilo tempi GUI; instrument bridge_ops; StackLayout.isCurrentItem insufficiente (reparenting)
- Decisione: lazy load su visible/bridge.station; cascade_counters usa solo peek_pool_counts; pool_counts senza sorted(165k); warm thread vocab_stats
- Implementazione: patch QML + vocab_pool + rastrello_cascade + main.py
- Test: first_pulse subito dopo list_phrases (~0.2s Libreria); 20 timer 50ms ~1.2s; no vocab_page a boot se station=1

## Voce 093 — Porte REV.D, verificatore sulle schede
- Problema: il controllo REV.C usava un elenco fisso di verbi; UNKNOWN non deve diventare PASS
- Data: 2026-12-15
- Fonti: T-PAS acquisito `tpas_secure.zip` (1165 verbi, CC BY-NC 4.0, autorizzazione autore 2026-12-12); tipi in `semantic_types.json`; morfologia MorphUD e Flexit in `lmp_sources.sqlite`; guida https://tpas.unipv.it/user-guide/
- Decisione: la reggenza si legge dagli slot della scheda; l'accordo da MorphUD/Flexit; Anything non conta come senso verificato; un verbo assente resta UNKNOWN
- Implementazione: `oracle_porte_tpas.py`, `oracle_porte_verify.py`
- Test: pytest 3 OK sul verificatore; le 160 frasi REV.C sono FORMAL_PASS; 36 hanno un tipo specifico compatibile, 124 restano SEMANTIC_UNKNOWN
- Limite: nel file non ci sono i verbi misurare e custodire, né i nomi chilometro e rimorso; lo ZIP dei 180 frammenti candidati non è nel computer

## Voce 094 — Porte REV.D, 180 candidati
- Problema: incrociare le cinque porte candidate e togliere dal dominio i pezzi che le schede non reggono
- Data: 2026-12-15
- Fonti: ZIP candidati GPT (non gold); T-PAS acquisito; MorphUD; Flexit
- Decisione: 8640 incroci. 8208 formalmente accettabili. Tre triangoli esclusi dal dominio perché il verbo non c'è in T-PAS: ridimensionare, presupporre, implicare. Il senso resta UNKNOWN su tutti
- Test: pytest verificatore 5 OK; REV.C 34 pezzi intatti
- Limite: non è il libro; nessuna pagina densa ancora; nessun giudizio filosofico

## Voce 095 — Porte REV.E, costruttore e porta da 100
- Problema: un successo non rende un pezzo compatibile con tutti; un verbo senza oggetto non è una frase; i numeri non sono parole
- Data: 2026-12-15
- Fonti: CP-SAT (OR-Tools, non installato: stesso vincolo x_a + x_b + x_c <= 2, scelta leggera); T-PAS locale CC BY-NC 4.0; PDF prototipo 6700 pezzi perché lo ZIP non è sul computer
- Decisione: per ogni terzetto sbagliato esce almeno un pezzo e si ricontrolla; la scheda mancante non è un'incompatibilità; la porta A arriva a 100 pezzi per simbolo
- Test: pytest 11 OK; un milione di incroci formali a zero errori; pagine 443, 368 e 280 parole dei pezzi; consigli 19,61% sulle frasi accettate, non 80/20
- Limite: la pagina degli oggetti resta a 280 parole; 40 candidati più lunghi non hanno retto; senso non certificato; non è il libro

## Voce 096 — Porte REV.F, ruolo del frammento intero
- Problema: la porta A stampata metteva soggetti nei predicati, predicati nei soggetti e predicati negli oggetti. Esempio A 1/101/1: «Un dubbio sincero Il volto le nostre priorità.» I testi distinti erano 990000, non un milione
- Data: 2026-12-15
- Fonti: UD italiano (nsubj, obj, det; l'articolo seleziona il nome); T-PAS user guide (argomenti obbligatori, tipo Anything non basta); audit GPT REV.E; ZIP Tracegen_D4_RevC_24_Porte, frammenti.jsonl, non il PDF
- Metodo: tutte le letture morfologiche; se l'articolo chiude un gruppo nominale, la lettura verbale dello stesso token non fa da predicato; due analisi complete restano UNKNOWN; la scheda assente non è un via libera; un incrocio con senso contraddetto esce
- Decisione: porta A rifatta e rinumerata 42 soggetti, 18 predicati, 29 oggetti. 21924 incroci rieseguiti: formale PASS, senso UNKNOWN su tutti, FAIL 0. Tredici verbi esclusi perché la scheda manca. Dieci predicati su diciotto portano ancora «a volte» perché nel serbatoio non c'è la forma senza avverbio. Parole dei tre elenchi: 205. Forme diverse: 109. Non è 300
- Test: pytest 14 OK; finestra Porte, candidati, 1/1/1 mostra «La biografia conserva a volte un'affinità.»; PDF 100 pagine riletto e uguale allo snapshot
- Hash snapshot: 9b6097415fbbe79d88643771462cb256885a80725f03b4b3f251b401e606b180
- Hash giudizi: d73099b2323345b57d96272b18d2b0ed9c262296ab2a43f592f4fadbbc773b59
- Limite: il senso non è verificato; le porte B-E non sono state rianalizzate né allargate; nessuna certificazione; non è il libro

## Voce 097 — Renderer Ventiquattro porte, caratteri e ristampa Windows
- Problema: il PDF del supervisore è il riferimento grafico. Sul PC non c'erano i file dei caratteri con le impronte fissate, e ReportLab mancava
- Data: 2026-12-15
- Fonti: EB Garamond 12, Octavio Pardo, SIL OFL 1.1, github.com/octaviopardo/EBGaramond12; Noto Sans hinted, SIL OFL, github.com/notofonts/noto-fonts; ReportLab 4.4.9 BSD
- Metodo: scaricare solo quelle fonti, tenere i file fuori dalla repo, confrontare le impronte, ristampare con lo script fornito senza cambiare margini né scala, confrontare le 100 pagine a 72 dpi
- Decisione: le impronte non coincidono. La differenza resta scritta. Il corpo scelto dalla scala dei punti è lo stesso su 72 pagine di testo; 8 pagine vanno a capo una riga prima. I pixel non coincidono. Il testo del master resta un candidato difettoso
- Test: conteggio esatto 19.000.000 frasi distinte; pytest `test_oracle_24_render` 3 OK (dominio vuoto rifiutato; ristampa 100 pagine; nessuno stato di approvazione)
- Limite: non è il libro; la finestra Libro non mostra ancora questo PDF; i caratteri del master Linux non sono stati ritrovati

## 098 — Mescolamento di pensieri interi, 15 dicembre 2026

- Problema: spostare un pensiero da una porta all'altra non è spostare il numero della porta. Il lettore sceglie tre pezzi in modo indipendente, quindi un prodotto cartesiano può inventare frasi.
- Fonti: vincolo Extension di PyCSP3 (tabella positiva dei casi ammessi, https://pycsp.org/documentation/constraints/xtension/); CP-SAT di OR-Tools, vincoli interi, esito OPTIMAL solo con certificato (https://developers.google.com/optimization/cp/cp_solver).
- Metodo: sul caso 2×2×2 il conteggio dei percorsi e la tabella dei pensieri ammessi. Il caso ha 16 combinazioni: l'enumerazione è già il certificato. Non si installa un risolutore per ripeterla.
- Risultato: 16 restano 16; originali ancora raggiungibili 4; nuovi 12; persi 12. Il conteggio totale non è adottato. I 72 semi si possono spostare interi, con testo e numero invariati. I pezzi non si aprono. Non è il libro.

## 099 — Due conteggi sullo stesso mescolamento, 15 dicembre 2026

- Problema: il massimo spostamento, quando ogni porta deve restare mista, va misurato in due modi indipendenti.
- Fonti: OR-Tools CP-SAT 9.14.6206, licenza Apache-2.0, https://developers.google.com/optimization/cp/cp_solver. Numpy è rimasto 1.26.4.
- Metodo: enumerazione di tutte le disposizioni, e un modello a vincoli che massimizza gli spostamenti con due pensieri per porta e origini diverse. Un solo lavoratore, due secondi al massimo.
- Risultato: entrambi OPTIMAL e concordi. Due porte: 2 su 4. Tre porte: 6 su 6. Non è una prova sull'italiano. Non è il libro.

## 100 — Patrimonio Alias B001, 15 dicembre 2026

- Problema: esportare fino a 1000 pensieri differenti, con autore, fonte e diritti, senza inventarne.
- Fonti: Tagore Taglialatela 1918 e Leonardo già in casa; Guicciardini, Wikisource Ricordi serie prima e seconda, edizione Palmarocchi 1933, solo testo dell'autore, pubblico dominio; Leopardi, Pensieri, pubblico dominio, già scaricati e revisioni invariate. I Ricordi all'URL chiesto è Marco Aurelio tradotto da Moricca (1923), copia ancora da rileggere: escluso. SuttaCentral, 15 dicembre 2026, ha restituito solo il guscio del sito: licenza non letta, escluso.
- Metodo: inventario delle fonti già presenti; niente Gold, hold-out, P001, Oracolo interno, versi spezzati del Laozi. Dedup sul testo. Verifica dello zip con la libreria standard.
- Risultato: 928 righe, tutte ADMISSIBLE, zero duplicati. Lo zip è un export per Alias, non un libro. Guicciardini entra nel catalogo. Leopardi resta fuori dal catalogo produttivo.
- Prova: `python -X utf8 Esperimenti\alias_b001\verify_b001.py` PASS. Zip SHA256 e7820b544385d67e255707ba446b4c10d494c1c46f90d204dfe6b683cbc5a4cd.
- Limite: non sono 1000. L'analisi linguistica di questa tappa non è in questa voce. Nessun LOCK.

## 101 — Stanza sulla frase intera, 15 dicembre 2026

- Problema: capire se leggere la frase intera, prima dei pezzi, riduce gli errori già definiti. Senza mettere un modello nel programma.
- Fonti: Stanza 1.15.1, codice Apache 2.0. Modello italiano combined addestrato su ISDT e VIT (CC BY-NC-SA 3.0), e anche TWITTIRO e PoSTWITA. Non lecito nel prodotto. T-PAS già in casa: CC BY-NC 4.0 sul file usato, pagina FBK CC BY 3.0 con modulo; non promosso.
- Metodo: definizione scritta prima dei conteggi (`DEFINIZIONE_ERRORE.md`, impronta be69a3b0…). 72 semi e i controesempi già nel progetto. Ambiente isolato in `Esperimenti/stanza_probe/.venv`. Il riconteggio del coordinatore, senza ricaricare il modello, ridà gli stessi numeri.
- Risultato: errori 1 prima, 4 dopo. Nessuna patch. In Mix, sotto «Candidati delle ventiquattro porte», la riga dice che la prova non è stata adottata. Schermata `Esperimenti/stanza_probe/evidence/mix_prova_frase.png`.
- Prova: `.\.venv_tracegen\Scripts\python.exe -X utf8 Esperimenti\stanza_probe\misura_prima.py` e `confronta.py`. Controllo `studio/tests/test_stanza_probe_report.py` eseguito: PASS.
- Limite: non è un gold set. Non è il libro. Il modello non entra nel runtime. L'audit dell'intera tappa è ancora aperto.

## 102 — Letture tenute insieme, 15 dicembre 2026

- Problema: il metro scartava un verbo finito se la stessa parola aveva anche una lettura di nome. «conserva» spariva. Un taglio chiuso veniva contato come giudizio formale, e gli errori di tipo diverso finivano in un solo totale.
- Fonti: Universal Dependencies, italiano, relazioni nsubj, acl, advcl (https://universaldependencies.org/it/). Morph-it, già nel programma. Stanza e i treebank ISDT/VIT non sono usati: licenza NC. T-PAS non è usato per questa misura.
- Metodo: si tengono tutte le letture. Il determinante chiude il nome. L'aggettivo subito dopo il nome resta nel gruppo. La subordinata e il relativo non sono il predicato della frase principale. Manca l'oggetto solo se il verbo, per la sua reggenza, lo chiede. Copula, imperativo con soggetto non detto e subordinata sono strutture, non frasi speciali.
- Risultato: sulle 28 frasi pubbliche, il metro vecchio 25 giudizi formali giusti, 3 scarti falsi e 1 predicato sbagliato. Il metro corretto 28 su 28, predicato principale giusto. Il senso resta UNKNOWN. Nessuna patch del parser. Nessun libro.

## 103 — Veto del lotto in attesa, 15 dicembre 2026

- Problema: i 122 candidati non devono entrare nel libro, nemmeno se una scheda Alias viene segnata approvata e lucchettata. Un PASS del metro non è un contratto della frase.
- Data: 2026-12-15
- Fonti: Universal Dependencies, italiano. Il soggetto nsubj porta persona e numero (https://universaldependencies.org/it/dep/nsubj.html, https://universaldependencies.org/u/feat/Person.html, https://universaldependencies.org/u/feat/Number.html). L'articolo è un determinante DET con PronType Art (https://universaldependencies.org/it/pos/DET.html, https://universaldependencies.org/u/feat/PronType.html). Le parole si separano secondo la tokenizzazione UD (https://universaldependencies.org/it/index.html). Il testo si normalizza in NFC con la libreria Unicode di Python (https://docs.python.org/3/library/unicodedata.html, https://docs.python.org/3/howto/unicode.html). Nessuna citazione inventata: sono le pagine pubbliche di queste definizioni.
- Decisione: usare il veto fornito, senza promuoverlo a grammatica completa. Il metro storico resta una diagnosi. La produzione non riceve un PASS. L'accordo si segnala solo se io, tu, noi o voi è la prima parola e il verbo subito dopo non ha nessuna lettura finita con la stessa persona e lo stesso numero. L'articolo finale si segnala solo se tutte le letture dell'ultima parola sono un articolo. Il resto resta «contratto non provato».
- Test: i 13 test del plico e i 2 del metro, rifatti, PASS. Sui 122 testi veri, in una copia temporanea: 0 ingressi nel pool, 122 tagli che ricompongono, 0 contratti verificati, 122 da revisionare. Una scheda approvata e lucchettata su un testo vero resta fuori. Una bozza storica senza attesa resta ammessa.
- Risultato: i 122 restano candidati. Non è il libro.

## 104 — Giudizio del pilota B001.01, 15 dicembre 2026

- Problema: le 20 frasi del pilota diagnostico vanno giudicate dal giudice già nel programma, senza un parser nuovo e senza dichiararle ammesse.
- Data: 2026-12-15
- Fonti: `studio/services/oracle_porte_verify.py`, struttura N (soggetto, verbo finito, complemento). Nessun parser installato. Nessun modello linguistico.
- Decisione: chiamare `judge` su ogni tupla con la struttura N. Registrare il verdetto vero. Se la forma è accettata ma il senso è sconosciuto, la frase resta fuori dal libro.
- Risultato: forma accettata 8, FAIL 4 (reggenza), UNKNOWN 8 (scheda assente o verbo non finito). Senso sconosciuto su tutte e 20. Ammesse: 0. Non è il libro.

## 2026-12-16 — TG-SCALE-01, densità e mescolamento

- Problema: le microcorrezioni non alzano la densità del libro. Bisogna misurare parole stampate e forme distinte sulla stessa pipeline, senza usare la provenienza come veto linguistico.
- Data: 2026-12-16
- Fonti: OR-Tools CP-SAT già nel progetto (Apache-2.0, https://developers.google.com/optimization/cp/cp_solver); T-PAS come scheda di reggenza già collegata (https://tpas.unipv.it/user-guide/); contratto `Evergreen/CONTRATTO_MIX_24_PORTE.md`; ledger precedente sul vincolo `x_a + x_b + x_c <= 2`. Nessuno strumento nuovo installato.
- Decisione: un job esplicito sui 72 semi, non il pilota. Stampare solo domini senza rifiuti formali. La griglia 10×10×10 si misura e non si stampa, perché contiene 160 rifiuti. Il non deciso non diventa rifiuto né passaggio.
- Risultato: 3 porte, 81 percorsi, 24 accettate, 0 rifiuti, 57 non decise, ammesse 0. Circa 1,15 parole per pagina di testo. Il riferimento ricalcolato: 19.000.000 percorsi, media 71,61 forme distinte per pagina di testo. Non è il libro.

## 2026-12-16 — TG-SCALE-02, reggenza e domini

- Problema: una preposizione sbagliata restava non decisa, e la media delle forme divideva il totale unico per 72.
- Data: 2026-12-16
- Fonti: Treccani, reggenza (https://www.treccani.it/enciclopedia/reggenza_(Enciclopedia-dell%27Italiano)/); Treccani, dipendere (https://www.treccani.it/vocabolario/dipendere/); guida T-PAS (https://tpas.unipv.it/user-guide/); OR-Tools CP-SAT (https://developers.google.com/optimization/cp/). Schede gia' nel progetto, licenza CC BY-NC, solo ricerca.
- Decisione: se ogni schema controllabile pretende una preposizione e il complemento e' un nome senza quella preposizione, il giudice rifiuta la reggenza. La preposizione articolata si scompone solo per il confronto. Il senso sconosciuto non diventa ammissione. Il pack sta in una copia.
- Test: 9 prove nuove, piu' le prove precedenti della stessa zona. PDF da 100 pagine visto nella stazione Libro.
- Risultato: 6 porte, 905 parole, 12,57 parole per pagina di testo, media forme 9,24, ammesse 0. Un dominio 50×50×44 e' verificato e non stampato. Non e' il libro.

## 2026-12-16 — TG-SCALE-03 / D01, capienza della pagina

- Problema: il tetto di 8 porte e di 20 frammenti era della prova, non della pagina. Bisogna misurare quante tracce entrano davvero, senza rimpicciolire il carattere a mano.
- Data: 2026-12-16
- Fonti: il renderer gia' usato (`Storico_fuori_repo/mandato_definitivo_24_porte/tools/render_book.py`) misura ogni riga con `stringWidth` di ReportLab (https://docs.reportlab.com/reportlab/userguide/ch2_graphics/). Il controllo dei riquadri usa PyMuPDF (https://pymupdf.readthedocs.io/en/latest/recipes-text.html). La pagina di OR-Tools sul packing (https://developers.google.com/optimization/pack) descrive zaini e contenitori: non e' stata usata, perche' la riga e' gia' composta dal renderer e un secondo impaginatore avrebbe cambiato il libro.
- Decisione: stessa gabbia, stesso carattere, stessi margini. Una fixture di parole finte misura 20, 50, 80 e 100 tracce. Il dominio reale 50×50×44 si stampa col renderer ufficiale. Il libro tiene la disposizione che stampa piu' parole, senza scendere sotto le 905 della prova precedente.
- Test: `studio/tests/test_page_fit.py`. Comando `Esperimenti/tg_scale_03/run_d01.py`, 23,6 secondi. Audit del PDF senza collisioni. Export uguale al file. Stazione Libro fotografata.
- Risultato: 20, 50 e 80 tracce corte stanno a 10,5 punti. 100 stanno a 9,5 punti, gia' previsti dal renderer, su 37 righe. Il dominio reale sta a 10,5 punti. Libro: 4 porte, 1370 parole, 19,03 per pagina di testo, media forme 11,89, ammesse 0. Non e' il libro.

## 2026-12-16 — TG-SCALE-04 / D02, patrimonio e tagli

- Problema: i pack erano letti solo se il file si chiamava PACK 001, il giornale perdeva i metadati e poteva cancellare schede di un altro lotto, e la ricerca scartava i centri lunghi.
- Data: 2026-12-16
- Fonti: tokenizzazione italiana UD (https://universaldependencies.org/it/ e https://universaldependencies.org/u/overview/tokenization.html): il token sintattico puo' spezzare un clitico, per esempio dell' in di + il. Il testo stampato non va spezzato cosi'. SpaCy (https://spacy.io/usage/rule-based-matching/, MIT) e Grammatical Framework (https://www.grammaticalframework.org/lib/doc/rgl-tutorial/, LGPL/BSD per la risorsa) non sono stati installati: i servizi gia' presenti bastano per i confini ortografici. L'oracolo `split_reference.py` del pack 003 e' il controllo indipendente.
- Decisione: un solo ingresso riconosce lo schema, non il nome del file. I tre pezzi si tagliano sugli spazi fra parole, apostrofo compreso nella parola. Un contratto nuovo resta candidato. La lunghezza non esclude un centro. Due pezzi annidati dello stesso pensiero non finiscono insieme nel libro.
- Test: `studio/tests/test_tg_scale_04.py`. Comando `Esperimenti/tg_scale_04/run_d02.py`, 85 secondi. PACK 003: 50.508 tagli, uguale all'oracolo. PDF visto dalla stazione Libro.
- Risultato: 3.100 pensieri dei pack, 116.098 tagli. Libro: 15 porte, 2.147 parole, 29,82 per pagina di testo, media forme 21,25, ammesse 0. Il patrimonio storico e' censito e non alza ancora la pagina. Non e' il libro.

## 2026-12-16 — TG-SCALE-05 / D03, pezzi chiusi

- Problema: una frase passava se nel pezzo centrale c'era un verbo finito, anche con soggetto incompleto, persona sbagliata o complemento riconosciuto da un prefisso.
- Data: 2026-12-16
- Fonti: costituenti e tratti in UD italiano (https://universaldependencies.org/it/ e https://universaldependencies.org/it/dep/cop.html). Schede di valenza T-PAS gia' locali (https://tpas.unipv.it/user-guide/). Grammatical Framework (https://www.grammaticalframework.org/ e https://www.grammaticalframework.org/lib/doc/rgl-tutorial/) non e' stato installato: la morfologia e le schede gia' presenti bastano per il controllo deterministico. Una grammatica completa resta fuori da questo passo.
- Decisione: soggetto, predicato e complemento devono consumare tutti i token del pezzo. L'accordo comprende la persona. Una parola fissa dello schema, come «dentro» in «andare dentro», deve esserci nella frase. Un articolo non conta come testa nominale.
- Test: `studio/tests/test_tg_scale_05.py` insieme ai test di scala 01 e 02. Comando `Esperimenti/tg_scale_05/run_d03.py`, 12,5 secondi. 43100 percorsi del libro riletti, nessuno con forma diversa da PASS. Stazione Libro fotografata.
- Risultato: 902 tagli chiusi. Libro: 9 porte, 1.307 parole, 18,15 per pagina di testo, media forme 12,39, ammesse 0. Meno parole del diagnostico precedente perche' le combinazioni rotte non entrano. Il senso non deciso puo' ancora essere stampato. Non e' il libro.

## 2026-12-16 — TG-SCALE-06 / D03, proprieta' e senso

- Problema: un pezzo chiuso poteva ancora essere stampato come se il senso fosse provato. Un nome che e' anche aggettivo veniva promosso. I testimoni chiedono proprieta' distinte, non un giudizio unico.
- Data: 2026-12-16
- Fonti: unificazione di tratti (https://www.nltk.org/book/ch09.html), schemi T-PAS gia' locali e guida (https://tpas.unipv.it/user-guide/), UD italiano (https://universaldependencies.org/it/), risorsa T-PAS descritta in https://aclanthology.org/L14-1393/. Grammatical Framework (https://www.grammaticalframework.org/lib/doc/synopsis/) non e' stato installato. La licenza locale T-PAS e' CC BY-NC 4.0: resta ricerca, non entra in una distribuzione commerciale.
- Decisione: la proprieta' si misura da sola. Il senso tipato richiede lo stesso schema per soggetto e complemento, e Anything non conta. Se il cubo tipato non c'e', l'anteprima si dichiara formale e non viene venduta come qualita'.
- Test: `studio/tests/test_tg_scale_06.py` sui 38 testimoni. Comando `Esperimenti/tg_scale_06/run_scale06.py`, 10,9 secondi. Le 11 porte stanno a 10,5 punti. Stazione Libro fotografata.
- Risultato: 5.100 candidati, 0 doppioni normalizzati. Forma primaria: 757 pass, 617 non decisi, 3719 rifiuti. Senso tipato e forma insieme: 2 frasi. Libro formale: 11 porte, 1.589 parole, 22,07 per pagina di testo, media forme 15,38, ammesse 0. Non e' il libro.

## 2026-12-16 — TG-SCALE-07 / D03, contratti dichiarativi

- Problema: il senso non era fattorizzabile. Il primo schema sintattico chiudeva il verbo, un microdominio era scritto nel codice, e l'assenza di un errore veniva contata come prova.
- Data: 2026-12-16
- Fonti: guida T-PAS (https://tpas.unipv.it/user-guide/) per gli schemi a piu' accezioni; articolo L14-1393 (https://aclanthology.org/L14-1393/) per il modello a pattern tipizzati e la licenza di ricerca; UD italiano (https://universaldependencies.org/it/) per genere e numero; Grammatical Framework (https://www.grammaticalframework.org/) come modello di funzione astratta e linearizzazione, non installato. I dati T-PAS CC BY-NC non sono stati copiati nei contratti.
- Decisione: un contratto originale, versionato, descrive ruoli, lemmi, divieti e accordo. Si provano tutte le accezioni. Il senso tipato esiste solo se una sola accezione regge insieme tutti i ruoli. Manca un dato: non e' un si'. Un divieto dimostrato e' un no. GF e un parser neurale non servono a questo passo.
- Test: `studio/tests/test_tg_scale_07.py` piu' i test di scala 02, 05 e 06. Comando `Esperimenti/tg_scale_07/run_scale07.py`, 4,0 secondi. 1.108 prove di combinazione, nessuna fallita dentro i domini dichiarati.
- Risultato: quattro famiglie 3×3×3 con lotti diversi e un consiglio 10×10×10 da 1.000 combinazioni. Libro tipato: 4 porte, 197 parole, 2,74 per pagina di testo, media forme 2,04, ammesse 0. Il gate del senso e' soddisfatto. La pagina resta lontana da 300 parole. Non e' il libro.

## 2026-12-16 — TG-SCALE-08 / casellario, classe e non lista

- Problema: una porta con otto teste resta vuota, e un pezzo che ripete la stessa testa all'inizio e alla fine veniva contato come senso. Un participio dopo il nome, e un nome senza genere nel dizionario, bloccavano pezzi giusti.
- Data: 2026-12-16
- Fonti: FrameNet, lo slot accetta una classe e non una lista chiusa di otto nomi (https://berkeleyfn.framenetbr.ufjf.br/WhatIsFrameNet). Oulipo, i pezzi si scrivono per essere scambiati nello stesso posto (https://www.oulipo.net/fr/exhibercacher). UD italiano per participio e tratti (https://universaldependencies.org/it/). Le due pagine sono il metodo, non una fonte di testo.
- Decisione: la versione tg-scale-08-1 definisce il soggetto come portatore di traccia. Le teste nuove hanno una ragione di appartenenza e si misurano fuori dal cubo del pack. La stessa testa nei due posti e' un rifiuto. Un «puo'» sullo stesso verbo non e' un centro nuovo. Il participio dopo il nome, se non e' anche un nome, chiude il gruppo. Se il nome non ha genere, articolo e aggettivo che concordano bastano; un contrasto resta un rifiuto.
- Test: `studio/tests/test_tg_scale_08.py` insieme ai test di scala 02, 05, 06 e 07, 21 prove. Comando `Esperimenti/tg_scale_08/run_scale08.py`, 0,9 secondi. Stazione Libro fotografata, copertina «CASELLARIO · 5 porte».
- Risultato: 1000 combinazioni, 960 tipate, 40 giri a vuoto. Rettangolo 10×7×7, 490 prove, tutte tipate. Libro: 5 porte, 259 parole, 3,60 per pagina di testo, media forme 2,64, ammesse 0. Profumo e canzone passano da soli e non sono nella porta. Non e' il libro.

## 2026-12-16 — TG-SCALE-09 / tre verbi proposti, non promossi

- Problema: il contratto ufficiale ha sette verbi e il pack ne propone dieci. Una forma, «intravisto», e la preposizione elisa «d'» potevano bucare il cubo per cause diverse.
- Data: 2026-12-16
- Fonti: Treccani racchiudere (https://www.treccani.it/vocabolario/racchiudere/), senso figurato «contenere in sé»; richiamare (https://www.treccani.it/vocabolario/richiamare/), accezione 2c, oggetto diretto di associazione, distinta da «richiamare a»; rivelare (https://www.treccani.it/vocabolario/rivelare/), «far conoscere» e «manifestare», con l'esempio «rivelare un nome». De Mauro conferma il figurato di racchiudere (https://dizionario.internazionale.it/parola/racchiudere). Non sono state copiate schede.
- Decisione: i tre verbi stanno in una proposta versionata, non nel contratto ufficiale. Dieci lemmi non sono dieci concetti: racchiudere è vicino a custodire, richiamare a evocare, rivelare a restituire. «d'» si legge come «di» solo se il resto è una parola nominale nota. Una forma assente dal dizionario non si inventa.
- Test: `studio/tests/test_tg_scale_09.py` insieme ai test di scala 02, 05, 06, 07 e 08, 24 prove. Comando `Esperimenti/tg_scale_09/run_scale09.py`. L'anteprima non è stata rigenerata.
- Risultato: proposta 900 tipate su 1000. Contratto ufficiale 630 su 700. Il buco unico è «Un volto intravisto»; il dizionario ha «intraveduto», non «intravisto». Nessun pensiero intero dei 6100 è stato ricopiato. Porta E invariata. Ammesse 0. Non e' il libro.

## 2026-12-16 — TG-SCALE-10 / un participio al posto di una lacuna

- Problema: il cubo si fermava su «intravisto», assente dal dizionario locale. Treccani attesta quella forma accanto a «intraveduto».
- Data: 2026-12-16
- Fonti: https://www.treccani.it/vocabolario/intravisto/ — participio passato di intravedere, accanto alla variante meno comune intraveduto. Non e' stata aggiunta una riga al dizionario.
- Decisione: in copia si usa la forma che il dizionario gia' conosce. Il pack originale resta intatto. I tre verbi entrano nel contratto solo dopo 1000 celle tipate, e restano vicini ai verbi che c'erano gia'. La lacuna di «intravisto» e' un debito lessicale, non un nuovo lavoro.
- Test: `studio/tests/test_tg_scale_10.py` insieme ai test di scala 02, 05, 06, 07, 08 e 09, 25 prove. Comandi `Esperimenti/tg_scale_10/run_scale10.py` e `publish_door.py`. Stazione Libro fotografata, fascia TG-SCALE-10, copertina «CASELLARIO · 5 porte».
- Risultato: 700 su 700 prima del consolidamento, 1000 su 1000 dopo. Porte A–D invariate. Libro: 5 porte, 278 parole, 3,86 per pagina di testo, media forme 2,88, ammesse 0. Non e' il libro.

## 2026-12-16 — TG-SCALE-11 / la stessa porta, piu' immagini

- Problema: allargare la porta E senza inventare verbi. Due pezzi non si chiudevano: «casa abbandonata» e «domanda senza risposta».
- Data: 2026-12-16
- Fonti: Treccani, «senza» e' preposizione e regge direttamente il nome (https://www.treccani.it/vocabolario/senza/ e https://www.treccani.it/enciclopedia/preposizioni_(Enciclopedia-dell'Italiano)/). Il dizionario locale segna gia' «senza» come preposizione e «abbandonata» anche come aggettivo. Non e' stata aggiunta una parola.
- Decisione: se una parola dopo il nome ha una lettura di aggettivo, quella lettura conta anche quando ne esiste una di nome. «senza» entra nell'elenco delle preposizioni gia' usato dal gruppo nominale. Il contratto non cambia. I dieci verbi restano dieci lemmi, non dieci idee.
- Test: `studio/tests/test_tg_scale_11.py` insieme ai test di scala 02, 05, 06, 07, 08, 09 e 10, 27 prove. Comando `Esperimenti/tg_scale_11/run_scale11.py`, circa 10 secondi, picco di memoria 65 MB. Stazione Libro fotografata.
- Risultato: 4000 tipate su 4000. Libro: 5 porte, 355 parole, 4,93 per pagina di testo, media forme 3,25, 107 frammenti, ammesse 0. Venti frammenti in piu' rispetto a SCALE-10. Non e' il libro: diciannove porte sono vuote e la pagina e' lontana da 300 parole.

## 2026-12-16 — TG-SCALE-12 / una circostanza puo' insegnare

- Problema: aprire una situazione diversa dalla memoria. Il giudice dell'infinito non controllava la concordanza, e un nome che e' anche un verbo poteva bloccare la chiusura.
- Data: 2026-12-16
- Fonti: Treccani, insegnare (https://www.treccani.it/vocabolario/insegnare/), spingere (https://www.treccani.it/vocabolario/spingere/), indurre (https://www.treccani.it/vocabolario/indurre/), verbi servili (https://www.treccani.it/enciclopedia/verbi-servili_(La-grammatica-italiana)/). Reggono «a» e l'infinito. «Può» dice che la cosa è possibile, non che il bene è certo. Le fonti non certificano le 3200 frasi.
- Decisione: contratto nuovo `tg-scale-12-1`, accanto ai precedenti. La testa del complemento deve essere un oggetto di revisione. Chilometro e muro restano fuori. Se la parola ha una lettura di nome che chiude il gruppo, quella lettura vale anche se esiste una lettura di verbo. «un'» si stacca come l'articolo, sullo stesso criterio di «d'».
- Test: `studio/tests/test_tg_scale_12.py` insieme ai test di scala 02 e 05–11, 29 prove. Comando `Esperimenti/tg_scale_12/run_scale12.py`, 14,5 secondi, picco 65 MB. Stazione Libro fotografata.
- Risultato: 3200 tipate su 3200. Porte A–E: 5078 tipate e 3 giri a vuoto già noti sulla testa ricordo. Libro: 6 porte, 522 parole, 7,25 per pagina, media forme 4,85, 155 frammenti, ammesse 0. Non e' il libro.

## 2026-12-16 — TG-SCALE-13 / un comportamento puo' favorire un legame

- Problema: una porta nuova sui legami, e una porta gia' stampata che lasciava raggiungibili tre incroci rifiutati.
- Data: 2026-12-16
- Fonti: Treccani, favorire (https://www.treccani.it/vocabolario/favorire/), promuovere (https://www.treccani.it/vocabolario/promuovere/), rafforzare (https://www.treccani.it/vocabolario/rafforzare/), sostenere (https://www.treccani.it/vocabolario/sostenere/). Sono transitivi diretti. «Può» dice che la cosa è possibile, non che il bene è certo. Le fonti non certificano le 3600 frasi. «Empatia» esiste in italiano (https://www.treccani.it/vocabolario/empatia/) ma non nel dizionario locale: non è stata aggiunta.
- Decisione: non promuovere il contratto. La forma semplice, senza preposizione e senza relativa, vale solo per il senso nuovo. «un'» diventa «una» se il nome è femminile, «un» se è solo maschile. La testa del gruppo è il nome che segue un aggettivo prenominale, non l'aggettivo che è anche un nome.
- Test: `studio/tests/test_tg_scale_13.py` insieme alle prove `test_tg_scale*.py`, 46 prove. Comando `Esperimenti/tg_scale_13/run_scale13.py`, 34 secondi, picco 65 MB. Stazione Libro fotografata.
- Risultato: porta D corretta, 8272 tipate su 8272. Porta G, 3480 tipate su 3600. Buco unico: «una maggiore empatia.». Libro stampato: 6 porte, 517 parole, 7,18 per pagina, media forme 4,78, 154 frammenti, ammesse 0. Non e' il libro.

## 2026-12-16 — TG-SCALE-14 / una chiusura gia' nel dizionario

- Problema: completare la porta dei legami senza inventare la parola che mancava.
- Data: 2026-12-16
- Fonti: Treccani, sensibilità (https://www.treccani.it/vocabolario/sensibilita/). Descrive l'attenzione alle disposizioni affettive. Non prova da sola che la parola sia nel dizionario locale. Il dizionario locale ha gia' «sensibilità» come nome femminile, senza un numero scritto. «Empatia» non c'e' e non e' stata aggiunta.
- Decisione: sostituire solo quel lemma nella proposta, poi promuoverla come `tg-scale-14-1` dopo 3600 celle tipate. I quattro verbi restano quattro modi di una sola idea. L'aggettivo ostile resta un limite del giudice, non una correzione di questo turno.
- Test: `studio/tests/test_tg_scale_14.py` insieme alle prove `test_tg_scale*.py`, 47 prove. Comando `Esperimenti/tg_scale_14/run_scale14.py`, 59 secondi, picco 99 MB. Stazione Libro fotografata.
- Risultato: 3600 tipate su 3600. Le porte A–F restano 8272 su 8272. Totale 11872. Libro: 7 porte, 705 parole, 9,79 per pagina, media forme 6,42, 218 frammenti, ammesse 0. Non e' il libro.

## 2026-12-17 — TG-SCALE-15-R2 / otto situazioni in un solo lotto

- Problema: alzare la densita' senza perdere la varieta'. Otto porte insieme, non otto richieste da una parola.
- Data: 2026-12-17
- Fonti: Treccani, grammatica valenziale (https://www.treccani.it/magazine/atlante/lingua-italiana/scritto-e-parlato/valenziale.html) e la voce sugli argomenti (https://www.treccani.it/enciclopedia/argomenti_(Enciclopedia-dell%27Italiano)/). La BnF descrive il procedimento combinatorio di Queneau (https://nouveautes-editeurs.bnf.fr/accueil?id_declaration=10000001399669&titre_livre=Cent_%28mille_milliards_de%29_po%C3%A8mes). Nessun testo di terzi e' stato copiato nel lotto. Le fonti non certificano le combinazioni.
- Decisione: una circostanza vale solo se il resto si chiude, non se la prima parola e' quella giusta. Una preposizione del dizionario conta come preposizione. Un participio puo' chiudere il nome. La struttura con la negazione riusa il nome-verbo-oggetto e richiede «non». Se un verbo ha insieme l'imperativo e l'indicativo, per l'accordo vale l'indicativo. Una predicazione del senso nuovo deve avere un complemento dopo il verbo. Il lemma di un infinito e' l'infinito, non un verbo finito. Un pezzo che non entra non si riscrive: si toglie dal rettangolo se il resto resta largo e tutto tipato. I sensi nuovi stanno in file separati. D04 non si apre.
- Test: `studio/tests/test_tg_scale_15.py` insieme alle prove `test_tg_scale*.py`, 50 prove. Comando `Esperimenti/tg_scale_15/run_scale15.py`, 265 secondi, picco 75 MB. Le porte A–G restano 11872. Stazione Libro fotografata: fascia «Prova TG-SCALE-15-R2», copertina «CASELLARIO · 15 porte», bifoglio 1/50.
- Risultato: otto porte nell'anteprima. J 25641, K 2997 e M 1890 con tutte le tessere valide. H 2784, L 19140, N 14196, P 1311 e Q 1872 dopo sette esclusioni. Totale 81703. Libro: 15 porte, 3082 parole, 42,81 per pagina, media forme 26,89, 747 frammenti, ammesse 0. Nessun pensiero intero dei 6100 e' stato ricopiato. La colonna centrale media 2,46 parole. Non e' il libro.

## 2026-12-17 — TG-SCALE-16 / nove situazioni, nucleo gia' completo

- Problema: chiudere il perimetro delle ventiquattro situazioni senza renderle tutte uguali, e senza contare come frase stampata il prodotto delle colonne.
- Data: 2026-12-17
- Fonti: Francesco Sabatini, Accademia della Crusca, «Che complemento è?» (https://accademiadellacrusca.it/it/contenuti/titolo/87); Treccani, grammatica valenziale (https://www.treccani.it/magazine/atlante/lingua-italiana/scritto-e-parlato/valenziale.html); Treccani, argomenti (https://www.treccani.it/enciclopedia/argomenti_(Enciclopedia-dell%27Italiano)/). Distinguono il nucleo dall'aggiunta. Non certificano le combinazioni. Nessun testo di terzi e' stato copiato nel lotto.
- Decisione: due strutture nuove. Nella prima il centro e' una predicazione gia' completa e l'ultimo pezzo e' un'espansione, non un oggetto. Nella seconda il centro e' un comando di seconda persona gia' completo. Un gruppo nominale nudo in fondo e' un argomento di troppo. Un imperativo senza argomento non chiude. I sensi nuovi stanno in file separati e non passano davanti a quelli vecchi. Se un incrocio cade in un senso gia' pubblicato, il pezzo esce: non si riordina il contratto per farlo diventare verde. D04 non si apre.
- Test: `studio/tests/test_tg_scale_16.py` insieme alle prove `test_tg_scale*.py`, 54 prove. Le 81703 combinazioni precedenti restano, impronta `46939f09`. Comando `Esperimenti/tg_scale_16/run_scale16.py`, poi la riparazione della porta T. Stazione Libro fotografata: fascia «Prova TG-SCALE-16», copertina «CASELLARIO · 24 porte», bifoglio 1/50, riga delle misure vere.
- Risultato: nove porte nell'anteprima, tutte rettangoli. Libro: 24 porte, 6617 parole, 91,9 per pagina, media forme 57,12, 1315 frammenti, 161677 combinazioni, ammesse 0. Consiglio 13,5 per cento. Due spezzoni nuovi compaiono dentro pensieri storici. Nessuna frase intera dei 6100 e' stata ricopiata. Non e' il libro.

## 2026-12-17 — TG-SCALE-17 / D04, scelta dei pezzi gia' eleggibili

- Problema: riempire le pagine gia' aperte senza togliere le combinazioni stampate e senza chiamare parole il prodotto delle colonne.
- Data: 2026-12-17
- Fonti: OR-Tools CP-SAT (https://developers.google.com/optimization/cp/cp_solver) e i limiti del modello a interi (https://developers.google.com/optimization/cp/cp_tasks). Libreria gia' presente in locale, versione 9.14.6206. Nessuna installazione nuova.
- Decisione: le tessere gia' stampate restano fisse. Un pezzo nuovo entra solo se ogni incrocio con il libro esistente ha il senso di quella porta e se la pagina lo contiene. Lo stesso vincolo e' dato a tre metodi: taglio avido, riparazione, CP-SAT. Lo stato OPTIMAL vale per questa scelta, non per il libro da 300 parole. D04 resta IN_PROGRESS.
- Test: impronta delle 24 porte `11cbca43ba9e26f872edaaea441ed7ee0694efc8d9af50a714d471ba7b7fca6d`, 161677 su 161677. Poi il rettangolo allargato, 255050 su 255050, impronta `cc0676991729d98d4ab0edba84a5f904f72d052d8229dfdaaccff25bff2d3b4e`. 54 prove `test_tg_scale*.py`. Stazione Libro fotografata.
- Risultato: i tre metodi tengono gli stessi 355 pezzi, 2141 parole. 0 coppie in conflitto. Libro: 8758 parole, 121,64 per pagina, minimo 3, mediana 77, media 68,72, massimo 126 forme, 1670 frammenti. Nessuna pagina diminuisce. Verso 21600 ne mancano 12842. Non e' il libro.

## 2026-12-17 — TG-SCALE-18 / centro verbale aperto, oggetto ancora fuori

- Problema: i centri da tre verbi non crescevano, perche' un predicato con un'espansione interna veniva rifiutato come non chiuso.
- Data: 2026-12-17
- Fonti: Accademia della Crusca, «Che complemento è?» (https://accademiadellacrusca.it/it/contenuti/titolo/87); Treccani, sintagma verbale (https://www.treccani.it/enciclopedia/sintagma-verbale_%28Enciclopedia-dell%27Italiano%29/); Treccani, grammatica valenziale (https://www.treccani.it/magazine/atlante/lingua-italiana/scritto-e-parlato/valenziale.html). Distinguono l'argomento obbligatorio dall'espansione. Non certificano le frasi del lotto.
- Decisione: il nome oggetto resta nella terza tessera. Dentro il centro sono ammesse solo espansioni chiuse. Un nome nudo lo satura e il pezzo esce. La preposizione a/di/per verso l'infinito vale solo se la testa che la precede ha una reggenza gia' provata, con il caso contrario che fallisce. I 255050 percorsi vecchi sono stati rimisurati prima di aggiungere qualcosa: impronta invariata. La stringa di contratto resta tg-scale-16-1 perche' entra in quell'impronta. I lemmi nuovi stanno nei sensi gia' pubblicati, non in un senso messo davanti.
- Test: 58 prove `test_tg_scale*.py`. Impronta storica `cc0676991729d98d4ab0edba84a5f904f72d052d8229dfdaaccff25bff2d3b4e`, 255050 su 255050. Poi il libro allargato, 366856 su 366856. Stazione Libro fotografata.
- Risultato: 123 centri entrano, 765 parole. Libro: 9523 parole, 132,26 per pagina, minimo 37, mediana 129, massimo 270. Soglia 9500 superata. Verso 21600 ne mancano 12077. La porta P resta a 37 parole nel centro. Non e' il libro.

## 2026-12-17 — TG-SCALE-19 / stesso giudice, lotto rivisto

- Problema: far crescere le pagine gia' aperte con un lotto piu' breve, senza riaprire il primo lotto 016 e senza allentare il senso.
- Data: 2026-12-17
- Fonti: nessuna grammatica nuova. Il giudice resta quello misurato in TG-SCALE-18. Il risolutore resta OR-Tools CP-SAT 9.14.6206, gia' presente. Sei rifiuti campionati sono stati riletti uno per uno: non erano falsi rifiuti del giudice.
- Decisione: non si aggiungono lemmi e non si cambia il dizionario. Una tessera entra solo se ogni incrocio con le banche gia' stampate ha il senso di quella porta. I tre metodi ricevono lo stesso elenco. Il primo lotto 016 non e' in archivio e non e' stato importato. D04 resta IN_PROGRESS.
- Test: impronta del libro precedente `dc6600eb99058aef07127e016bf4529ae69ee0545b2ef5740656afae71d4af33`, 366856 su 366856, prima di aggiungere. Poi 546223 su 546223. 58 prove `test_tg_scale*.py`. Zero frasi nuove uguali ai 6100 pensieri. Stazione Libro fotografata.
- Risultato: i tre metodi tengono le stesse 277 tessere, 1395 parole. 0 coppie in conflitto. Libro: 10918 parole, 151,64 per pagina, minimo 62, mediana 150, massimo 270, 2070 frammenti. La porta P sale a 67 parole nel centro. La porta Q resta a 62. Verso 21600 ne mancano 10682. Non e' il libro.

## 2026-12-17 — TG-SCALE-20 / consentire regge di

- Problema: il centro della porta Q non cresceva, perche' «consentire di» non era ammesso, mentre «consentire a» entrava senza una reggenza.
- Data: 2026-12-17
- Fonti: Treccani, consentire (https://www.treccani.it/vocabolario/consentire/); Treccani, permettere (https://www.treccani.it/vocabolario/permettere/); Treccani, concedere (https://www.treccani.it/vocabolario/concedere/). «Consentire di» e l'infinito e' la reggenza documentata. Non certificano le frasi del lotto.
- Decisione: solo il verbo consentire, gia' nel senso della porta Q, regge «di» quando non ci sono parole in mezzo. «a» e «per» da soli non passano. Non si aggiungono ricordare, abitudine, calma, capace, paura: mancano prove indipendenti e non servono a tenere l'impronta. La stringa di contratto resta tg-scale-16-1.
- Test: 60 prove `test_tg_scale*.py`. Impronta prima dell'aggiunta `abe45fd90e2bbb3d349360dbe3514f9fa948ea3a2501e4981ff6fa933687a020`, 546223 su 546223. Poi 684495 su 684495. Dodici prove Q, fra cui i casi che devono fallire. Stazione Libro fotografata.
- Risultato: 155 tessere, 826 parole. Libro: 11744 parole, 163,11 per pagina, minimo 70, mediana 168, massimo 270, 2225 frammenti. La porta Q sale a 70 e resta la piu' corta. Verso 21600 ne mancano 9856. Non e' il libro.

## 2026-12-17 — TG-SCALE-21 / inventario dei 6100, senza allargare la grammatica

- Problema: il libro cresce poco perche' le tessere nuove sono poche, e i 6100 pensieri gia' scritti non erano stati misurati come possibile recupero.
- Data: 2026-12-17
- Fonti: il taglio esplicito gia' usato in D02 (`Esperimenti/tg_scale_04/run_d02.py`): tre pezzi che, uniti, ridanno la frase. Nessuna grammatica nuova. «tregua per» non e' stato aggiunto alla reggenza.
- Decisione: le porte T e Z non ricevono pezzi. Un pezzo storico entra solo se la sua struttura e' dichiarata e il senso e' quello della porta; provarlo su un solo incrocio non basta per stamparlo. I 5100 senza struttura restano non assegnati. D04 resta IN_PROGRESS.
- Test: 60 prove `test_tg_scale*.py`. Impronta prima dell'aggiunta `48cbf802c68acd1f6204e4f129757608098bbc12e34594cfacc05fe6aadade79`, 684495 su 684495. Poi 809909 su 809909. T 24960 e Z 19600 invariati. Stazione Libro fotografata.
- Risultato: 125 tessere del lotto 018, 679 parole. Libro: 12423 parole, 172,54 per pagina, minimo 70. Schermo storico: 1000 provati, 152 su una porta, 562 su piu' porte, 286 su nessuna, 5100 non assegnati. Nessun pezzo storico stampato. Verso 21600 ne mancano 9177. Non e' il libro.

## 2026-12-17 — TG-SCALE-22 / recuperare i pezzi gia' scritti non riempie i centri corti

- Problema: la densita' non saliva perche' i pensieri gia' scritti erano solo contati. Si chiedeva anche come controllare il senso filosofico senza un giudice neurale.
- Data: 2026-12-17
- Fonti: il contratto Mix (`Evergreen/CONTRATTO_MIX_24_PORTE.md`) separa gia' la verifica formale dal giudizio editoriale. La reggenza resta quella di `porte_open_center.py`. Nessuna grammatica nuova. OR-Tools CP-SAT 9.14.6206, gia' presente.
- Decisione: giudicare ogni superficie unica su tutte le 66 posizioni, con l'indizio solo come ordine. Una superficie entra una volta sola. Si alza prima il minimo delle colonne corte; oltre il buco verso 300 una tessera non dà punteggio. I conflitti fra tessere nuove si cercano sull'insieme scelto, non su tutte le coppie del pool. Non si allarga la grammatica. Non si toccano T e Z. D04 resta IN_PROGRESS.
- Test: 65 prove `test_tg_scale*.py`. Impronta prima dell'aggiunta `e808ef18ec21269b9ede74b6767223682dd7cc393f9f8bead6be120c32cba8d1`, 809909 su 809909. Poi 3190407 su 3190407. T 24960 e Z 19600 invariati. Stazione Libro fotografata.
- Risultato: 1302 tessere, 6168 parole. Libro: 18591 parole, 258,21 per pagina, minimo 75, mediana 300, forme medie 125,04. Il centro P resta a 87. Il centro Q sale a 75. Il risolutore e' FEASIBLE, non OPTIMAL. Verso 21600 ne mancano 3009. Verso 300 forme no. Non e' il libro.

## 2026-12-17 — TG-SCALE-23 / i difetti documentati escono solo da una copia

- Problema: le code aggiunte nel libro 22 chiudono per il giudice anche quando non continuano il pensiero, e i centri corti restano corti.
- Data: 2026-12-17
- Fonti: Accademia della Crusca, argomento e espansione congruente (nota citata dal mandato). Nel codice, `closed_adjunct` accetta un complemento o una frase con «quando/se» senza chiedere se continua il nucleo precedente. OR-Tools CP-SAT 9.14.6206, gia' presente.
- Decisione: non cambiare il giudice vivo. Sulla copia, togliere solo le superfici documentate. Tenere le 25 riletture incerte come riletture, non come testo chiaro. Provare i 44 centri su tutte le combinazioni delle altre due colonne. Non allargare le reggenze. Non toccare T e Z. D04 resta IN_PROGRESS.
- Test: 68 prove `test_tg_scale*.py`. Impronta del libro attivo rimisurata `4a76a0a83be9784cdb07f6d22ab48dc0144abb256f693f9b434ed9c3f24ea5a9`, 3190407 su 3190407, in 944 secondi. Gli 11 esempi negativi restano PASS tecnico. I 10 positivi restano PASS.
- Risultato: copia non attiva. 34 centri entrano, 10 no (causa: predicato). 69 superfici escono solo dalla copia. 18373 parole, 255,18 per pagina, minimo 99, forme medie 122,97. Percorsi persi 157757, percorsi nuovi 106850. Il libro attivo non cambia. TARGET_FORMS_TO_CONFIRM_AUTHOR. Non e' il libro.




