# Registro di ricerca tecnica — 09/12/2026 · aggiornamento v0.2

Ricognizione su documentazione pubblica e repository. Non sono stati installati o confrontati empiricamente i pacchetti in questa consegna. Per ogni fase Cursor deve riaprire i riferimenti, leggere API e licenze esatte, cercare alternative aggiornate, registrare commit/versioni e download verificati, eseguire spike minimo, misurare e integrare i vincitori. Non assumere che codice open source renda i dati/modelli liberamente utilizzabili. Nessuna dipendenza obbligatoria se non supera i gate. I riferimenti sottostanti sono la shortlist iniziale, non un vincolo di stack.

| ID | Fase | Risorsa primaria | Uso e prova da eseguire | Licenza/limite |
|---|---|---|---|---|
| S01 | R00/R02 | [Oulipo CMMP](https://www.oulipo.net/fr/contraintes/cmmp), [bibliografia](https://www.oulipo.net/fr/bibliographie) | Studiare precedente combinatorio e differenze rispetto alla parola singola | Non riprodurre testi |
| S02 | R01 | [Morph-it! PARLI](https://parli.di.unito.it/resources_en.html), [metadata 0.48](https://shachi.org/resources/4202?ln=eng) | Import forme/lemmi/features, ambiguità, accenti, clitici; confrontare copertura e precisione con gold | Metadata riportano CC BY-SA 2.0 e LGPL; verificare archivio e scelta di licenza |
| S03 | R01 | [UniMorph](https://unimorph.github.io/), [italiano](https://github.com/unimorph/ita) | Confrontare paradigmi verbali e forme rare con Morph-it; non unire feature senza mapping | Controllare licenza release italiana e origine dei dati |
| S04 | R01/R04 | [T-PAS FBK](https://tpas.fbk.eu/resource), [guida Unipv](https://tpas.unipv.it/user-guide/) | 1000 verbi circa, pattern e tipi argomentali; test verbi assoluti vs obbligatori, polisemia | Licenza di download/uso commerciale da accertare; no copia di frasi del corpus |
| S05 | R01/R04 | [MultiWordNet FBK](https://nlplab.fbk.eu/tools-and-resources/lexical-resources-and-corpora/multiwordnet), [OMW italiano](https://github.com/omwn/omw-data/blob/main/wns/ita/LICENSE) | Sensi, sinonimia, tipi semantici, dedup; confronto OMW vs tipi manuali | CC BY 3.0 indicata per MultiWordNet; verificare versione/attribuzione |
| S06 | R01/R05 | [wordfreq](https://github.com/rspeer/wordfreq) | Frequenza italiana come indizio di leggibilità, test su parole letterarie rare | Codice Apache 2.0; dati CC BY-SA 4.0, NOTICE specifici; frequenza non validità |
| S07 | R02/R04 | [UD italiano ISDT](https://universaldependencies.org/treebanks/it_isdt/index.html), [licenze UD](https://github.com/UniversalDependencies/LICENSE/blob/master/license-ud-2.18.html), [ParTUT](https://github.com/UniversalDependencies/UD_Italian-ParTUT) | Tag e dipendenze come schema di riferimento, controlli parser su corpus gold originale | ISDT/VIT hanno licenze NC in release documentate; verificare ogni treebank e modello; non usare asset NC nella pipeline commerciale senza autorizzazione |
| S08 | STORICO / ESCLUSO DAL FLUSSO PRODUTTIVO v0.2 | [Stanza](https://github.com/stanfordnlp/stanza), [spaCy italiano](https://spacy.io/models/it/) | Baseline POS/lemma/dep; precisione su italiano aforistico, tempo CPU | Stanza codice Apache 2.0; modelli da verificare separatamente; modelli spaCy IT documentati NC-SA, non adottare automaticamente |
| S09 | R02/R04 | [SimpleNLG-IT](https://github.com/alexmazzei/SimpleNLG-IT), [SimpleNLG](https://github.com/simplenlg/simplenlg) | Realizzazione morfologica offline da struttura; fonte di candidati, mai correzione post scelta; spike Java solo se utile | Licenze, lessico e mantenimento da verificare |
| S10 | R03/R06 | [automata-lib](https://github.com/caleb531/automata) | DFA prodotto, differenza, emptiness; confronto con BFS Python indipendente e controesempi minimi | MIT; verificare API della release |
| S11 | R03/R05 | [Z3](https://github.com/Z3Prover/z3), [guida](https://microsoft.github.io/z3guide/) | Verificare assenza di controesempio, accordi e scelte su interi; SAT/UNSAT/UNKNOWN; confronto enumerazione | MIT; timeout/unknown non pass |
| S12 | R05/R07 | [OR-Tools CP-SAT](https://developers.google.com/optimization/cp/cp_solver), [repo](https://github.com/google/or-tools) | Ottimizzare numero di parole/pagine, bilanciamento, no-good, limiti e gap; confronto brute force | Apache 2.0; FEASIBLE non OPTIMAL |
| S13 | R03/R06 | [Hypothesis](https://hypothesis.readthedocs.io/en/latest/settings.html), [licenza](https://github.com/HypothesisWorks/hypothesis/blob/master/LICENSE.txt) | Property testing, shrinking, mutazioni, wrap e conteggi; non sostituisce prova | MPL 2.0 e componenti da controllare |
| S14 | R04/R06 | [LanguageTool](https://github.com/languagetool-org/languagetool) | Checker italiano locale per anomalie; misurare FP/FN su aforismi e punteggiatura | Core LGPL 2.1+; Java; assenza di segnalazioni ≠ correttezza |
| S15 | STORICO / ESCLUSO DAL FLUSSO PRODUTTIVO v0.2 | [llama.cpp GBNF](https://github.com/ggml-org/llama.cpp/tree/master/grammars) | Giudici locali con output JSON vincolato, critic e riscontro indipendente; misurare affidabilità e costo | Runtime e licenza pesi distinti; vincolo JSON non rende il giudizio vero |
| S16 | STORICO / ESCLUSO DAL FLUSSO PRODUTTIVO v0.2 | [Sentence Transformers](https://sbert.net/docs/sentence_transformer/pretrained_models.html) | Modello multilingue MiniLM per cluster, near duplicate e diversità; confronto lexical n-gram; validare soglie italiane | Verificare licenza specifica pesi/dati; similarity non prova di significato/originalità |
| S17 | STORICO / ESCLUSO DAL FLUSSO PRODUTTIVO v0.2 | [Label Studio](https://github.com/HumanSignal/label-studio), [Argilla](https://github.com/argilla-io/argilla) | Import/export JSON, doppia annotazione cieca, adjudication, gruppi; confronto SQLite+CSV per MVP | Label Studio CE Apache 2.0; verificare licenze e requisiti Argilla; preferire soluzione leggera |
| S18 | R08/R10 | [Typst text](https://typst.app/docs/reference/text/text/), [paragraph](https://www.typst.app/docs/reference/model/par/), [repo](https://github.com/typst/typst) | Giustificazione, tracking, PDF e misure; confrontare layout per riga deterministico e integrazione con impaginatore esistente | Apache 2.0, font separati; ultima riga richiede controllo |
| S19 | R08/R10 | [KDP formati e margini](https://kdp.amazon.com/en_US/help/topic/GVBQ3CMEQW3W2VL6) | Formato, margini secondo spessore, pagina stampata e rilegatura; aggiornare profilo stampatore | Non è libreria, regole correnti da ricontrollare |
| S20 | R00/R09 | [SBN](https://opac.sbn.it/), [UIBM](https://www.uibm.gov.it/bancadati/), [EUIPO](https://www.euipo.europa.eu/en/trade-marks/before-applying/availability) | Ricerca esatta e simili; conservare query e risultati con data | Non è parere legale |

## Modalità di selezione
Per ogni candidato: descrivere problema, API verificata, licenza con link e testo/versione, requisiti, download in cache interna con checksum, comando riproducibile, fixture gold, risultati e limiti. Confrontare almeno baseline semplice e candidato (due candidate quando plausibile). Non giudicare velocità su marketing. Un componente ammesso diventa adapter con lockfile, test di integrazione e documentazione; uno respinto resta nel registro con motivazione. Le licenze NC, incompatibili, non verificabili o dataset con condizioni speciali sono bloccanti fino a chiarimento. Riferimenti a codice pubblico non autorizzano copia integrale nella repo. Non fare dipendere la stampa dalla disponibilità futura di servizi cloud.

## Approfondimenti trasversali verificati
- R04/R06: [scikit-learn Cohen κ](https://scikit-learn.org/stable/modules/generated/sklearn.metrics.cohen_kappa_score.html), confronto calcolo manuale su fixture; usare solo se utile, verificare licenza release.
- R08: Knuth e Plass, [Breaking paragraphs into lines](https://doi.org/10.1002/spe.4380111102), 1981: ottimizzazione globale delle interruzioni mediante programmazione dinamica. Comparare con greedy su righe senza sillabazione.
- R08/R10: [pdfplumber](https://github.com/jsvine/pdfplumber) MIT, bounding box e parole; [pypdf](https://github.com/py-pdf/pypdf/) BSD-3-Clause, estrazione/controlli PDF. Provare glifi, ligature, accenti, ordine, font embedding; il round-trip non sostituisce la prova visiva.

## Aggiornamento v0.2 — ricerca documentale mirata
S08 (parser statistici), S15–S17 (LLM, embedding e annotazione umana) sono tracce storiche, non dipendenze operative. Il controllo deterministico esclude IA e giudici umani; anche S14 va usato soltanto per regole non neurali verificabili. Cohen κ resta riferimento storico non richiesto per la revisione operativa. Fonti nuove consultate pubblicamente; non installate né benchmarkate. Prima di ogni fase riaprire riferimenti, controllare licenze esatte, provare e registrare risultati.

| ID | Fase | Fonte primaria | Prova e limite |
|---|---|---|---|
| S21 | R01 | [Proverbi italiani Crusca](https://www.proverbi-italiani.org/), [scheda Unifi](https://flore.unifi.it/handle/2158/1156085) | Corpus storico; verificare accesso, condizioni estrazione e diritti database prima del download |
| S22 | R01 | [Giusti](https://it.wikisource.org/wiki/Raccolta_di_proverbi_toscani), [Leopardi](https://it.wikisource.org/wiki/Pensieri_(Leopardi)), [copyright Wikisource](https://it.wikisource.org/wiki/Wikisource:Rispetto_del_copyright) | Pilot fonti storiche; distinguere opera, edizione, trascrizione, traduzione e attribuzione |
| S23 | R01 | [Wikiquote](https://it.wikiquote.org/wiki/Pagina_principale), [dumps](https://dumps.wikimedia.org/), [API e diritti](https://enterprise.wikimedia.com/project-data/wikiquote-api/) | Acquisizione autorizzata; licenza wiki non copre automaticamente citazioni; niente scraping indiscriminato |
| S24 | R01/R04 | [proverbIT](https://proverbit.lorenzozane.com/), [dataset](https://huggingface.co/datasets/emensa/proverbIT) | 100 proverbi e alternative; benchmark controllato, licenza e validità delle alternative da verificare |
| S25 | R02/R04/R06 | [Grammatical Framework](https://www.grammaticalframework.org/), [RGL](https://github.com/GrammaticalFramework/gf-rgl), [licenza RGL](https://github.com/GrammaticalFramework/gf-rgl/blob/master/LICENSE), [core](https://github.com/GrammaticalFramework/gf-core/blob/master/LICENSE), [studio controlled languages](https://research.chalmers.se/en/publication/131247) | Grammatica italiana, sintassi astratta/realizzazione, confronto con SimpleNLG e baseline, ambiguità/coverage. Licenze distinte per componenti (LGPL/BSD per RGL); GF non è interprete universale di aforismi |
| S26 | R01/R02/R04 | [IFrameNet studio](https://amsdottorato.unibo.it/id/eprint/10390/), [CNR ILC risorse](https://www.ilc.cnr.it/en/resources/) | Frame semantics, LE-SIMPLE e WordNet-like; verificare disponibilità e licenza effettive, mappare ruoli/valenze, non presupporre estrazione automatica |
| S27 | R01/R04/R07 | [SQLite FTS5](https://www.sqlite.org/fts5.html) | Indicizzazione e ricerca BM25, dedup/near-duplicate con baseline n-gram; misurare recall/tempo. Ricerca lessicale non prova semantica |
| S28 | R03/R04/R08/R10 | [Qt Model/View](https://doc.qt.io/qtforpython-6/overviews/qtwidgets-model-view-programming.html), [Qt deployment](https://doc.qt.io/qtforpython-6/deployment/index.html), [PySide6 sorgenti](https://github.com/pyside/pyside-setup), [PyInstaller onedir](https://pyinstaller.org/en/stable/operating-mode.html) | Shell portable reale, tabelle lazy, job e cancellazione, confronto packager Windows; moduli/licenze Qt da verificare |
| S29 | R00/R03 | [QFluentWidgets](https://github.com/zhiyiYo/PyQt-Fluent-Widgets), [licenza](https://github.com/zhiyiYo/PyQt-Fluent-Widgets/blob/master/LICENSE) | Riferimento UI Fluent, non dipendenza preapprovata; verificare GPL/condizioni commerciali; preferire QSS proprio se evita vincoli e costi |

Vedi piani 14–15 per prove, gate e acquisizione. Nessun dato esterno incluso in questo aggiornamento.

## Aggiornamento R00 ampliata — 10/12/2026

| ID | Fase | Fonte | Esito spike |
|---|---|---|---|
| S10b | R00 | automata-lib 9.1.2 MIT | Installato in `Esperimenti/r00_lab`; DFA da regola |
| S11b | R00 | Z3 4.15.1 MIT | Vincoli nativi accordo/inevitabilita; CEGIS mini |
| S12b | R00 | OR-Tools CP-SAT 9.14.6206 Apache-2.0 | Densita grezza OPTIMAL; non qualita |
| S13b | R00 | Hypothesis 6.131.30 MPL-2.0 | Disponibile in venv; property reverse storica |
| S30 | R00 | NetworkX 3.6.1 BSD | Grafi linear/circular/free/jump + SCC |
| S31 | R00 | NuSMV CTL AF/EF (docs FBK) | Studiati; non installati (binario esterno). Sostituito da enum+Z3 bound |
| S32 | R00 | cvc5 SyGuS docs | Studiati; non installati in questa sessione. CEGIS emulato con Z3 |
| S33 | R00 | Addendum prova 1944 | Riprodotta assertivamente; estesa a rivisita |

Pilota E10 (storico lab): soli record originali in fixture.

## Aggiornamento R00-lingua — 10/12/2026

| ID | Fase | Fonte | Esito spike |
|---|---|---|---|
| S02c | R00 | Morph-it! 0.48 (latin-1) LGPL/CC BY-SA 2.0 | Indice pieno ~397k forme; alias senza accento; Windows OK; redistribuzione dati da valutare |
| S25c | R00 | GF 3.12 Windows + RGL 20260403 | `gf.exe` linearize/parse TraceMini; rifiuta `il ogni`; RGL LangIta.gfo presente; `pgf` pip FAIL (manca runtime C) |
| S12c | R00 | OR-Tools 9.14.6206 in `r00_lingua/venv` | Disponibile; CEGIS ciclo custom senza solver obbligatorio |
| S21c | R00 | Giusti 1853 OCR Internet Archive (PD) | 300 record pilota; OCR full non nello ZIP review; script di acquisizione in lab |
| S07c | R00 | UD italiano | Solo studio licenze: ISDT/VIT spesso NC → **non integrati** nel prodotto commerciale |
| S04c | R00 | T-PAS | Documentato; non scaricato in massa (licenza commerciale da chiarire) |

Registro dipendenze eseguibili: `Esperimenti/r00_lingua/results/DEPENDENCIES.md`.

## Aggiornamento R00-D01 — 10/12/2026

| ID | Fonte | Esito |
|---|---|---|
| S22b | Wikisource Pensieri (Leopardi) | **ADMISSIBLE** — 111 unità VERIFIED via API parse HTML |
| S22c | Wikisource Giusti/Gotti | **RESTRICTED** — trascrizione incompleta; non in corpus VERIFIED |
| S21d | Crusca proverbi-italiani.org | **UNKNOWN** — non acquisita in D01 |
| S34 | MediaWiki API + BS4/lxml | Spike OK; cache snapshot; backoff 429 |
| OCR IA Giusti (r00_lingua) | — | **INVALIDATED** / fixture negativa |

Dettaglio: `Esperimenti/r00_d01_biblioteca/sources/registry.json` e `results/research.md`.
